# SQL Agent - 智能数据库问答系统

SQL Agent 是一个基于 LangChain 和通义千问的智能数据库问答系统。它能够连接到 MySQL 数据库，回答有关数据库结构的问题，并基于文档内容回答更广泛的数据库知识问题。

## 功能特点

- **数据库结构查询**：直接查询数据库表结构并回答相关问题
- **文档知识问答**：基于文档内容进行语义搜索和问答
- **智能问题路由**：自动识别问题类型并选择合适的处理方式
- **向量存储支持**：使用 FAISS 实现高效的语义搜索
- **中文支持**：完全支持中文问答

## 技术架构

### 核心组件

1. **数据库连接层**：使用 `mysql-connector-python` 连接 MySQL 数据库
2. **语言模型层**：集成通义千问大语言模型
3. **文档处理层**：使用 LangChain 的 Document Loaders 和 Text Splitters
4. **向量存储层**：使用 FAISS 实现向量存储和语义搜索
5. **应用逻辑层**：实现智能路由和问答逻辑

### 工作流程

```mermaid
graph TD
    A[用户问题] --> B{问题类型判断}
    B -->|数据库结构| C[数据库查询]
    B -->|文档知识| D[向量存储检索]
    C --> E[生成回答]
    D --> E
    E --> F[返回答案]
```

## 安装部署

### 环境要求

- Python 3.8+
- MySQL 数据库
- 通义千问 API 密钥

### 安装步骤

1. 克隆项目代码：
```bash
git clone <repository-url>
cd sql-agent
```

2. 创建虚拟环境：
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate  # Windows
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 配置环境变量：
   - 复制 [.env.example](file:///c%3A/Users/m1950/Desktop/github/sql%20agent/.env.example) 文件为 [.env](file:///c%3A/Users/m1950/Desktop/github/sql%20agent/.env)
   - 填入你的数据库连接信息和通义千问 API 密钥

5. 准备文档数据：
   - 将文档文件放入 `sample_documents` 目录
   - 支持 `.txt` 和 `.md` 格式

### 运行系统

```bash
python integrated_db_qa.py
```

## 使用说明

系统启动后，你可以询问以下类型的问题：

### 数据库结构相关问题
- "数据库中有哪些表？"
- "用户表有哪些字段？"
- "订单表的结构是什么？"

### 数据库知识相关问题
- "什么是SQL？"
- "如何创建数据库表？"
- "什么是数据库索引？"

## 项目结构

```
sql-agent/
├── integrated_db_qa.py      # 主程序文件
├── langchain_db_qa.py       # 基础数据库问答系统
├── document_processing.py    # 文档处理模块
├── vector_store_demo.py     # 向量存储演示
├── sample_documents/        # 示例文档目录
│   ├── sql_tutorial.txt     # SQL教程文档
│   └── database_guide.md    # 数据库指南文档
├── .env                     # 环境变量配置文件
├── requirements.txt         # 项目依赖列表
└── README.md               # 项目说明文档
```

## 核心模块说明

### 1. 数据库问答模块 (`langchain_db_qa.py`)

实现基于数据库结构的问答功能：
- 连接 MySQL 数据库
- 查询表结构信息
- 使用 LLM 生成自然语言回答

### 2. 文档处理模块 (`document_processing.py`)

处理各种格式的文档：
- 加载文本和 Markdown 文件
- 分割长文档为小块
- 提取文档元数据

### 3. 向量存储模块 (`integrated_db_qa.py`)

实现语义搜索功能：
- 将文档转换为向量表示
- 使用 FAISS 存储和检索向量
- 支持语义相似度搜索

### 4. 集成问答系统 (`integrated_db_qa.py`)

整合所有功能的完整系统：
- 智能问题路由
- 数据库查询和文档检索
- 统一问答接口

## 配置说明

### 环境变量配置

在 [.env](file:///c%3A/Users/m1950/Desktop/github/sql%20agent/.env) 文件中配置以下参数：

```env
DASHSCOPE_API_KEY=your_api_key_here        # 通义千问API密钥
DB_HOST=localhost                          # 数据库主机地址
DB_USER=your_username                      # 数据库用户名
DB_PASSWORD=your_password                  # 数据库密码
DB_NAME=your_database                      # 数据库名称
```

## 扩展开发

### 添加新的文档格式支持

1. 在 `document_processing.py` 中引入新的 Loader
2. 在 `load_documents` 函数中添加相应的处理逻辑

### 集成其他向量存储

系统目前使用 FAISS，可以替换为其他向量存储：
- Chroma
- Pinecone
- Weaviate

### 添加新的问答模式

可以通过扩展 `IntegratedDatabaseQA` 类来添加新的问答模式。

## 常见问题

### 1. 连接数据库失败
请检查以下配置：
- 数据库服务是否启动
- 数据库连接参数是否正确
- 用户是否有足够的权限

### 2. API 调用失败
请检查：
- API 密钥是否正确配置
- 网络连接是否正常
- 是否有足够的 API 调用额度

### 3. 文档处理问题
确保：
- 文档格式正确
- 文档编码为 UTF-8
- 文档目录存在且可读

## 许可证

本项目采用 MIT 许可证，详情请见 [LICENSE](file:///c%3A/Users/m1950/Desktop/github/sql%20agent/LICENSE) 文件。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进本项目。

## 联系方式

如有问题，请提交 Issue 或联系项目维护者。