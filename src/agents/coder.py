from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import Optional, Dict, Any
import json
import uuid

from src.state.types import DevTask, TaskStatus
from src.config import config


CODE_AGENT_PROMPT = """你是一个专业的代码工程师。根据任务描述和代码上下文，你需要生成代码或修改现有代码。

项目需求：{project_requirements}
当前模块：{module}
任务标题：{task_title}
任务描述：{task_description}

代码上下文：
{code_context}

请输出代码修改内容，格式如下：
```json
{{
  "action": "create|modify|delete",
  "file_path": "文件路径",
  "content": "代码内容或修改说明",
  "explanation": "修改说明"
}}
```"""


class CodeAgent:
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            api_key=config.llm.api_key,
            base_url=config.llm.base_url,
        )
        self.prompt = ChatPromptTemplate.from_template(CODE_AGENT_PROMPT)
        self.chain = self.prompt | self.llm

    def execute_task(
        self,
        task: DevTask,
        project_requirements: str,
        code_context: Optional[str] = None,
        previous_result: Optional[str] = None,
    ) -> Dict[str, Any]:
        if previous_result:
            prompt_vars = {
                "project_requirements": project_requirements,
                "module": task.module,
                "task_title": task.title,
                "task_description": task.description,
                "code_context": code_context or "无",
                "previous_result": f"上次执行失败原因: {previous_result}",
            }
        else:
            prompt_vars = {
                "project_requirements": project_requirements,
                "module": task.module,
                "task_title": task.title,
                "task_description": task.description,
                "code_context": code_context or "无",
            }

        response = self.chain.invoke(prompt_vars)
        content = response.content

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        result = json.loads(content.strip())

        return {
            "status": "success",
            "action": result.get("action", "create"),
            "file_path": result.get("file_path", ""),
            "content": result.get("content", ""),
            "explanation": result.get("explanation", ""),
        }

    def apply_changes(self, result: Dict[str, Any], output_dir: str = None) -> bool:
        if output_dir is None:
            output_dir = config.code_output_dir

        import os

        os.makedirs(output_dir, exist_ok=True)

        file_path = os.path.join(output_dir, result["file_path"])
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(result["content"])

        return True
