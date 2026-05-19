参考视频BV1yjz5BLEoY
# 服装商品智能客服

基于 RAG（检索增强生成）的服装行业智能客服系统，支持知识库管理、在线问答和对话历史持久化。

## 功能概览

### 离线流程：知识库构建
- 支持上传 TXT 文件并自动向量化存入 ChromaDB 向量数据库
- 使用 MD5 去重机制，避免相同内容重复入库
- 文本自动分割为重叠分块（chunk_size=1000, overlap=200），保留上下文连贯性

### 在线流程：智能问答
- 基于用户问题从知识库检索相关参考资料
- 结合历史对话上下文，由 LLM 生成专业回答
- 会话持久化，支持多会话切换和历史回顾

## 项目结构

```
projectA/
├── app_file_upload.py          # Streamlit 文件上传界面
├── app_qa.py                   # Streamlit 在线问答界面
├── config_data.py              # 全局配置文件
├── knowledge_base.py           # 知识库服务（文本分割 + 向量化入库）
├── vector_stores.py            # 向量检索服务（ChromaDB 封装）
├── rag.py                      # RAG 检索增强生成服务
├── file_history_store.py       # 对话历史持久化服务
├── util.py                     # 工具函数（embedding / chat_model 工厂）
├── data/                       # 初始知识库文件
│   ├── 尺码推荐.txt
│   ├── 颜色选择.txt
│   └── 洗涤养护.txt
├── chat_history/               # 对话历史文件（qachat_*.json）
├── chroma_db/                  # ChromaDB 持久化目录
├── server_data/                # MD5 记录文件
└── 开发文档/
    └── progress.md             # 开发进度记录
```

## 技术栈

| 组件 | 技术 |
|---|---|
| 前端界面 | Streamlit |
| RAG 框架 | LangChain (LCEL) |
| 向量数据库 | ChromaDB |
| Embedding 模型 | Ollama (nomic-embed-text) / DashScope (text-embedding-v4) |
| LLM 模型 | Ollama (qwen2.5:7b) / DeepSeek V4 |
| 历史存储 | FileChatMessageHistory (JSON 文件) |

## 快速开始

### 环境要求

- Python 3.10+
- Ollama（如使用本地模型）

### 安装依赖

```bash
pip install streamlit langchain langchain-ollama langchain-chroma langchain-community chromadb
```

### 启动 Ollama（如使用本地模型）

```bash
ollama serve
ollama pull qwen3-embedding:0.6b
ollama pull qwen2.5:7b
```

### 配置模型

编辑 `config_data.py` 选择使用的模型：

```python
# embedding 模型：1=本地 Ollama, 2=云端 DashScope
embedding_flag = 1

# LLM 模型：1=本地 Ollama, 2=云端 DeepSeek V4
llm_flag = 1

# 如使用云端模型，需填写对应的 API Key
deepseek_api_key = "your-api-key"
text_embedding_v4_api_key = "your-api-key"
```

### 运行上传界面

```bash
streamlit run app_file_upload.py
```

1. 上传 TXT 文件
2. 预览文件内容
3. 点击「上传至知识库」完成向量化入库

### 运行问答界面

```bash
streamlit run app_qa.py
```

1. 输入服装相关问题
2. AI 自动检索知识库并生成回答
3. 侧边栏可管理会话和查看历史

## 配置说明

`config_data.py` 主要配置项：

| 配置项 | 说明 | 默认值 |
|---|---|---|
| `chunk_size` | 文本分割块大小 | 1000 |
| `chunk_overlap` | 分割块重叠量 | 200 |
| `retriever_k` | 检索返回文档数 | 3 |
| `history_max_rounds` | 注入 Prompt 的历史轮数 | 5 |
| `embedding_flag` | Embedding 模型选择 | 1 |
| `llm_flag` | LLM 模型选择 | 1 |
| `history_flag` | 历史存储方式 | 1（本地文件） |

## 模型切换

系统支持通过 flag 配置灵活切换模型后端：

- **Embedding 模型**
  - `embedding_flag=1`：本地 Ollama（默认 `nomic-embed-text:latest`）
  - `embedding_flag=2`：云端 DashScope（`text-embedding-v4`）

- **LLM 模型**
  - `llm_flag=1`：本地 Ollama（默认 `qwen2.5:7b`）
  - `llm_flag=2`：云端 DeepSeek V4

- **历史存储**
  - `history_flag=1`：本地 JSON 文件（预留数据库扩展）

## 对话历史

- 每次对话以 `qachat_{session_id}.json` 格式保存在 `chat_history/` 目录
- 侧边栏可查看所有历史会话并一键切换
- 每轮问答自动持久化，刷新页面不丢失
