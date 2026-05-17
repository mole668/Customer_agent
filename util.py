"""
项目通用工具函数模块
"""
import config_data as config
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_openai import ChatOpenAI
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


def get_chat_model():
    """
    根据 config.llm_flag 返回对应的 LLM ChatModel 实例

    llm_flag 取值说明：
        1 — 本地 Ollama 部署的 LLM 模型（如 qwen2.5:7b）
        2 — 云端模型（预留）

    Returns:
        ChatOllama 或其他 BaseChatModel: LLM 聊天模型实例

    Raises:
        ValueError: 当 llm_flag 值不在 [1, 2] 范围内时抛出
    """
    if config.llm_flag == 1:
        # flag=1：使用本地 Ollama 部署的聊天模型
        return ChatOllama(
            model=config.llm_model,
            base_url=config.ollama_base_url,
            temperature=config.llm_temperature,
        )
    elif config.llm_flag == 2:
        # flag=2：使用云端 DeepSeek V4 模型（OpenAI 兼容接口）
        return ChatOpenAI(
            model=config.deepseek_model,
            base_url=config.deepseek_base_url,
            api_key=config.deepseek_api_key,
            temperature=config.llm_temperature,
        )
    else:
        raise ValueError(
            f"不支持的 llm_flag 值：{config.llm_flag}，仅支持 1 或 2"
        )
