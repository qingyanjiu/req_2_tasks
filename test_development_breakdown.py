#!/usr/bin/env python3
"""
Development Breakdown Agent 测试 - 测试任务分解功能
"""

import json
import uuid
from typing import List, Dict, Any

# 导入我们的类型定义
from src.state.types import DevTask, TaskType, DetailedDevTask, TaskStatus


# 模拟的 DevelopmentTaskBreakdownAgent
class MockDevelopmentTaskBreakdownAgent:
    """模拟的开发任务分解Agent，用于演示任务分解功能"""

    def __init__(self):
        self.mock_breakdown_response = {
            "tasks": [
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册页面原型设计",
                    "description": "设计用户注册页面的UI原型，包括表单布局、验证流程、响应式设计",
                    "task_type": "prototype",
                    "estimated_hours": 6,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "原型包含完整的注册流程",
                        "支持移动端和桌面端",
                        "包含表单验证提示",
                        "符合UI设计规范",
                    ],
                    "technical_requirements": [
                        "使用Figma或Sketch设计",
                        "提供交互原型",
                        "标注尺寸和间距",
                        "导出设计规范",
                    ],
                    "deliverables": [
                        "Figma设计文件",
                        "交互原型",
                        "设计规范文档",
                        "标注图",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册数据库设计",
                    "description": "设计用户注册相关的数据库表结构，包括用户表、验证码表等",
                    "task_type": "database",
                    "estimated_hours": 4,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "包含用户基本信息表",
                        "包含验证码表",
                        "设计合理的索引",
                        "符合数据库规范",
                    ],
                    "technical_requirements": [
                        "使用MySQL 8.0",
                        "遵循第三范式",
                        "设置适当的索引",
                        "考虑数据安全性",
                    ],
                    "deliverables": [
                        "数据库ER图",
                        "表结构文档",
                        "SQL建表脚本",
                        "索引设计文档",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册功能架构设计",
                    "description": "设计用户注册功能的整体架构，包括技术选型、模块划分、接口设计",
                    "task_type": "architecture",
                    "estimated_hours": 8,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "架构清晰合理",
                        "技术选型合适",
                        "模块划分合理",
                        "接口定义明确",
                    ],
                    "technical_requirements": [
                        "采用微服务架构",
                        "使用JWT认证",
                        "支持分布式部署",
                        "考虑高并发场景",
                    ],
                    "deliverables": [
                        "架构设计图",
                        "技术选型文档",
                        "模块划分文档",
                        "接口规范文档",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册后端API开发",
                    "description": "开发用户注册相关的后端API，包括注册接口、验证码接口等",
                    "task_type": "backend",
                    "estimated_hours": 12,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "API功能完整",
                        "参数验证充分",
                        "错误处理完善",
                        "性能符合要求",
                    ],
                    "technical_requirements": [
                        "使用Node.js + Express",
                        "参数验证和过滤",
                        "日志记录完整",
                        "单元测试覆盖",
                    ],
                    "deliverables": [
                        "API源代码",
                        "API文档",
                        "单元测试代码",
                        "部署脚本",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册前端页面开发",
                    "description": "开发用户注册的前端页面，包括表单、验证、提交等功能",
                    "task_type": "frontend",
                    "estimated_hours": 10,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "页面功能完整",
                        "用户体验良好",
                        "响应式设计",
                        "浏览器兼容",
                    ],
                    "technical_requirements": [
                        "使用Vue.js 3.0",
                        "Element Plus UI组件",
                        "表单验证",
                        "异步提交处理",
                    ],
                    "deliverables": ["前端源代码", "页面组件", "样式文件", "用户手册"],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册单元测试",
                    "description": "为用户注册功能编写单元测试，包括后端API测试和前端组件测试",
                    "task_type": "unit_test",
                    "estimated_hours": 6,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "测试覆盖率高",
                        "测试用例完整",
                        "自动化测试",
                        "持续集成",
                    ],
                    "technical_requirements": [
                        "使用Jest测试框架",
                        "模拟外部依赖",
                        "边界条件测试",
                        "性能测试",
                    ],
                    "deliverables": [
                        "单元测试代码",
                        "测试报告",
                        "测试覆盖率报告",
                        "CI配置",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册集成测试",
                    "description": "进行用户注册功能的集成测试，包括前后端集成、数据库集成等",
                    "task_type": "integration_test",
                    "estimated_hours": 4,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "集成测试通过",
                        "接口调用正常",
                        "数据流转正确",
                        "性能达标",
                    ],
                    "technical_requirements": [
                        "使用Test框架",
                        "真实环境测试",
                        "性能测试",
                        "安全测试",
                    ],
                    "deliverables": [
                        "集成测试脚本",
                        "测试报告",
                        "性能分析报告",
                        "安全测试报告",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册端到端测试",
                    "description": "进行用户注册功能的端到端测试，模拟真实用户操作流程",
                    "task_type": "e2e_test",
                    "estimated_hours": 3,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "E2E测试通过",
                        "用户流程完整",
                        "错误处理正常",
                        "性能符合要求",
                    ],
                    "technical_requirements": [
                        "使用Cypress框架",
                        "模拟真实用户",
                        "多浏览器测试",
                        "多设备测试",
                    ],
                    "deliverables": [
                        "E2E测试脚本",
                        "测试报告",
                        "浏览器兼容性报告",
                        "性能优化建议",
                    ],
                },
                {
                    "task_id": str(uuid.uuid4()),
                    "title": "用户注册功能文档编写",
                    "description": "编写用户注册功能的相关文档，包括开发文档、用户手册等",
                    "task_type": "documentation",
                    "estimated_hours": 3,
                    "dependencies": [],
                    "acceptance_criteria": [
                        "文档完整",
                        "内容准确",
                        "易于理解",
                        "格式规范",
                    ],
                    "technical_requirements": [
                        "Markdown格式",
                        "包含代码示例",
                        "提供截图",
                        "版本控制",
                    ],
                    "deliverables": ["开发文档", "用户手册", "API文档", "部署文档"],
                },
            ]
        }

    def breakdown_task(
        self,
        task: DevTask,
        project_requirements: str,
        existing_tasks: List[DetailedDevTask] = None,
    ) -> List[DetailedDevTask]:
        """模拟任务分解功能"""
        print(f"🔧 正在分解任务: {task.title}")
        print(f"📄 任务描述: {task.description}")

        # 模拟处理时间
        import time

        time.sleep(1)

        tasks_data = self.mock_breakdown_response["tasks"]

        detailed_tasks = []
        for task_data in tasks_data:
            detailed_task = DetailedDevTask(
                task_id=task_data["task_id"],
                parent_task_id=task.task_id,
                title=task_data["title"],
                description=task_data["description"],
                task_type=TaskType(task_data["task_type"]),
                module=task.module,
                priority=task.priority,
                estimated_hours=task_data.get("estimated_hours"),
                dependencies=task_data.get("dependencies", []),
                acceptance_criteria=task_data.get("acceptance_criteria", []),
                technical_requirements=task_data.get("technical_requirements", []),
                deliverables=task_data.get("deliverables", []),
            )
            detailed_tasks.append(detailed_task)

        return detailed_tasks

    def estimate_project_timeline(
        self, detailed_tasks: List[DetailedDevTask]
    ) -> Dict[str, Any]:
        """估算项目时间线"""
        total_hours = sum(t.estimated_hours or 0 for t in detailed_tasks)

        # 按任务类型分组
        by_type = {}
        for task in detailed_tasks:
            task_type = task.task_type.value
            if task_type not in by_type:
                by_type[task_type] = []
            by_type[task_type].append(task)

        # 按模块分组
        by_module = {}
        for task in detailed_tasks:
            module = task.module
            if module not in by_module:
                by_module[module] = []
            by_module[module].append(task)

        return {
            "total_estimated_hours": total_hours,
            "tasks_by_type": by_type,
            "tasks_by_module": by_module,
            "task_count": len(detailed_tasks),
        }

    def generate_task_dependencies(
        self, detailed_tasks: List[DetailedDevTask]
    ) -> List[Dict[str, Any]]:
        """生成任务依赖关系"""
        dependencies = []

        # 根据任务类型建立依赖关系
        type_order = [
            TaskType.PROTOTYPE,
            TaskType.ARCHITECTURE,
            TaskType.DATABASE,
            TaskType.FUNCTIONAL,
            TaskType.BACKEND,
            TaskType.API,
            TaskType.FRONTEND,
            TaskType.DATABASE_MIGRATION,
            TaskType.UNIT_TEST,
            TaskType.INTEGRATION_TEST,
            TaskType.E2E_TEST,
            TaskType.MANUAL_TEST,
            TaskType.DEPLOYMENT,
            TaskType.DOCUMENTATION,
            TaskType.TEST_CASE,
        ]

        for i, task in enumerate(detailed_tasks):
            task_type_index = (
                type_order.index(task.task_type) if task.task_type in type_order else -1
            )

            if task_type_index > 0:
                # 添加前序任务类型的依赖
                for prev_task in detailed_tasks:
                    if prev_task.task_type == type_order[task_type_index - 1]:
                        dependencies.append(
                            {
                                "from": prev_task.task_id,
                                "to": task.task_id,
                                "type": "sequential",
                            }
                        )

            # 添加显式声明的依赖
            for dep_id in task.dependencies:
                dep_task = next(
                    (t for t in detailed_tasks if t.task_id == dep_id), None
                )
                if dep_task:
                    dependencies.append(
                        {
                            "from": dep_task.task_id,
                            "to": task.task_id,
                            "type": "explicit",
                        }
                    )

        return dependencies


def test_development_breakdown():
    """测试开发任务分解功能"""
    project_name = "在线教育平台"
    requirements_file = "requirements/在线教育平台需求文档.md"

    print("=" * 80)
    print("🔧 Development Breakdown Agent 测试")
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

    # 创建一个示例功能任务
    sample_task = DevTask(
        task_id=str(uuid.uuid4()),
        title="用户注册功能开发",
        description="实现用户注册功能，包括手机号验证、邮箱验证、第三方登录等",
        module="用户管理模块",
        priority=1,
        status=TaskStatus.PENDING,
        task_type=TaskType.FUNCTIONAL,  # 添加缺失的task_type字段
    )

    print(f"\n🎯 示例功能任务:")
    print(f"  任务ID: {sample_task.task_id[:8]}...")
    print(f"  标题: {sample_task.title}")
    print(f"  模块: {sample_task.module}")
    print(f"  优先级: {sample_task.priority}/5")

    # 创建 Development Breakdown Agent
    breakdown_agent = MockDevelopmentTaskBreakdownAgent()

    # 执行任务分解
    try:
        print(f"\n🔨 开始任务分解...")
        detailed_tasks = breakdown_agent.breakdown_task(
            task=sample_task, project_requirements=requirements
        )

        print(f"✅ 任务分解完成，生成 {len(detailed_tasks)} 个细粒度任务")

        # 按任务类型分组显示
        tasks_by_type = {}
        for task in detailed_tasks:
            task_type = task.task_type.value
            if task_type not in tasks_by_type:
                tasks_by_type[task_type] = []
            tasks_by_type[task_type].append(task)

        print(f"\n📋 任务分解结果:")
        print("=" * 80)

        type_icons = {
            "prototype": "🎨",
            "database": "💾",
            "architecture": "🏗️",
            "functional": "📝",
            "frontend": "🌐",
            "backend": "⚙️",
            "api": "🔌",
            "database_migration": "🔄",
            "unit_test": "🧪",
            "integration_test": "🔗",
            "e2e_test": "🚀",
            "manual_test": "👨‍💻",
            "deployment": "🚀",
            "documentation": "📚",
        }

        for task_type, tasks in tasks_by_type.items():
            icon = type_icons.get(task_type, "📋")
            print(f"\n{icon} {task_type.upper()} ({len(tasks)}个任务):")

            for task in tasks:
                print(f"  📌 {task.title}")
                print(f"     描述: {task.description}")
                print(f"     预估工时: {task.estimated_hours} 小时")
                print(f"     验收标准: {', '.join(task.acceptance_criteria[:2])}...")
                print(f"     交付物: {', '.join(task.deliverables[:2])}...")
                print()

        # 生成项目统计信息
        timeline_info = breakdown_agent.estimate_project_timeline(detailed_tasks)
        dependencies = breakdown_agent.generate_task_dependencies(detailed_tasks)

        print("📊 项目统计信息:")
        print("=" * 80)
        print(f"  总任务数: {timeline_info['task_count']}")
        print(f"  总预估工时: {timeline_info['total_estimated_hours']} 小时")
        print(f"  依赖关系数: {len(dependencies)}")

        print(f"\n📈 按任务类型统计:")
        for task_type, tasks in timeline_info["tasks_by_type"].items():
            icon = type_icons.get(task_type, "📋")
            hours = sum(t.estimated_hours or 0 for t in tasks)
            print(f"  {icon} {task_type}: {len(tasks)}个任务, {hours}小时")

        print(f"\n📦 按模块统计:")
        for module, tasks in timeline_info["tasks_by_module"].items():
            hours = sum(t.estimated_hours or 0 for t in tasks)
            print(f"  📁 {module}: {len(tasks)}个任务, {hours}小时")

        print(f"\n🔗 依赖关系示例:")
        for i, dep in enumerate(dependencies[:5]):  # 只显示前5个依赖
            print(
                f"  {i + 1}. {dep['from'][:8]}... -> {dep['to'][:8]}... ({dep['type']})"
            )

        print("\n💡 执行建议:")
        print("  1. 按任务类型顺序执行（设计→开发→测试）")
        print("  2. 同类型任务可以并行开发")
        print("  3. 依赖关系强的任务需要顺序执行")
        print("  4. 预留10-20%的缓冲时间")
        print("  5. 定期更新任务进度和工时估算")

        return detailed_tasks

    except Exception as e:
        print(f"❌ 任务分解失败: {e}")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    test_development_breakdown()
