from typing import Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.state.types import AgentState, TaskStatus, DevTask, DetailedDevTask
from src.agents.planner import PlannerAgent
from src.agents.coder import CodeAgent
from src.agents.tester import TestAgent
from src.agents.development_breakdown import DevelopmentTaskBreakdownAgent
from src.config import config
from src.tools.markdown_writer import (
    save_planner_result,
    save_breakdown_result,
    save_breakdown_results_separate,
    save_code_result,
    save_test_result,
    reset_project_dir,
)
from loguru import logger


def should_continue(state: AgentState) -> str:
    if state["current_task_index"] >= len(state["tasks"]):
        return "end"
    return "continue"


def get_current_task(state: AgentState) -> Optional[DevTask]:
    idx = state["current_task_index"]
    if idx < len(state["tasks"]):
        return state["tasks"][idx]
    return None


def planner_node(state: AgentState) -> AgentState:
    # Resume模式：跳过Planner Agent，tasks已在main.py中构建好
    if state.get("is_resume"):
        logger.info("Resume模式：跳过Planner Agent")
        return state

    logger.info("执行 Planner Agent 分析需求...")

    planner = PlannerAgent()
    project_context = state["project_context"]

    modules, tasks = planner.analyze_requirements(project_context.requirements)
    project_context.modules = modules

    state["project_context"] = project_context
    state["tasks"] = tasks

    logger.info(f"分析完成，生成 {len(tasks)} 个任务")

    # 保存结果到markdown
    try:
        tasks_data = [
            {
                "title": t.title,
                "description": t.description,
                "module": t.module,
                "priority": t.priority,
            }
            for t in tasks
        ]
        save_planner_result(
            modules=modules,
            tasks=tasks_data,
            project_name=project_context.project_name,
            requirements=project_context.requirements,
        )
    except Exception as e:
        logger.warning(f"保存Planner结果失败: {e}")

    return state


def development_breakdown_node(state: AgentState) -> AgentState:
    logger.info("执行 Development Breakdown Agent 任务分解...")

    development_breakdown = DevelopmentTaskBreakdownAgent()

    # 获取所有任务进行分解（不限制优先级）
    all_tasks_for_breakdown = state["tasks"]

    # 获取需要跳过的任务列表
    skip_tasks = state.get("skip_tasks", [])

    all_detailed_tasks = []

    # 遍历所有任务，添加编号
    for idx, task in enumerate(all_tasks_for_breakdown, 1):
        task_idx = task.task_id
        logger.info(
            f"遍历任务列表: idx={idx}, task.task_idx={task_idx}, task.title={task.title}"
        )
        # 跳过已完成的任务
        if skip_tasks and task.title in skip_tasks:
            logger.info(f"跳过已完成的任务: {task.title}")
            continue

        logger.info(f"分解任务 [{task_idx}]: {task.title}")

        detailed_tasks = development_breakdown.breakdown_task(
            task=task,
            project_requirements=state["project_context"].requirements,
            existing_tasks=all_detailed_tasks,
        )

        if not detailed_tasks:
            logger.warning(f"任务 '{task.title}' 分解结果为空，可能是JSON解析失败")
        else:
            # 每个任务分解完成后立即保存
            logger.info(
                f"任务 [{task_idx}] '{task.title}' 分解完成，生成 {len(detailed_tasks)} 个子任务，现在保存文件..."
            )
            try:
                project_name = state["project_context"].project_name
                task_data = [
                    {
                        "title": dt.title,
                        "description": dt.description,
                        "task_type": dt.task_type.value,
                        "estimated_hours": dt.estimated_hours,
                        "acceptance_criteria": dt.acceptance_criteria,
                        "deliverables": dt.deliverables,
                        "technical_requirements": dt.technical_requirements,
                        "dependencies": dt.dependencies,
                    }
                    for dt in detailed_tasks
                ]
                saved_files = save_breakdown_results_separate(
                    parent_task_title=task.title,
                    # 从task_id提取原始编号
                    parent_task_index=task_idx,
                    detailed_tasks=task_data,
                    project_name=project_name,
                )
                logger.info(
                    f"任务 [{task_idx}] '{task.title}' 文件保存成功: {saved_files}"
                )
            except Exception as e:
                logger.error(f"保存任务 '{task.title}' 文件失败: {e}")

        all_detailed_tasks.extend(detailed_tasks)

    # 生成项目统计信息
    timeline_info = development_breakdown.estimate_project_timeline(all_detailed_tasks)
    dependencies = development_breakdown.generate_task_dependencies(all_detailed_tasks)

    state["detailed_tasks"] = all_detailed_tasks
    state["project_timeline"] = timeline_info
    state["task_dependencies"] = dependencies

    logger.info(f"任务分解完成，生成 {len(all_detailed_tasks)} 个细粒度任务")
    logger.info(f"预估总工时: {timeline_info['total_estimated_hours']} 小时")

    return state


def code_agent_node(state: AgentState) -> AgentState:
    logger.info("执行 Code Agent...")

    task = get_current_task(state)
    if not task:
        return state

    task.status = TaskStatus.RUNNING
    state["tasks"][state["current_task_index"]] = task

    code_agent = CodeAgent()

    code_context = _build_code_context(state)
    previous_error = task.error

    result = code_agent.execute_task(
        task=task,
        project_requirements=state["project_context"].requirements,
        code_context=code_context,
        previous_result=previous_error,
    )

    code_agent.apply_changes(result, config.code_output_dir)

    task.result = str(result)
    task.status = TaskStatus.SUCCESS
    state["tasks"][state["current_task_index"]] = task

    logger.info(f"任务 {task.title} 代码生成完成")

    # 保存结果到markdown
    try:
        save_code_result(
            task_title=task.title,
            result=result,
            project_name=state["project_context"].project_name,
        )
    except Exception as e:
        logger.warning(f"保存Code结果失败: {e}")

    return state


def test_agent_node(state: AgentState) -> AgentState:
    logger.info("执行 Test Agent...")

    task = get_current_task(state)
    if not task:
        return state

    test_agent = TestAgent()
    test_result = test_agent.run_tests(task, config.code_output_dir)

    task = state["tasks"][state["current_task_index"]]

    if test_result["status"] == "pass":
        task.status = TaskStatus.SUCCESS
        state["completed_tasks"].append(task.task_id)
        logger.info(f"任务 {task.title} 测试通过")
    else:
        task.retry_count += 1
        if task.retry_count >= state["max_retries"]:
            task.status = TaskStatus.FAILED
            task.error = "; ".join(test_result.get("issues", []))
            state["failed_tasks"].append(task.task_id)
            logger.error(f"任务 {task.title} 达到最大重试次数，标记为失败")
        else:
            task.status = TaskStatus.RETRY
            task.error = "; ".join(test_result.get("issues", []))
            logger.warning(
                f"任务 {task.title} 测试失败，准备重试 ({task.retry_count}/{state['max_retries']})"
            )

    state["tasks"][state["current_task_index"]] = task

    # 保存结果到markdown
    try:
        save_test_result(
            task_title=task.title,
            test_result=test_result,
            project_name=state["project_context"].project_name,
        )
    except Exception as e:
        logger.warning(f"保存Test结果失败: {e}")

    return state


def next_task_node(state: AgentState) -> AgentState:
    current_task = get_current_task(state)

    if current_task and current_task.status in [TaskStatus.SUCCESS, TaskStatus.FAILED]:
        state["current_task_index"] += 1

    return state


def _build_code_context(state: AgentState) -> str:
    completed = []
    for i, task in enumerate(state["tasks"]):
        if i < state["current_task_index"] and task.status == TaskStatus.SUCCESS:
            completed.append(f"- {task.module}: {task.title}")

    if completed:
        return "已完成的模块:\n" + "\n".join(completed)
    return "无"


def build_workflow() -> StateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("development_breakdown", development_breakdown_node)
    workflow.add_node("code_agent", code_agent_node)
    workflow.add_node("test_agent", test_agent_node)
    workflow.add_node("next_task", next_task_node)

    workflow.set_entry_point("planner")

    workflow.add_edge("planner", "development_breakdown")
    # workflow.add_edge("development_breakdown", "code_agent")
    # workflow.add_edge("code_agent", "test_agent")
    # workflow.add_edge("test_agent", "next_task")

    # workflow.add_conditional_edges(
    #     "next_task", should_continue, {"continue": "code_agent", "end": END}
    # )

    workflow.add_edge("development_breakdown", END)

    return workflow


def create_agent_graph():
    workflow = build_workflow()
    return workflow.compile()
