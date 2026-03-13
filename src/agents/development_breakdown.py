from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import List, Dict, Any
import json
import uuid

from src.state.types import DevTask, TaskType, DetailedDevTask, ProjectContext
from src.config import config


DEVELOPMENT_BREAKDOWN_PROMPT = """你是一个专业的软件开发架构师。根据给定的功能任务，你需要将其细化为原子功能模块级别的开发任务。

功能任务信息：
- 任务标题: {task_title}
- 任务描述: {task_description}
- 所属模块: {module}
- 优先级: {priority}
- 项目需求: {project_requirements}

"原子功能模块"的定义：
- 代表一个独立的、可复用的功能单元
- 有明确的输入、处理逻辑、输出
- 可以独立开发、测试、部署
- 一个人可以在1天内完成
- 有明确的交付物
- 对于有页面交互的功能，前后端功能模块要对应，不能只有后端任务没有前端任务

拆分原则：
1. 每个任务应该是一个原子功能模块，不是零散的操作步骤
2. 不要过度拆解，把太多细碎的操作拆成独立任务
3. 也不要过于笼统，把一整个大模块功能当作一个任务
4. 合理的粒度：一个任务 = 一个独立的功能模块，例如:开发用户表的增删改查逻辑并提供接口

任务类型（根据需要选择）：
1. **原型设计** (PROTOTYPE): UI设计、交互设计
2. **数据库设计** (DATABASE): 表结构设计
3. **架构设计** (ARCHITECTURE): 系统架构、技术方案
4. **前端页面** (FRONTEND): 单个页面或组件
5. **后端功能模块** (BACKEND): 原子功能模块，可能包含一个表的CRUD操作接口或者多个表的连表查询
6. **业务逻辑** (LOGIC): 核心业务逻辑（暂时不需要该类型）
7. **数据处理** (DATA): 数据处理、转换
8. **单元测试** (UNIT_TEST): 测试用例 （暂时不需要该类型）

示例：
"开发用户注册功能" 应该拆分为：
- 用户注册页面原型设计
- 用户表数据库设计  
- 注册页面前端开发
- 注册API接口开发
- 密码加密逻辑实现
- 用户注册单元测试

注意：一个"开发注册API接口"本身就是一个原子功能模块，不需要再拆分为"参数校验"、"查询用户是否存在"、"插入用户数据"等。

请以JSON格式输出分解后的任务，每个任务包含：
- task_id: 任务ID
- title: 任务标题
- description: 任务描述(尽量简化文字，说清楚就行)
- task_type: 任务类型
- estimated_hours: 预估工时（小时）
- dependencies: 依赖的任务ID列表
- technical_requirements: 技术要求（说明要做什么就好，不要说用什么工具）
- deliverables: 交付物

输出格式：
```json
{{
    "tasks": [
        {{
            "task_id": "uuid",
            "title": "任务标题",
            "description": "任务描述",
            "task_type": "frontend",
            "estimated_hours": 4,
            "dependencies": [],
            "technical_requirements": ["要求1", "要求2"],
            "deliverables": ["交付物1"]
        }}
    ]
}}

生成的JSON必须严格符合JSON格式，字符串要带双引号，不能出现多余的未转义的双引号
```

"""


class DevelopmentTaskBreakdownAgent:
    """开发任务分解Agent - 将功能任务细化为具体的开发任务"""

    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            api_key=config.llm.api_key,
            base_url=config.llm.base_url,
            max_tokens=config.llm.max_tokens,  # 增加输出长度
        )
        self.prompt = ChatPromptTemplate.from_template(DEVELOPMENT_BREAKDOWN_PROMPT)
        self.chain = self.prompt | self.llm

    def breakdown_task(
        self,
        task: DevTask,
        project_requirements: str,
        existing_tasks: List[DetailedDevTask] = None,
    ) -> List[DetailedDevTask]:
        """将一个功能任务分解为多个细粒度开发任务"""

        existing_task_ids = [t.task_id for t in (existing_tasks or [])]

        response = self.chain.invoke(
            {
                "task_title": task.title,
                "task_description": task.description,
                "module": task.module,
                "priority": task.priority,
                "project_requirements": project_requirements,
            }
        )

        content = response.content
        print(f"\n===== LLM Raw Output for '{task.title}' =====")
        print(content[:500] if len(content) > 500 else content)
        print("=" * 50)

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        # 尝试修复不完整的JSON
        try:
            data = json.loads(content.strip())
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"尝试修复JSON，内容: {content.strip()[:]}")
            # 尝试修复JSON：补全缺失的括号
            fixed_content = content.strip()
            # 统计括号
            open_braces = fixed_content.count("{")
            close_braces = fixed_content.count("}")
            open_brackets = fixed_content.count("[")
            close_brackets = fixed_content.count("]")

            # 补全缺失的括号
            while close_braces < open_braces:
                fixed_content += "}"
                close_braces += 1
            while close_brackets < open_brackets:
                fixed_content += "]"
                close_brackets += 1

            try:
                data = json.loads(fixed_content)
                print("JSON修复成功!")
            except json.JSONDecodeError:
                print("JSON修复失败，返回空列表")
                # 如果还是失败，返回空任务列表
                return []
        tasks_data = data.get("tasks", [])
        print(f"解析到 {len(tasks_data)} 个任务")

        detailed_tasks = []
        for task_data in tasks_data:
            # 清理字段中多余的双引号
            def clean_quotes(value):
                if isinstance(value, str):
                    return value.replace('""', '"').strip('"')
                return value

            task_data = {k: clean_quotes(v) for k, v in task_data.items()}

            # 处理大小写问题：将输入转换为小写
            task_type_str = task_data.get("task_type", "functional").lower()
            try:
                task_type = TaskType(task_type_str)
            except ValueError:
                task_type = TaskType.FUNCTIONAL  # 默认值

            detailed_task = DetailedDevTask(
                task_id=task_data["task_id"],
                parent_task_id=task.task_id,
                title=task_data["title"],
                description=task_data["description"],
                task_type=task_type,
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
        """生成任务依赖关系图"""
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
        ]

        for i, task in enumerate(detailed_tasks):
            # 根据任务类型自动添加依赖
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
