import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger


# 全局变量存储项目路径
_project_dir: Optional[Path] = None


def sanitize_filename(name: str) -> str:
    """清理文件名中的非法字符"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")
    return name[:50]  # 限制文件名长度


def get_timestamp() -> str:
    """获取时间戳"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_project_dir(project_name: str) -> Path:
    """获取项目专属目录"""
    global _project_dir

    if _project_dir is None:
        timestamp = get_timestamp()
        safe_project_name = sanitize_filename(project_name)
        project_folder_name = f"{safe_project_name}-{timestamp}"
        output_dir = Path("./output")
        _project_dir = output_dir / project_folder_name
        _project_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"创建项目目录: {_project_dir}")

    return _project_dir


def reset_project_dir():
    """重置项目目录（用于新项目）"""
    global _project_dir
    _project_dir = None


def set_project_dir(dir_path: str):
    """设置项目目录（用于resume模式）"""
    global _project_dir
    _project_dir = Path(dir_path)
    _project_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"设置项目目录: {_project_dir}")


def save_to_markdown(
    content: str,
    title: str,
    agent_type: str,
    project_name: str = "",
    subfolder: str = "",
) -> str:
    """
    保存内容到markdown文件

    Args:
        content: 要保存的内容
        title: 任务/模块标题
        agent_type: Agent类型 (需求分解, 任务拆解, 代码生成, 测试结果)
        project_name: 项目名称
        subfolder: 子文件夹名称

    Returns:
        保存的文件路径
    """
    timestamp = get_timestamp()
    safe_title = sanitize_filename(title)
    filename = f"{safe_title}-{timestamp}.md"

    # 使用项目专属目录
    project_dir = get_project_dir(project_name)

    # 如果有子文件夹，创建它
    if subfolder:
        output_dir = project_dir / subfolder
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = project_dir

    filepath = output_dir / filename

    # 构建markdown内容
    md_content = f"""# {title}

**项目**: {project_name}
**类型**: {agent_type}
**时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

{content}

---
* 由行软需求分析Agent生成 *
"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.info(f"结果已保存到: {filepath}")
    return str(filepath)


def save_planner_result(
    modules: List[str],
    tasks: List[Dict[str, Any]],
    project_name: str,
    requirements: str,
) -> str:
    """保存Planner Agent的结果"""

    # 构建任务列表markdown
    tasks_md = []
    for i, task in enumerate(tasks, 1):
        tasks_md.append(f"""### {i}. {task.get("title", "Untitled")}

- **模块**: {task.get("module", "N/A")}
- **优先级**: {task.get("priority", 3)}/5
- **描述**: {task.get("description", "N/A")}

""")

    content = f"""## 项目概述
{requirements[:500]}...

## 划分的模块 ({len(modules)}个)

"""
    for i, module in enumerate(modules, 1):
        content += f"{i}. {module}\n"

    content += f"\n## 任务列表 ({len(tasks)}个)\n\n"
    content += "".join(tasks_md)

    return save_to_markdown(
        content=content,
        title=project_name,
        agent_type="需求分解",
        project_name=project_name,
        subfolder="01_需求分解",
    )


def save_breakdown_result(
    parent_task_title: str,
    detailed_tasks: List[Dict[str, Any]],
    project_name: str,
    timeline_info: Dict[str, Any],
) -> str:
    """保存Development Breakdown Agent的结果 - 每个任务单独一个文件"""

    # 按任务类型分组
    tasks_by_type = {}
    for task in detailed_tasks:
        task_type = task.get("task_type", "unknown")
        if task_type not in tasks_by_type:
            tasks_by_type[task_type] = []
        tasks_by_type[task_type].append(task)

    # 构建markdown
    content = f"""## 父任务
{parent_task_title}

## 项目统计
- **总任务数**: {timeline_info.get("task_count", 0)}
- **总预估工时**: {timeline_info.get("total_estimated_hours", 0)} 小时

## 任务列表

"""

    for task_type, tasks in tasks_by_type.items():
        content += f"### {task_type.upper()} ({len(tasks)}个任务)\n\n"

        for task in tasks:
            content += f"""#### {task.get("title", "Untitled")}

- **预估工时**: {task.get("estimated_hours", 0)} 小时
- **描述**: {task.get("description", "N/A")}

**验收标准**:
"""
            for criterion in task.get("acceptance_criteria", []):
                content += f"- {criterion}\n"

            content += "\n**交付物**:\n"
            for deliverable in task.get("deliverables", []):
                content += f"- {deliverable}\n"

            content += "\n---\n\n"

    # 保存到单独文件，文件名是任务标题
    return save_to_markdown(
        content=content,
        title=parent_task_title,
        agent_type="任务拆解",
        project_name=project_name,
        subfolder="02_任务拆解",
    )


def save_breakdown_results_separate(
    parent_task_title: str,
    parent_task_index: int,
    detailed_tasks: List[Dict[str, Any]],
    project_name: str,
) -> List[str]:
    """保存Development Breakdown Agent的结果 - 每个plan一个文件（横向表格）"""
    saved_files = []

    # 构建横向表格内容 - 文件名为 "编号-父任务名称-plan的名称.md"
    summary_content = f"""# [{parent_task_index}] {parent_task_title} - 任务拆解

## 任务列表（共 {len(detailed_tasks)} 个任务）

| # | 任务类型 | 任务名称 | 预估工时(h) | 技术要求 | 交付物 | 依赖 |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- |
"""
    for i, task in enumerate(detailed_tasks, 1):
        task_type = task.get("task_type", "N/A").upper()
        task_title = task.get("title", "N/A")
        hours = task.get("estimated_hours", 0)
        tech_req = "；".join(task.get("technical_requirements", [])[:2])
        deliverables = "；".join(task.get("deliverables", [])[:2])
        deps = (
            "；".join(task.get("dependencies", [])[:2])
            if task.get("dependencies")
            else "-"
        )

        summary_content += f"| {i} | **{task_type}** | {task_title} | {hours} | {tech_req} | {deliverables} | {deps} |\n"

    # 添加总计
    total_hours = sum(task.get("estimated_hours", 0) for task in detailed_tasks)
    summary_content += f"\n**总预估工时: {total_hours} 小时**\n"

    # 保存汇总文件（每个plan一个文件，文件名加编号）
    summary_path = save_to_markdown(
        content=summary_content,
        title=f"{parent_task_index}-{parent_task_title}-plan",
        agent_type="任务拆解",
        project_name=project_name,
        subfolder="02_任务拆解",
    )
    saved_files.append(summary_path)
    logger.info(
        f"保存任务汇总: [{parent_task_index}] {parent_task_title}-plan -> {summary_path}"
    )

    return saved_files


def save_code_result(task_title: str, result: Dict[str, Any], project_name: str) -> str:
    """保存Code Agent的结果"""

    content = f"""## 任务
{task_title}

## 代码修改

### 操作类型
{result.get("action", "unknown")}

### 文件路径
```
{result.get("file_path", "N/A")}
```

### 修改说明
{result.get("explanation", "N/A")}

### 代码内容
```{get_file_extension(result.get("file_path", ""))}
{result.get("content", "")}
```
"""

    return save_to_markdown(
        content=content,
        title=task_title,
        agent_type="代码生成",
        project_name=project_name,
        subfolder="03_代码生成",
    )


def save_test_result(
    task_title: str, test_result: Dict[str, Any], project_name: str
) -> str:
    """保存Test Agent的结果"""

    content = f"""## 任务
{task_title}

## 测试状态
**{test_result.get("status", "unknown").upper()}**

## 测试详情

"""

    for test in test_result.get("test_results", []):
        status_icon = "✅" if test.get("result") == "pass" else "❌"
        content += f"""### {status_icon} {test.get("name", "Untitled")}

- **结果**: {test.get("result", "N/A")}
- **详情**: {test.get("details", "N/A")}

"""

    if test_result.get("issues"):
        content += "## 发现的问题\n\n"
        for issue in test_result["issues"]:
            content += f"- {issue}\n"
        content += "\n"

    content += f"## 总结\n{test_result.get('summary', 'N/A')}"

    return save_to_markdown(
        content=content,
        title=task_title,
        agent_type="测试结果",
        project_name=project_name,
        subfolder="04_测试结果",
    )


def get_file_extension(filepath: str) -> str:
    """根据文件路径获取语言类型"""
    ext_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
        ".cpp": "cpp",
        ".c": "c",
        ".html": "html",
        ".css": "css",
        ".sql": "sql",
        ".md": "markdown",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".json": "json",
        ".xml": "xml",
    }

    ext = Path(filepath).suffix.lower()
    return ext_map.get(ext, "")
