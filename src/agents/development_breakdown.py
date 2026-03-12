from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import List, Dict, Any
import json
import uuid

from src.state.types import DevTask, TaskType, DetailedDevTask, ProjectContext
from src.config import config


DEVELOPMENT_BREAKDOWN_PROMPT = """你是一个专业的软件开发架构师。根据给定的功能任务，你需要将其分解为更细粒度的开发任务，包括设计、开发、测试等各个环节。

功能任务信息：
- 任务标题: {task_title}
- 任务描述: {task_description}
- 所属模块: {module}
- 优先级: {priority}
- 项目需求: {project_requirements}

请将这个功能任务分解为以下类型的细粒度任务：
1. **原型设计** (PROTOTYPE): UI/UX原型设计、交互设计、页面流程设计
2. **数据库设计** (DATABASE): 表结构设计、关系设计、索引设计
3. **架构设计** (ARCHITECTURE): 系统架构、技术选型、模块划分
4. **功能设计** (FUNCTIONAL): 功能详细设计、业务逻辑设计、接口设计
5. **前端开发** (FRONTEND): 页面开发、组件开发、样式开发
6. **后端开发** (BACKEND): API开发、业务逻辑开发、数据处理
7. **API开发** (API): 接口设计、文档编写、测试
8. **数据库迁移** (DATABASE_MIGRATION): 数据迁移脚本、数据验证
9. **单元测试** (UNIT_TEST): 单元测试编写、测试用例设计
10. **集成测试** (INTEGRATION_TEST): 集成测试、模块间测试
11. **端到端测试** (E2E_TEST): E2E测试、用户流程测试
12. **手动测试** (MANUAL_TEST): 手动测试用例、测试执行
13. **部署** (DEPLOYMENT): 环境配置、部署脚本
14. **文档编写** (DOCUMENTATION): 技术文档、用户手册

请以JSON格式输出分解后的任务，每个任务包含：
- task_id: 任务ID
- title: 任务标题
- description: 任务描述
- task_type: 任务类型
- estimated_hours: 预估工时（小时）
- dependencies: 依赖的任务ID列表
- acceptance_criteria: 验收标准列表
- technical_requirements: 技术要求列表
- deliverables: 交付物列表

输出格式：
```json
{{
  "tasks": [
    {{
      "task_id": "uuid",
      "title": "任务标题",
      "description": "详细描述",
      "task_type": "prototype",
      "estimated_hours": 8,
      "dependencies": [],
      "acceptance_criteria": ["标准1", "标准2"],
      "technical_requirements": ["要求1", "要求2"],
      "deliverables": ["交付物1", "交付物2"]
    }}
  ]
}}
```"""


class DevelopmentTaskBreakdownAgent:
    """开发任务分解Agent - 将功能任务细化为具体的开发任务"""

    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            api_key=config.llm.api_key,
            base_url=config.llm.base_url,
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
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content.strip())
        tasks_data = data.get("tasks", [])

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
