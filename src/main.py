import argparse
import os
from pathlib import Path
from loguru import logger

from src.state.types import ProjectContext, AgentState
from src.workflows.agent_graph import create_agent_graph
from src.config import config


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


def run_requirement_agent(project_name: str, requirements: str, max_retries: int = 3):
    logger.info(f"开始处理项目: {project_name}")
    logger.info(f"需求长度: {len(requirements)} 字符")

    project_context = ProjectContext(
        project_name=project_name, requirements=requirements
    )

    initial_state: AgentState = {
        "project_context": project_context,
        "tasks": [],
        "current_task_index": 0,
        "completed_tasks": [],
        "failed_tasks": [],
        "max_retries": max_retries,
        "logs": [],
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
    parser.add_argument("--project", "-p", required=True, help="项目名称")
    parser.add_argument("--requirements", "-r", help="项目需求描述（文本或文件路径）")
    parser.add_argument("--retries", default=3, type=int, help="最大重试次数")
    parser.add_argument("--api-key", help="OpenAI API Key")
    parser.add_argument("--model", default="gpt-4", help="使用的模型")

    args = parser.parse_args()

    if args.api_key:
        config.llm.api_key = args.api_key
    if args.model:
        config.llm.model = args.model

    # 处理需求输入
    requirements = ""
    if args.requirements:
        # 检查是否是文件路径
        if os.path.exists(args.requirements):
            logger.info(f"从文件读取需求: {args.requirements}")
            requirements = read_requirements_file(args.requirements)
        else:
            logger.info("直接使用命令行输入的需求描述")
            requirements = args.requirements
    else:
        logger.error("请提供需求描述（--requirements 参数）")
        parser.print_help()
        return

    run_requirement_agent(args.project, requirements, args.retries)


if __name__ == "__main__":
    main()
