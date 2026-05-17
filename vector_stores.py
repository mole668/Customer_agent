"""
向量存储服务模块
"""

from langchain_chroma import Chroma
import config_data as config
from util import get_embedding_model


class VectorStorService(object):
    """
    向量存储服务类，封装 ChromaDB 的连接和检索功能

    Attributes:
        chroma (Chroma): ChromaDB 向量库实例
        embedding: embedding 模型实例，用于查询向量化
    """

    def __init__(self, embedding):
        """
        初始化向量存储服务，连接到持久化的 ChromaDB

        Args:
            embedding: embedding 模型实例（OllamaEmbeddings 或 DashScopeEmbeddings）
        """
        self.embedding = embedding
        # 连接已有 ChromaDB，读取 KnowledgeBaseService 写入的向量数据
        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.chroma_persist_directory,
        )

    def get_retriever(self):
        """
        获取 ChromaDB 向量检索器

        使用相似度搜索，返回与查询最相关的 top-k 文档分块

        Returns:
            VectorStoreRetriever: LangChain 检索器实例，可直接用于构建 RAG 链
        """
        return self.vector_store.as_retriever(search_kwargs={"k": config.retriever_k})


if __name__ == "__main__":
    retriever = VectorStorService(get_embedding_model()).get_retriever()
    res = retriever.invoke("体重：145 斤，建议尺码")
    for i in res:
        print(i)
