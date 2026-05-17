# MD5 记录文件路径，用于存放已处理文件的 MD5 值
md5_path = "./server_data/md5.text"

# ChromaDB 向量数据库持久化存储目录
chroma_persist_directory = "./chroma_db"
# ChromaDB 集合名称
collection_name = "knowledge_base"

# 向量检索器返回的最大文档数量
retriever_k = 3

# 文本分割器参数：每个分块的最大字符数
chunk_size = 1000
# 文本分割器参数：相邻分块之间的重叠字符数
chunk_overlap = 200
# 文本分割器的分隔符优先级列表，按优先级从高到低排列
separators = ["\n\n", "\n", "。", "，", "；", "：", "、", ".", " ", ""]

# embedding 模型选择标志：1=本地 Ollama 模型，2=云端 text-embedding-v4 模型
embedding_flag = 1

# Ollama 本地运行的 embedding 模型名称
embedding_model = "qwen3-embedding:0.6b"
# Ollama 服务的基础 URL 地址
ollama_base_url = "http://localhost:11434"

# text-embedding-v4 云端模型配置（embedding_flag=2 时使用 DashScope）
text_embedding_v4_model = "text-embedding-v4"
text_embedding_v4_api_key = "sk-f962060da74e4216bbea91982abdbb2a"
