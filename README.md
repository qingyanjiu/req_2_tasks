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
│   └── workflows/
│       └── agent_graph.py   # LangGraph工作流编排
├── requirements/            # 需求文档示例
│   ├── 电商网站需求文档.md
│   ├── 任务管理系统需求文档.md
│   └── 在线教育平台需求文档.md
└── output/                  # 生成的代码输出目录
```

## 使用方法

### 1. 安装依赖
```bash
pip install -e .
```

### 2. 配置API Key
```bash
export OPENAI_API_KEY=your-openai-api-key
```

### 3. 运行程序

#### 方式1：从文件读取需求（推荐）
```bash
# 使用需求文档文件
python3 -m src.main -p "电商网站" -r "requirements/电商网站需求文档.md"

# 使用简单的需求文件
python3 -m src.main -p "任务管理系统" -r "requirements/任务管理系统需求文档.md"
```

#### 方式2：直接输入文本
```bash
python3 -m src.main -p "博客系统" -r "创建一个博客系统，包含用户注册、文章发布、评论功能"
```

### 4. 测试单个Agent

#### 测试Planner Agent
```bash
python3 test_planner_demo.py
```

#### 测试Development Breakdown Agent
```bash
python3 test_development_breakdown.py
```

### 4. 命令行参数
- `-p, --project`: 项目名称
- `-r, --requirements`: 项目需求描述
- `--retries`: 最大重试次数 (默认3)
- `--api-key`: OpenAI API Key
- `--model`: 使用的模型 (默认gpt-4)

## 工作流程
1. **Planner Agent**: 分析需求，划分模块，拆解功能任务
2. **Development Breakdown Agent**: 将功能任务细化为开发任务（设计、开发、测试等）
3. **任务队列**: 按优先级和依赖关系处理任务
4. **Code Agent**: 根据任务生成代码
5. **Test Agent**: 测试验证代码质量
6. **重试机制**: 失败自动重试，超过次数记录日志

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

## 示例输出

### Development Breakdown Agent 测试结果
```bash
$ python3 test_development_breakdown.py
🔧 Development Breakdown Agent 测试
🎯 示例功能任务: 用户注册功能开发
🔨 开始任务分解...
✅ 任务分解完成，生成 9 个细粒度任务

📋 任务分解结果:
🎨 PROTOTYPE (1个任务):
  📌 用户注册页面原型设计
  预估工时: 6 小时

💾 DATABASE (1个任务):
  📌 用户注册数据库设计
  预估工时: 4 小时

⚙️ BACKEND (1个任务):
  📌 用户注册后端API开发
  预估工时: 12 小时

🌐 FRONTEND (1个任务):
  📌 用户注册前端页面开发
  预估工时: 10 小时

🧪 UNIT_TEST (1个任务):
  📌 用户注册单元测试
  预估工时: 6 小时

📊 项目统计信息:
  总任务数: 9
  总预估工时: 56 小时
  依赖关系数: 4
```

### 从文件读取需求
```bash
$ python3 -m src.main -p "电商网站" -r "requirements/电商网站需求文档.md"
开始处理项目: 电商网站
需求长度: 4567 字符
执行 Planner Agent 分析需求...
分析完成，生成 15 个功能任务
执行 Development Breakdown Agent...
任务分解完成，生成 120 个细粒度任务
执行 Code Agent...
任务 用户注册后端API开发 代码生成完成
执行 Test Agent...
任务 用户注册单元测试 测试通过
...
执行完成!
功能任务: 15
细粒度任务: 120
完成的任务: 118
失败的任务: 2
```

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