# Requirement Agent - 自动需求分析与任务分解系统

## 版本说明
由于 langchain 1.0.3 和 langgraph 1.0.5 版本不存在，当前使用最新稳定版本：
- langchain 0.3.28
- langgraph 0.6.11

## 项目结构
```
test/
├── config.yaml              # 配置文件
├── pyproject.toml           # 项目配置
├── src/
│   ├── main.py              # 主程序入口
│   ├── config.py            # 配置加载
│   ├── state/
│   │   └── types.py         # 数据类型定义
│   ├── agents/
│   │   ├── planner.py       # Planner Agent - 分析需求拆解任务
│   │   ├── coder.py         # Code Agent - 生成代码
│   │   ├── tester.py        # Test Agent - 测试验证
│   │   └── development_breakdown.py  # Development Breakdown Agent - 任务分解
│   ├── workflows/
│   │   └── agent_graph.py   # LangGraph工作流编排
│   └── tools/
│       └── markdown_writer.py  # Markdown文件输出工具
├── requirements/            # 需求文档示例
│   ├── 电商网站需求文档.md
│   ├── 任务管理系统需求文档.md
│   └── 在线教育平台需求文档.md
└── output/                  # 生成的输出目录
```

## 使用方法

### 1. 安装依赖
```bash
pip install -e .
```

### 2. 配置API Key（从配置文件读取）
编辑 `config.yaml` 文件，配置API Key和其他参数：
```yaml
llm:
  model: gpt-4  # 或其他模型
  temperature: 0.7
  api_key: your-api-key-here  # 在这里配置API Key
  base_url: https://api.openai.com/v1  # 可选，自定义API地址

max_retries: 3

code_output_dir: ./output

log_level: INFO
```

### 3. 运行程序

#### 方式1：从文件读取需求（推荐）
```bash
# 使用需求文档文件
python3 -m src.main -p "电商网站" -r "requirements/电商网站需求文档.md"

# 使用其他需求文档
python3 -m src.main -p "任务管理系统" -r "requirements/任务管理系统需求文档.md"
```

#### 方式2：直接输入文本
```bash
python3 -m src.main -p "博客系统" -r "创建一个博客系统，包含用户注册、文章发布、评论功能"
```

#### 方式3：断点续跑（继续执行已完成的任务）
```bash
# 从已有的项目目录继续执行
python3 -m src.main --resume "电商网站-20260313_120000"

# 或使用简写
python3 -m src.main -m "电商网站-20260313_120000"
```
> 断点续跑会自动检测已完成的任务并跳过，只执行未完成的任务

### 4. 命令行参数
| 参数 | 简写 | 说明 | 示例 |
| :--- | :---: | :--- | :--- |
| `--project` | `-p` | 项目名称 | `-p "电商网站"` |
| `--requirements` | `-r` | 需求文件路径或文本 | `-r "requirements/电商.md"` |
| `--retries` | - | 最大重试次数（默认3） | `--retries 5` |
| `--model` | - | 使用的模型 | `--model gpt-4` |
| `--resume` | `-m` | 断点续跑（指定output目录名） | `-m "项目名-时间戳"` |

### 5. 测试单个Agent

#### 测试Planner Agent
```bash
python3 test_planner_demo.py
```

#### 测试Development Breakdown Agent
```bash
python3 test_development_breakdown.py
```

## 工作流程
1. **Planner Agent**: 分析需求，划分模块，拆解功能任务
2. **Development Breakdown Agent**: 将功能任务细化为开发任务（设计、开发、测试等）
3. **任务队列**: 按优先级和依赖关系处理任务
4. **Code Agent**: 根据任务生成代码
5. **Test Agent**: 测试验证代码质量
6. **重试机制**: 失败自动重试，超过次数记录日志

## 输出文件结构

每个项目会生成独立的文件夹，命名格式为 `项目名称-时间戳`：
```
output/
└── 项目名称-时间戳/
    ├── 01_需求分解/
    │   └── 项目名称-需求分解-时间.md    # 需求分析结果
    ├── 02_任务拆解/
    │   ├── 需求点1-plan-时间.md         # 每个需求点的任务拆解（横向表格）
    │   ├── 需求点2-plan-时间.md
    │   └── 任务详情/                    # 每个任务的详细说明
    │       ├── 任务1-时间.md
    │       └── 任务2-时间.md
    ├── 03_代码生成/
    │   └── ...
    └── 04_测试结果/
        └── ...
```

### 任务拆解表格格式（横向）
每个plan文件包含一个横向表格，每行一个task：

```markdown
# 用户注册功能-plan

## 任务列表（共 5 个任务）

| # | 任务类型 | 任务名称 | 预估工时(h) | 验收标准 | 技术要求 | 交付物 | 依赖 |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| 1 | **PROTOTYPE** | 用户注册页面原型设计 | 6 | 原型完整；支持移动端 | 使用Figma | Figma文件 | - |
| 2 | **DATABASE** | 用户注册数据库设计 | 4 | 表结构完整 | MySQL | ER图 | - |
| 3 | **BACKEND** | 后端API开发 | 12 | 功能完整 | Node.js | API代码 | - |
| 4 | **FRONTEND** | 前端页面开发 | 10 | 页面完整 | Vue.js | 前端代码 | - |
| 5 | **UNIT_TEST** | 单元测试 | 6 | 覆盖率>80% | Jest | 测试代码 | - |

**总预估工时: 38 小时**
```

## 任务类型说明

### 设计类任务
- **PROTOTYPE**: UI/UX原型设计、交互设计、页面流程设计
- **DATABASE**: 数据库设计、表结构设计、关系设计
- **ARCHITECTURE**: 系统架构、技术选型、模块划分
- **FUNCTIONAL**: 功能详细设计、业务逻辑设计

### 开发类任务
- **FRONTEND**: 前端页面开发、组件开发、样式开发
- **BACKEND**: 后端API开发、业务逻辑开发、数据处理
- **API**: 接口设计、文档编写、测试
- **DATABASE_MIGRATION**: 数据库迁移、数据验证

### 测试类任务
- **UNIT_TEST**: 单元测试、测试用例设计
- **INTEGRATION_TEST**: 集成测试、模块间测试
- **E2E_TEST**: 端到端测试、用户流程测试
- **MANUAL_TEST**: 手动测试、测试执行

### 部署和文档类任务
- **DEPLOYMENT**: 环境配置、部署脚本
- **DOCUMENTATION**: 技术文档、用户手册

## 需求文件示例

项目包含三个详细的需求文档示例：
- `requirements/电商网站需求文档.md` - 完整的电商平台需求
- `requirements/任务管理系统需求文档.md` - 企业级任务管理系统需求
- `requirements/在线教育平台需求文档.md` - 在线教育平台需求

这些文档包含了详细的功能模块、技术要求、时间线等信息，可以很好地测试系统的分析能力。

## 测试文件说明

- `test_planner_demo.py`: 测试Planner Agent的需求分析功能
- `test_development_breakdown.py`: 测试Development Breakdown Agent的任务分解功能
- `test_demo.py`: 完整的系统演示测试
