## [2026-05-18 01:20:00] 完成在线问答界面与历史会话管理

- 实现了 `app_qa.py`：Streamlit 在线问答界面
  - `session_id` 使用当前日期时间生成（`YYYYmmdd_HHMMSS`）
  - `@st.cache_resource` 按 session_id 缓存 RagService 实例
  - `st.chat_message` / `st.chat_input` 标准聊天界面
  - 侧边栏：`➕ 新建会话` 按钮 + `📋 历史会话` 列表（可点击切换）
  - 首次加载 / 切换会话时从 `qachat_*.json` 文件恢复历史消息
  - 每次问答后自动持久化到文件
- 扩展 `config_data.py`：新增 `chat_history_file_prefix = "qachat"`
- 更新 `file_history_store.py`：文件命名改为 `qachat_{session_id}.json`
- Bug 修复：`get_rag_service` 移至侧边栏代码前定义，消除 NameError
- 删除 `🗑️ 清空历史` 按钮
- 下一步计划：整体联调测试，优化 Prompt 与回答质量

---

## [2026-05-18 00:50:00] 完成对话历史存储与 RAG 历史增强

- 实现了 `file_history_store.py`：`ChatHistoryService` 类，基于 `FileChatMessageHistory` 以本地 JSON 文件持久化对话记录
  - 按 `session_id` 隔离会话，支持 `add_user_message` / `add_ai_message` / `get_recent_history` / `clear`
  - 通过 `history_flag=1` 选择本地文件存储，预留后续数据库存储扩展
- 扩展 `config_data.py` 新增：
  - `chat_history_dir="./chat_history"`、`history_max_rounds=5`
  - `history_flag=1`（1=本地文件，后续扩展数据库）
- 增强 `rag.py`：
  - `RagService.__init__` 接受 `session_id` 参数，实例化 `ChatHistoryService`
  - Prompt 模板新增 `{chat_history}` 占位符（历史对话 → 参考资料 → 用户问题）
  - LCEL 链输入扩展为三项：context / input / chat_history
  - `query()` 加载最近 N 轮历史 → 调用链 → 保存本轮 QA 对到历史文件
- 下一步计划：实现 `app_qa.py` Streamlit 在线问答界面

---

## [2026-05-18 00:35:00] 完成 RAG 检索增强生成服务

- 实现了 `rag.py`：`RagService` 类封装完整 RAG 链路
  - LCEL 链：`itemgetter("input") → retriever → _format_docs → prompt_template → RunnableLambda(_log_prompt) → chat_model → StrOutputParser`
  - `_format_docs`：将检索文档格式化为含片段编号、来源、时间戳的上下文；空结果返回提示信息
  - `_log_prompt`：RunnableLambda 中间层，打印完整已填充提示词供调试
- 扩展 `config_data.py` 新增 LLM 配置：
  - `llm_flag`：LLM 切换标志（1=本地 Ollama，2=云端 DeepSeek V4）
  - `llm_model="qwen2.5:7b"`、`llm_temperature=0.1`
  - `deepseek_model` / `deepseek_base_url` / `deepseek_api_key`（llm_flag=2 时使用）
- 扩展 `util.py`：新增 `get_chat_model()` 函数，按 `llm_flag` 返回 `ChatOllama` 或 `ChatOpenAI`(DeepSeek)
- 修复 `rag.py` LCEL 链 bug：retriever 前加 `itemgetter("input")` 确保检索器收到纯字符串而非字典
- 下一步计划：实现 `app_qa.py` 问答界面，将 RAG 服务接入 Streamlit 在线问答

---

## [2026-05-18 00:10:00] 完成向量存储服务与多模型支持

- 实现了 `vector_stores.py`：`VectorStorService` 类封装 ChromaDB 连接与检索，`get_retriever` 返回 LangChain 检索器（k=3）
- 新增 `config_data.py` 配置项：
  - `embedding_flag`：模型选择标志（1=本地 Ollama，2=云端 DashScope text-embedding-v4）
  - `text_embedding_v4_model` / `text_embedding_v4_api_key`：DashScope 配置
  - `retriever_k`：检索器返回文档数量
- 创建 `util.py`：抽取 `get_embedding_model()` 函数，根据 `embedding_flag` 返回对应的 OllamaEmbeddings 或 DashScopeEmbeddings 实例，供多模块复用
- `knowledge_base.py` 的 `__init__` 改用 `util.get_embedding_model()` 获取 embedding 实例
- 下一步计划：开发 RAG 在线问答流程（`app_qa.py` + `rag.py`）

---

## [2026-05-17 23:50:00] 完成知识库核心模块与文件上传入库联动

- 实现了 `config_data.py`：添加 ChromaDB 持久化目录、集合名称、文本分割参数（chunk_size=1000, overlap=200）、分隔符列表、Ollama embedding 模型及服务地址等配置项
- 实现了 `knowledge_base.py`：
  - `check_md5` / `save_md5` / `get_string_md5`：MD5 去重工具函数
  - `KnowledgeBaseService` 类：封装 OllamaEmbeddings + RecursiveCharacterTextSplitter + Chroma 的初始化，`upload_by_str` 方法实现文本分割、向量化、ChromaDB 入库及 MD5 去重
  - 分块 metadata 包含 source、chunk_index、timestamp（年月日时分秒）、operator
- 更新 `app_file_upload.py`：文件解码后新增"上传至知识库"按钮，通过 `@st.cache_resource` 缓存 KnowledgeBaseService 实例，点击后调用入库并展示结果
- 下一步计划：开发 RAG 在线问答流程（`app_qa.py` + `rag.py` + `vector_stores.py`）

---

## [2026-05-17 23:30:00] 完成项目目录结构与文件上传模块

- 创建了完整的项目目录结构（根目录文件、data/、chroma_db/、chat_history/）
- 实现了 `app_file_upload.py`：Streamlit 网页服务，支持 .txt 文件上传、文件信息展示、UTF-8 解码内容预览（前 100 字符）
- 下一步计划：实现 `app_qa.py` 问答界面模块

---
