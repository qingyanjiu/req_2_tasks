#!/usr/bin/env python3
"""
测试示例 - 演示需求分析与任务分解系统
"""

from src.main import run_requirement_agent
import os


def test_with_file_input():
    """测试从文件读取需求"""
    project_name = "电商平台"
    requirements_file = "requirements/电商网站需求文档.md"

    print("=" * 60)
    print("🚀 启动需求分析与任务分解系统（文件输入）")
    print("=" * 60)
    print(f"项目名称: {project_name}")
    print(f"需求文件: {requirements_file}")

    # 检查文件是否存在
    if not os.path.exists(requirements_file):
        print(f"❌ 需求文件不存在: {requirements_file}")
        return

    # 读取需求文件
    try:
        with open(requirements_file, "r", encoding="utf-8") as f:
            requirements = f.read()
    except Exception as e:
        print(f"❌ 读取需求文件失败: {e}")
        return

    print(f"需求文件长度: {len(requirements)} 字符")
    print("=" * 60)

    # 运行系统（模拟运行，不实际调用API）
    try:
        result = run_requirement_agent(
            project_name=project_name, requirements=requirements, max_retries=2
        )

        print("\n" + "=" * 60)
        print("📊 执行结果汇总")
        print("=" * 60)
        print(f"✅ 成功完成任务: {len(result['completed_tasks'])}")
        print(f"❌ 失败任务数量: {len(result['failed_tasks'])}")

        if result["completed_tasks"]:
            print("\n📋 完成的任务:")
            for task_id in result["completed_tasks"]:
                print(f"  ✓ {task_id}")

        if result["failed_tasks"]:
            print("\n⚠️ 失败的任务:")
            for task_id in result["failed_tasks"]:
                print(f"  ✗ {task_id}")

        print(f"\n🎯 总共处理任务: {len(result['tasks'])}")

    except Exception as e:
        print(f"❌ 运行出错: {e}")
        print("💡 提示: 请确保已设置 OPENAI_API_KEY 环境变量")


def test_with_text_input():
    """测试直接文本输入"""
    project_name = "博客系统"
    requirements = """创建一个简单的博客系统，需要包含以下功能：
1. 用户注册和登录功能
2. 文章发布和管理
3. 文章分类和标签
4. 评论功能
5. 搜索功能
6. 响应式设计，支持移动端"""

    print("=" * 60)
    print("🚀 启动需求分析与任务分解系统（文本输入）")
    print("=" * 60)
    print(f"项目名称: {project_name}")
    print(f"需求描述长度: {len(requirements)} 字符")
    print("=" * 60)

    # 运行系统（模拟运行，不实际调用API）
    try:
        result = run_requirement_agent(
            project_name=project_name, requirements=requirements, max_retries=2
        )

        print("\n" + "=" * 60)
        print("📊 执行结果汇总")
        print("=" * 60)
        print(f"✅ 成功完成任务: {len(result['completed_tasks'])}")
        print(f"❌ 失败任务数量: {len(result['failed_tasks'])}")

        if result["completed_tasks"]:
            print("\n📋 完成的任务:")
            for task_id in result["completed_tasks"]:
                print(f"  ✓ {task_id}")

        if result["failed_tasks"]:
            print("\n⚠️ 失败的任务:")
            for task_id in result["failed_tasks"]:
                print(f"  ✗ {task_id}")

        print(f"\n🎯 总共处理任务: {len(result['tasks'])}")

    except Exception as e:
        print(f"❌ 运行出错: {e}")
        print("💡 提示: 请确保已设置 OPENAI_API_KEY 环境变量")


if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 从文件读取需求（推荐）")
    print("2. 直接输入文本需求")

    choice = input("请选择 (1/2): ").strip()

    if choice == "1":
        test_with_file_input()
    elif choice == "2":
        test_with_text_input()
    else:
        print("无效选择，默认使用文件输入")
        test_with_file_input()
