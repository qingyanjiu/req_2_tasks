from typing import TypedDict, List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRY = "retry"


class TaskType(str, Enum):
    # 设计类任务
    PROTOTYPE = "prototype"  # 原型设计
    DATABASE = "database"  # 数据库设计
    ARCHITECTURE = "architecture"  # 架构设计
    FUNCTIONAL = "functional"  # 功能设计

    # 开发类任务
    FRONTEND = "frontend"  # 前端开发
    BACKEND = "backend"  # 后端开发
    API = "api"  # API开发
    DATABASE_MIGRATION = "db_migration"  # 数据库迁移

    # 测试类任务
    UNIT_TEST = "unit_test"  # 单元测试
    INTEGRATION_TEST = "integration_test"  # 集成测试
    E2E_TEST = "e2e_test"  # 端到端测试
    MANUAL_TEST = "manual_test"  # 手动测试

    # 部署类任务
    DEPLOYMENT = "deployment"  # 部署
    DOCUMENTATION = "documentation"  # 文档编写
    TEST_CASE = "test_case"  # 测试用例编写


class DevTask(BaseModel):
    task_id: int
    title: str
    description: str
    module: str
    task_type: TaskType
    priority: int = 1
    status: TaskStatus = TaskStatus.PENDING
    code_context: Optional[str] = None
    result: Optional[str] = None
    error: Optional[str] = None
    retry_count: int = 0
    estimated_hours: Optional[int] = None
    dependencies: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)


class DetailedDevTask(BaseModel):
    """细粒度开发任务"""

    task_id: str
    parent_task_id: int  # 父任务ID
    title: str
    description: str
    task_type: TaskType
    module: str
    priority: int = 1
    status: TaskStatus = TaskStatus.PENDING
    estimated_hours: Optional[int] = None
    dependencies: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)
    technical_requirements: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)


class ProjectContext(BaseModel):
    project_name: str
    requirements: str
    modules: List[str] = Field(default_factory=list)
    codebase: Optional[str] = None


class AgentState(TypedDict):
    project_context: ProjectContext
    tasks: List[DevTask]
    detailed_tasks: List[DetailedDevTask]
    current_task_index: int
    completed_tasks: List[str]
    failed_tasks: List[str]
    max_retries: int
    logs: List[Dict[str, Any]]
    project_timeline: Dict[str, Any]
    task_dependencies: List[Dict[str, Any]]
    skip_tasks: List[str]
    is_resume: bool
