from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import List
import json
import uuid

from src.state.types import DevTask, ProjectContext, TaskStatus, TaskType
from src.config import config


PLANNER_PROMPT = """你是一个专业的项目规划师。根据用户提供的项目需求，你需要：
1. 理解项目需求
2. 划分功能模块
3. 拆解具体的开发任务
4. 专注于功能前后端开发以及可能有性能问题的核心逻辑开发任务，对于前端交互的优化可以不写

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
            max_tokens=config.llm.max_tokens,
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

        # 尝试解析JSON，失败时返回空结果
        try:
            data = json.loads(content.strip())
        except json.JSONDecodeError:
            # 返回空的任务列表
            return [], []

        modules = data.get("modules", [])

        tasks = []
        for idx, task_data in enumerate(data.get("tasks", [])):
            task = DevTask(
                task_id=idx + 1,
                title=task_data["title"],
                description=task_data["description"],
                module=task_data["module"],
                priority=task_data.get("priority", 3),
                status=TaskStatus.PENDING,
                task_type=TaskType.FUNCTIONAL,  # Planner创建的是功能任务
            )
            tasks.append(task)

        return modules, tasks
