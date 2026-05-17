# MD5 记录文件路径，用于存放已处理文件的 MD5 值
md5_path = "./server_data/md5.text"

# ChromaDB 向量数据库持久化存储目录
chroma_persist_directory = "./chroma_db"
# ChromaDB 集合名称
collection_name = "knowledge_base"

# 文本分割器参数：每个分块的最大字符数
chunk_size = 1000
# 文本分割器参数：相邻分块之间的重叠字符数
chunk_overlap = 200
# 文本分割器的分隔符优先级列表，按优先级从高到低排列
separators = ["\n\n", "\n", "。", "，", "；", "：", "、", ".", " ", ""]

# Ollama 本地运行的 embedding 模型名称
embedding_model = "nomic-embed-text:latest"
# Ollama 服务的基础 URL 地址
ollama_base_url = "http://localhost:11434"
