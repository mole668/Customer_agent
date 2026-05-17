"""
知识库
"""
import os
import hashlib
import config_data as config
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


def check_md5(md5_str):
    """
    检查传入的md5字符串是否已经被处理过了

    Args:
        md5_str (str): 待检查的MD5字符串

    Returns:
        bool: 如果MD5已被处理过则返回True，否则返回False
    """
    if not os.path.exists(config.md5_path):
        with open(config.md5_path, "w", encoding="utf-8") as f:
            pass
        return False
    with open(config.md5_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() == md5_str:
                return True
    return False


def save_md5(md5_str):
    """
    将传入的md5字符串，记录到文件内保存

    Args:
        md5_str (str): 待保存的MD5字符串
    """
    with open(config.md5_path, "a", encoding="utf-8") as f:
        f.write(md5_str + "\n")


def get_string_md5(input_str):
    """
    将传入的字符串转换为md5字符串

    Args:
        input_str (str): 待转换的原始字符串

    Returns:
        str: 转换后的MD5哈希字符串
    """
    md5_hash = hashlib.md5()
    md5_hash.update(input_str.encode("utf-8"))
    return md5_hash.hexdigest()

class KnowledgeBaseService(object):
    """
    知识库服务类，负责文本向量化存储到 ChromaDB 向量数据库

    Attributes:
        chroma (Chroma): ChromaDB 向量库实例，用于存储和检索向量
        spliter (RecursiveCharacterTextSplitter): 文本分割器，将长文本切分为小分块
        embeddings (OllamaEmbeddings): Ollama embedding 模型实例，用于文本向量化
    """

    def __init__(self):
        """
        初始化知识库服务，创建 embedding 模型、文本分割器、ChromaDB 向量库实例
        """
        # 初始化 Ollama embedding 模型，用于将文本转换为向量
        self.embeddings = OllamaEmbeddings(
            model=config.embedding_model,
            base_url=config.ollama_base_url
        )
        # 初始化递归字符文本分割器，按分隔符优先级将长文本切分为重叠的块
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators
        )
        # 初始化 ChromaDB 向量库，配置持久化目录、集合名称和 embedding 函数
        self.chroma = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embeddings,
            persist_directory=config.chroma_persist_directory
        )

    def upload_by_str(self, data, filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""
        pass

if __name__ == '__main__':
    save_md5(get_string_md5('abc'))
    save_md5(get_string_md5('abd'))
    print(check_md5(get_string_md5('abd')))