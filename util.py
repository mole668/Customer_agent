"""
项目通用工具函数模块
"""
import config_data as config
from langchain_ollama import OllamaEmbeddings
from langchain_community.embeddings import DashScopeEmbeddings


def get_embedding_model():
    """
    根据 config.embedding_flag 返回对应的 embedding 模型实例

    embedding_flag 取值说明：
        1 — 本地 Ollama 部署的 nomic-embed-text 模型
        2 — DashScope 云端 text-embedding-v4 模型

    Returns:
        OllamaEmbeddings 或 DashScopeEmbeddings: embedding 模型实例

    Raises:
        ValueError: 当 embedding_flag 值不在 [1, 2] 范围内时抛出
    """
    if config.embedding_flag == 1:
        # flag=1：使用本地 Ollama 部署的 embedding 模型
        return OllamaEmbeddings(
            model=config.embedding_model,
            base_url=config.ollama_base_url,
        )
    elif config.embedding_flag == 2:
        # flag=2：使用 DashScope 云端 text-embedding-v4 模型
        return DashScopeEmbeddings(
            model=config.text_embedding_v4_model,
            dashscope_api_key=config.text_embedding_v4_api_key,
        )
    else:
        raise ValueError(
            f"不支持的 embedding_flag 值：{config.embedding_flag}，仅支持 1 或 2"
        )
