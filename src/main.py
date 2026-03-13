import argparse
import os
import re
from pathlib import Path
from loguru import logger

from src.state.types import ProjectContext, AgentState, DevTask, TaskType, TaskStatus
from src.workflows.agent_graph import create_agent_graph
from src.config import config
from src.tools.markdown_writer import reset_project_dir, set_project_dir


def read_requirements_file(file_path: str) -> str:
    """读取需求文件内容"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        logger.error(f"需求文件未找到: {file_path}")
        raise
    except Exception as e:
        logger.error(f"读取需求文件失败: {e}")
        raise


def load_existing_project(project_dir: str) -> tuple[str, str, list, list]:
    """
    从已有项目目录加载项目信息

    Returns:
        (project_name, requirements, completed_task_titles, plan_tasks)
    """
    project_path = Path(project_dir)

    # 从目录名获取项目名称（去掉时间戳部分）
    dir_name = project_path.name
    # 匹配 "项目名-时间戳" 格式，提取项目名
    match = re.match(r"^(.+)-\d{8}_\d{6}$", dir_name)
    if match:
        project_name = match.group(1)
    else:
        project_name = dir_name

    # 读取需求文档 - 优先使用 01_需求分解 下的现有文件
    requirements = ""
    requirements_files = list(project_path.glob("01_需求分解/*.md"))
    if requirements_files:
        # 读取第一个需求分解文件（已存在的）
        with open(requirements_files[0], "r", encoding="utf-8") as f:
            content = f.read()
            # 从markdown中提取需求描述
            match = re.search(r"## 项目概述\s*\n(.+?)(?=##|\Z)", content, re.DOTALL)
            if match:
                requirements = match.group(1).strip()

    # 解析 01_需求分解 文件中的 plan 任务列表
    plan_tasks = []  # (index, title) 列表
    if requirements_files:
        with open(requirements_files[0], "r", encoding="utf-8") as f:
            content = f.read()
            # 匹配 "### 数字. 任务标题" 格式
            for match in re.finditer(r"###\s*(\d+)\.\s*(.+?)(?:\n|$)", content):
                task_index = int(match.group(1))
                task_title = match.group(2).strip()
                plan_tasks.append((task_index, task_title))

    # 读取 02_任务拆解 目录下的文件，找出已完成的 plan
    completed_task_titles = set()
    breakdown_dir = project_path / "02_任务拆解"
    if breakdown_dir.exists():
        for md_file in breakdown_dir.glob("*.md"):
            # 文件名格式: "编号-任务标题-plan.md"
            filename = md_file.stem
            # 匹配 "数字-标题-plan" 格式
            match = re.match(r"(\d+)-.+-plan$", filename)
            if match:
                completed_index = int(match.group(1))
                completed_task_titles.add(completed_index)

    # 计算需要跳过的任务（已完成的任务）
    skip_tasks = [title for idx, title in plan_tasks if idx in completed_task_titles]

    logger.info(f"加载项目: {project_name}")
    logger.info(f"计划任务总数: {len(plan_tasks)}")
    logger.info(f"已完成的任务数: {len(completed_task_titles)}")
    if skip_tasks:
        logger.info(f"跳过已完成任务: {skip_tasks}")

    return project_name, requirements, skip_tasks, plan_tasks


def run_requirement_agent(
    project_name: str,
    requirements: str,
    max_retries: int = 3,
    skip_tasks: list = None,
    project_dir: str = None,
    plan_tasks: list = None,
):
    # 重置项目目录，确保每个项目独立存储（除非指定了 project_dir）
    if project_dir:
        set_project_dir(project_dir)
    else:
        reset_project_dir()

    logger.info(f"开始处理项目: {project_name}")
    logger.info(f"需求长度: {len(requirements)} 字符")
    if skip_tasks:
        logger.info(f"跳过已完成的任务: {skip_tasks}")

    project_context = ProjectContext(
        project_name=project_name, requirements=requirements
    )

    # 判断是否为resume模式（有plan_tasks且project_dir存在）
    is_resume = bool(project_dir and plan_tasks)

    # 如果是resume模式，从plan_tasks直接构建tasks列表，不需要调用Planner Agent
    tasks = []
    if is_resume and plan_tasks:
        logger.info(f"Resume模式：从现有文件加载 {len(plan_tasks)} 个任务")
        for idx, title in plan_tasks:
            task = DevTask(
                task_id=f"task_{idx}",
                title=title,
                description="",
                module="",
                task_type=TaskType.FUNCTIONAL,
                priority=1,
            )
            tasks.append(task)
        # 过滤掉已完成的任务（按索引比对）
        completed_indices = set()
        breakdown_dir = None
        if project_dir:
            breakdown_dir = Path(project_dir) / "02_任务拆解"
            if breakdown_dir.exists():
                for md_file in breakdown_dir.glob("*.md"):
                    filename = md_file.stem
                    # 文件名格式: "编号-任务标题-plan-时间戳" 或 "编号-任务标题-plan"
                    match = re.match(r"^(\d+)-", filename)
                    if match:
                        completed_indices.add(int(match.group(1)))

        tasks = [
            t for t in tasks if int(t.task_id.split("_")[1]) not in completed_indices
        ]
        logger.info(f"过滤后剩余 {len(tasks)} 个任务需要处理")

    initial_state: AgentState = {
        "project_context": project_context,
        "tasks": tasks,
        "detailed_tasks": [],
        "current_task_index": 0,
        "completed_tasks": [],
        "failed_tasks": [],
        "max_retries": max_retries,
        "logs": [],
        "project_timeline": {},
        "task_dependencies": [],
        "skip_tasks": skip_tasks or [],
        "is_resume": is_resume,
    }

    agent = create_agent_graph()

    final_state = agent.invoke(initial_state, config={"recursion_limit": 1000})

    logger.info("=" * 50)
    logger.info("执行完成!")
    logger.info(f"完成的任务: {len(final_state['completed_tasks'])}")
    logger.info(f"失败的任务: {len(final_state['failed_tasks'])}")

    if final_state["failed_tasks"]:
        logger.warning(f"失败任务列表: {final_state['failed_tasks']}")

    return final_state


def main():
    parser = argparse.ArgumentParser(description="需求分析与任务分解Agent")
    parser.add_argument("--project", "-p", help="项目名称（resume模式可省略）")
    parser.add_argument("--requirements", "-r", help="项目需求描述（文本或文件路径）")
    parser.add_argument("--retries", default=3, type=int, help="最大重试次数")
    parser.add_argument(
        "--model", default=None, help="使用的模型（可选，默认从配置文件读取）"
    )
    parser.add_argument(
        "--resume", "-m", help="从已有项目目录继续执行（指定output中的目录名）"
    )

    args = parser.parse_args()

    # API Key 从配置文件读取
    if not config.llm.api_key:
        logger.error("请在 config.yaml 中配置 api_key")
        return

    if args.model:
        config.llm.model = args.model

    # Resume 模式
    if args.resume:
        project_dir = f"./output/{args.resume}"
        if not os.path.exists(project_dir):
            logger.error(f"项目目录不存在: {project_dir}")
            return

        # 加载已有项目信息
        project_name, requirements, completed_tasks, plan_tasks = load_existing_project(
            project_dir
        )

        # 执行，跳过已完成的任务，保留原项目目录，传入已解析的plan_tasks
        run_requirement_agent(
            project_name,
            requirements,
            args.retries,
            completed_tasks,
            project_dir,
            plan_tasks,
        )
        return

    # 正常模式
    if not args.project:
        logger.error("请提供项目名称（--project 参数）或使用 --resume 继续执行")
        parser.print_help()
        return

    if not args.requirements:
        logger.error("请提供需求描述（--requirements 参数）或使用 --resume 继续执行")
        parser.print_help()
        return

    # 处理需求输入
    if os.path.exists(args.requirements):
        logger.info(f"从文件读取需求: {args.requirements}")
        requirements = read_requirements_file(args.requirements)
    else:
        logger.info("直接使用命令行输入的需求描述")
        requirements = args.requirements

    run_requirement_agent(args.project, requirements, args.retries)


if __name__ == "__main__":
    main()
