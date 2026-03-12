#!/usr/bin/env python3
"""
Planner Agent 测试 - 仅测试需求分析和任务拆解功能（模拟版本）
"""

import json
import uuid
from typing import List, Dict, Any


class MockPlannerAgent:
    """模拟的 Planner Agent，用于演示需求分析功能"""

    def __init__(self):
        self.mock_response = {
            "modules": [
                "用户管理模块",
                "课程管理模块",
                "在线学习模块",
                "互动交流模块",
                "考试评估模块",
                "支付模块",
                "直播模块",
                "数据统计模块",
            ],
            "tasks": [
                {
                    "title": "用户注册功能开发",
                    "description": "实现用户注册功能，包括手机号验证、邮箱验证、第三方登录等",
                    "module": "用户管理模块",
                    "priority": 1,
                },
                {
                    "title": "用户登录功能开发",
                    "description": "实现用户登录功能，包括账号密码登录、验证码登录、记住登录状态等",
                    "module": "用户管理模块",
                    "priority": 1,
                },
                {
                    "title": "用户中心开发",
                    "description": "开发用户中心页面，包含个人信息管理、学习进度查看、消息通知等功能",
                    "module": "用户管理模块",
                    "priority": 2,
                },
                {
                    "title": "课程创建功能开发",
                    "description": "实现教师创建课程功能，包括课程信息设置、大纲设置、分类选择等",
                    "module": "课程管理模块",
                    "priority": 1,
                },
                {
                    "title": "课程管理功能开发",
                    "description": "开发课程管理功能，包括课程编辑、上下架管理、内容管理等",
                    "module": "课程管理模块",
                    "priority": 2,
                },
                {
                    "title": "课程分类管理",
                    "description": "实现课程分类和标签管理，支持热门推荐、相关推荐等功能",
                    "module": "课程管理模块",
                    "priority": 3,
                },
                {
                    "title": "视频播放功能开发",
                    "description": "开发在线视频播放功能，支持倍速播放、进度记录、时间统计等",
                    "module": "在线学习模块",
                    "priority": 1,
                },
                {
                    "title": "学习资源管理",
                    "description": "实现课件下载、参考资料、代码示例等学习资源的管理功能",
                    "module": "在线学习模块",
                    "priority": 3,
                },
                {
                    "title": "学习工具开发",
                    "description": "开发笔记、书签、问答、讨论等学习辅助工具",
                    "module": "在线学习模块",
                    "priority": 3,
                },
                {
                    "title": "师生互动功能开发",
                    "description": "实现课程问答、作业批改、在线答疑、直播互动等功能",
                    "module": "互动交流模块",
                    "priority": 2,
                },
                {
                    "title": "同学互动功能开发",
                    "description": "开发学习小组、讨论区、同学互评、学习分享等功能",
                    "module": "互动交流模块",
                    "priority": 3,
                },
                {
                    "title": "消息通知系统",
                    "description": "实现系统消息、课程提醒、作业提醒、考试通知等消息推送功能",
                    "module": "互动交流模块",
                    "priority": 2,
                },
                {
                    "title": "作业管理系统",
                    "description": "开发作业发布、提交、批改、成绩统计等功能",
                    "module": "考试评估模块",
                    "priority": 2,
                },
                {
                    "title": "在线考试系统",
                    "description": "实现考试创建、试题管理、在线答题、自动阅卷等功能",
                    "module": "考试评估模块",
                    "priority": 2,
                },
                {
                    "title": "成绩管理系统",
                    "description": "开发成绩查询、统计、分析、证书生成和学习报告功能",
                    "module": "考试评估模块",
                    "priority": 3,
                },
                {
                    "title": "课程购买功能开发",
                    "description": "实现课程价格设置、优惠券使用、促销活动、会员折扣等功能",
                    "module": "支付模块",
                    "priority": 2,
                },
                {
                    "title": "支付系统集成",
                    "description": "集成微信支付、支付宝支付、银行卡支付等支付方式",
                    "module": "支付模块",
                    "priority": 1,
                },
                {
                    "title": "订单管理系统",
                    "description": "开发订单查询、详情查看、发票管理、退款申请等功能",
                    "module": "支付模块",
                    "priority": 2,
                },
                {
                    "title": "直播课程功能",
                    "description": "实现直播创建、推流、观看、回放、互动等功能",
                    "module": "直播模块",
                    "priority": 3,
                },
                {
                    "title": "直播工具开发",
                    "description": "开发屏幕共享、摄像头控制、麦克风控制、白板等直播工具",
                    "module": "直播模块",
                    "priority": 3,
                },
                {
                    "title": "学习数据统计",
                    "description": "实现学习时长、进度、完成率、成绩趋势等学习数据分析",
                    "module": "数据统计模块",
                    "priority": 3,
                },
                {
                    "title": "课程数据统计",
                    "description": "开发课程访问量、完成率、评价分析、收入统计等功能",
                    "module": "数据统计模块",
                    "priority": 3,
                },
                {
                    "title": "用户数据分析",
                    "description": "实现用户活跃度、留存率、消费分析、行为分析等功能",
                    "module": "数据统计模块",
                    "priority": 4,
                },
            ],
        }

    def analyze_requirements(
        self, requirements: str
    ) -> tuple[List[str], List[Dict[str, Any]]]:
        """模拟分析需求，返回模块和任务列表"""
        print("🤖 正在分析需求（模拟版本）...")
        print(f"📄 需求长度: {len(requirements)} 字符")

        # 模拟处理时间
        import time

        time.sleep(1)

        modules = self.mock_response["modules"]
        tasks_data = self.mock_response["tasks"]

        tasks = []
        for task_data in tasks_data:
            task = {
                "task_id": str(uuid.uuid4()),
                "title": task_data["title"],
                "description": task_data["description"],
                "module": task_data["module"],
                "priority": task_data["priority"],
                "status": "pending",
            }
            tasks.append(task)

        # 按优先级排序
        tasks.sort(key=lambda t: t["priority"])

        return modules, tasks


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

    # 创建 Planner Agent（模拟版本）
    planner = MockPlannerAgent()

    # 执行需求分析
    try:
        print("🧠 开始分析需求...")
        modules, tasks = planner.analyze_requirements(requirements)

        print("📋 分析结果:")
        print("=" * 80)
        print(f"📁 划分的模块 ({len(modules)}个):")
        for i, module in enumerate(modules, 1):
            print(f"  {i}. {module}")

        print(f"\n🎯 拆解的任务 ({len(tasks)}个):")
        print("-" * 80)

        # 按模块分组显示任务
        tasks_by_module = {}
        for task in tasks:
            if task["module"] not in tasks_by_module:
                tasks_by_module[task["module"]] = []
            tasks_by_module[task["module"]].append(task)

        for module, module_tasks in tasks_by_module.items():
            print(f"\n📁 {module}:")
            for task in module_tasks:
                status_icon = "✅" if task["status"] == "success" else "⏳"
                priority_icon = (
                    "🔴"
                    if task["priority"] <= 2
                    else "🟡"
                    if task["priority"] <= 3
                    else "🟢"
                )
                print(f"  {status_icon} [{priority_icon}] {task['title']}")
                print(f"     描述: {task['description']}")
                print(f"     优先级: {task['priority']}/5")
                print(f"     任务ID: {task['task_id'][:8]}...")

        print("=" * 80)
        print("✅ Planner Agent 分析完成!")

        # 输出统计信息
        print("\n📊 统计信息:")
        print(f"  总模块数: {len(modules)}")
        print(f"  总任务数: {len(tasks)}")
        print(f"  高优先级任务 (1-2): {len([t for t in tasks if t['priority'] <= 2])}")
        print(f"  中优先级任务 (3): {len([t for t in tasks if t['priority'] == 3])}")
        print(f"  低优先级任务 (4-5): {len([t for t in tasks if t['priority'] > 3])}")

        # 输出任务执行建议
        print("\n💡 执行建议:")
        print("  1. 优先处理高优先级任务（🔴标记）")
        print("  2. 同模块内的任务可以并行开发")
        print("  3. 依赖关系强的任务需要顺序执行")
        print("  4. 建议按模块分组进行开发")

        return modules, tasks

    except Exception as e:
        print(f"❌ Planner Agent 执行失败: {e}")
        import traceback

        traceback.print_exc()
        return None, None


if __name__ == "__main__":
    test_planner_only()
