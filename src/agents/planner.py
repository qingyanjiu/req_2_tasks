from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import List
import json
import uuid

from src.state.types import DevTask, ProjectContext, TaskStatus
from src.config import config


PLANNER_PROMPT = """你是一个专业的项目规划师。根据用户提供的项目需求，你需要：
1. 理解项目需求
2. 划分功能模块
3. 拆解具体的开发任务

项目需求：
{requirements}

请以JSON格式输出任务列表，每个任务包含以下字段：
- title: 任务标题
- description: 任务详细描述
- module: 所属模块
- priority: 优先级(1-5, 1最高)

输出格式：
```json
{{
  "modules": ["模块1", "模块2", ...],
  "tasks": [
    {{"title": "...", "description": "...", "module": "...", "priority": 1}},
    ...
  ]
}}
```"""


class PlannerAgent:
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            api_key=config.llm.api_key,
            base_url=config.llm.base_url,
        )
        self.prompt = ChatPromptTemplate.from_template(PLANNER_PROMPT)
        self.chain = self.prompt | self.llm

    def analyze_requirements(
        self, requirements: str
    ) -> tuple[List[str], List[DevTask]]:
        response = self.chain.invoke({"requirements": requirements})
        content = response.content

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content.strip())
        modules = data.get("modules", [])

        tasks = []
        for task_data in data.get("tasks", []):
            task = DevTask(
                task_id=str(uuid.uuid4()),
                title=task_data["title"],
                description=task_data["description"],
                module=task_data["module"],
                priority=task_data.get("priority", 3),
                status=TaskStatus.PENDING,
            )
            tasks.append(task)

        tasks.sort(key=lambda t: t.priority)

        return modules, tasks

    def create_project_context(
        self, project_name: str, requirements: str
    ) -> ProjectContext:
        modules, tasks = self.analyze_requirements(requirements)
        return ProjectContext(
            project_name=project_name, requirements=requirements, modules=modules
        )
