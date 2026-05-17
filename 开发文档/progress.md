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
