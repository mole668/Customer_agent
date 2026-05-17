"""
知识库更新
md工具
"""

import os
import hashlib
import datetime
import config_data as config
from langchain_text_splitters import RecursiveCharacterTextSplitter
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
    # 保证目录存在
    os.makedirs(os.path.dirname(config.md5_path), exist_ok=True)
    if not os.path.exists(config.md5_path):
        with open(config.md5_path, "a", encoding="utf-8") as f:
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
            model=config.embedding_model, base_url=config.ollama_base_url
        )

        # 初始化递归字符文本分割器，按分隔符优先级将长文本切分为重叠的块
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators,
        )

        # 初始化 ChromaDB 向量库，配置持久化目录、集合名称和 embedding 函数
        self.chroma = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embeddings,
            persist_directory=config.chroma_persist_directory,
        )

    def upload_by_str(self, data, filename):
        """
        将传入的字符串进行文本分割、向量化后存入 ChromaDB 向量数据库

        使用 MD5 去重机制：相同内容的文本不会重复入库

        Args:
            data (str): 待向量化的原始文本内容
            filename (str): 来源文件名，用于在向量元数据中标记来源

        Returns:
            bool: 入库成功返回 True，若内容已存在（MD5 重复）则返回 False
        """
        # 计算文本内容的 MD5 值，用于去重判断
        md5_val = get_string_md5(data)
        # 如果该 MD5 已被处理过，跳过入库
        if check_md5(md5_val):
            return "已被处理过，跳过入库"

        # 使用文本分割器将长文本切分为多个有重叠的分块
        chunks = self.spliter.split_text(data)
        # 生成当前时间戳（年月日时分秒格式）
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 为每个分块生成元数据，记录来源文件名、分块序号、入库时间、操作者
        metadatas = [
            {
                "source": filename,
                "chunk_index": i,
                "timestamp": timestamp,
                "operator": "lzh",
            }
            for i in range(len(chunks))
        ]
        # 将文本分块向量化并存入 ChromaDB
        self.chroma.add_texts(texts=chunks, metadatas=metadatas)
        # 记录 MD5 值，防止相同内容重复入库
        save_md5(md5_val)
        return "成功载入向量库库"


if __name__ == "__main__":
    server = KnowledgeBaseService()
    r = server.upload_by_str("周杰轮", "testfile")
    print(r)
