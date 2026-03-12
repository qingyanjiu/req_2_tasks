#!/usr/bin/env python3
"""
Planner Agent 测试 - 仅测试需求分析和任务拆解功能
"""

import os
from src.agents.planner import PlannerAgent
from src.config import config
from loguru import logger


def test_planner_only():
    """仅测试 Planner Agent 的需求分析功能"""
    project_name = "在线教育平台"
    requirements_file = "requirements/在线教育平台需求文档.md"

    print("=" * 80)
    print("🎯 Planner Agent 测试 - 仅需求分析和任务拆解")
    print("=" * 80)
    print(f"项目名称: {project_name}")
    print(f"需求文件: {requirements_file}")

    # 读取需求文件
    try:
        with open(requirements_file, "r", encoding="utf-8") as f:
            requirements = f.read()
        print(f"需求文件长度: {len(requirements)} 字符")
    except Exception as e:
        print(f"❌ 读取需求文件失败: {e}")
        return

    print("=" * 80)

    # 创建 Planner Agent（设置虚拟API key用于测试）
    if not config.llm.api_key:
        config.llm.api_key = "test-key-for-demo"

    planner = PlannerAgent()

    # 执行需求分析
    try:
        logger.info("开始分析需求...")
        modules, tasks = planner.analyze_requirements(requirements)

        print("📋 分析结果:")
        print("=" * 80)
        print(f"📁 划分的模块 ({len(modules)}个):")
        for i, module in enumerate(modules, 1):
            print(f"  {i}. {module}")

        print(f"\n🎯 拆解的任务 ({len(tasks)}个):")
        print("-" * 80)

        # 按优先级和模块分组显示任务
        tasks_by_module = {}
        for task in tasks:
            if task.module not in tasks_by_module:
                tasks_by_module[task.module] = []
            tasks_by_module[task.module].append(task)

        for module, module_tasks in tasks_by_module.items():
            print(f"\n📁 {module}:")
            for task in module_tasks:
                status_icon = "✅" if task.status.value == "success" else "⏳"
                priority_icon = (
                    "🔴" if task.priority <= 2 else "🟡" if task.priority <= 3 else "🟢"
                )
                print(f"  {status_icon} [{priority_icon}] {task.title}")
                print(f"     描述: {task.description}")
                print(f"     优先级: {task.priority}/5")

        print("=" * 80)
        print("✅ Planner Agent 分析完成!")

        # 输出统计信息
        print("\n📊 统计信息:")
        print(f"  总模块数: {len(modules)}")
        print(f"  总任务数: {len(tasks)}")
        print(f"  高优先级任务 (1-2): {len([t for t in tasks if t.priority <= 2])}")
        print(f"  中优先级任务 (3): {len([t for t in tasks if t.priority == 3])}")
        print(f"  低优先级任务 (4-5): {len([t for t in tasks if t.priority > 3])}")

        return modules, tasks

    except Exception as e:
        print(f"❌ Planner Agent 执行失败: {e}")
        import traceback

        traceback.print_exc()
        return None, None


if __name__ == "__main__":
    test_planner_only()
