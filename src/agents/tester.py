from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from typing import Dict, Any, List, Optional
import os
import subprocess

from src.state.types import DevTask, TaskStatus
from src.config import config


TEST_AGENT_PROMPT = """你是一个专业的测试工程师。根据任务描述和生成的代码，你需要：
1. 分析代码是否符合需求
2. 检查代码语法和逻辑错误
3. 评估测试覆盖情况

任务信息：
- 任务标题: {task_title}
- 任务描述: {task_description}
- 模块: {module}

修改的文件: {modified_files}

请输出测试结果，格式如下：
```json
{{
  "status": "pass|fail",
  "test_results": [
    {{"name": "测试项", "result": "pass|fail", "details": "说明"}}
  ],
  "issues": ["问题1", "问题2"],
  "summary": "总结"
}}
```"""


class TestAgent:
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(
            model=config.llm.model,
            temperature=config.llm.temperature,
            api_key=config.llm.api_key,
            base_url=config.llm.base_url,
        )
        self.prompt = ChatPromptTemplate.from_template(TEST_AGENT_PROMPT)
        self.chain = self.prompt | self.llm

    def run_tests(self, task: DevTask, output_dir: str = None) -> Dict[str, Any]:
        if output_dir is None:
            output_dir = config.code_output_dir

        test_results = {
            "status": "pass",
            "test_results": [],
            "issues": [],
            "summary": "",
        }

        modified_files = self._find_modified_files(output_dir)

        if not modified_files:
            test_results["test_results"].append(
                {
                    "name": "文件生成检查",
                    "result": "fail",
                    "details": "未找到生成的文件",
                }
            )
            test_results["status"] = "fail"
            return test_results

        for file_path in modified_files:
            syntax_result = self._check_syntax(file_path)
            test_results["test_results"].append(syntax_result)

            if syntax_result["result"] == "fail":
                test_results["status"] = "fail"
                test_results["issues"].append(
                    f"{file_path}: {syntax_result['details']}"
                )

        if test_results["status"] == "pass":
            response = self.chain.invoke(
                {
                    "task_title": task.title,
                    "task_description": task.description,
                    "module": task.module,
                    "modified_files": ", ".join(modified_files),
                }
            )

            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            llm_result = eval(content.strip())
            test_results.update(llm_result)

        test_results["summary"] = test_results["summary"] or "测试完成"
        return test_results

    def _find_modified_files(self, output_dir: str) -> List[str]:
        if not os.path.exists(output_dir):
            return []

        files = []
        for root, _, filenames in os.walk(output_dir):
            for filename in filenames:
                if filename.endswith((".py", ".js", ".ts", ".java", ".go")):
                    files.append(os.path.join(root, filename))
        return files

    def _check_syntax(self, file_path: str) -> Dict[str, Any]:
        ext = os.path.splitext(file_path)[1]

        if ext == ".py":
            result = subprocess.run(
                ["python", "-m", "py_compile", file_path],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                return {
                    "name": f"语法检查 - {os.path.basename(file_path)}",
                    "result": "pass",
                    "details": "通过",
                }
            return {
                "name": f"语法检查 - {os.path.basename(file_path)}",
                "result": "fail",
                "details": result.stderr,
            }

        return {
            "name": f"语法检查 - {os.path.basename(file_path)}",
            "result": "pass",
            "details": "跳过",
        }
