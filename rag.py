"""
RAG 检索增强生成服务模块
"""

from operator import itemgetter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from vector_stores import VectorStorService
from util import get_embedding_model, get_chat_model
from file_history_store import ChatHistoryService


def _format_docs(docs):
    """
    将检索到的文档列表格式化为包含内容和元数据的参考上下文字符串

    每个文档的格式为：
        [片段 N]（来源：source，时间：timestamp）
        文档内容...

    Args:
        docs (list[Document]): LangChain Document 对象列表

    Returns:
        str: 格式化后的上下文字符串，docs 为空时返回提示信息
    """
    # 处理无检索结果的情况
    if not docs:
        return "（未检索到相关参考资料）"
    formatted_parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "未知来源")
        timestamp = doc.metadata.get("timestamp", "未知时间")
        # 拼装片段编号、元数据和文档正文
        part = (
            f"[片段 {i}]（来源：{source}，时间：{timestamp}）\n" f"{doc.page_content}"
        )
        formatted_parts.append(part)
    return "\n\n".join(formatted_parts)


def _log_prompt(prompt_value):
    """
    打印完整的提示词内容，用于调试观察传入 LLM 的最终 Prompt

    Args:
        prompt_value: LangChain PromptValue 对象，包含已填充的 messages

    Returns:
        prompt_value: 原样返回，不改变数据流
    """
    print("\n========== 完整提示词 ==========")
    print(prompt_value.to_string())
    print("==================================\n")
    return prompt_value


class RagService(object):
    """
    RAG 检索增强生成服务类

    负责串联向量检索、历史对话、Prompt 组装、LLM 生成四个环节，
    根据用户问题从知识库中检索相关参考资料，结合历史对话生成回答

    Attributes:
        session_id (str): 会话唯一标识
        vector_service (VectorStorService): 向量检索服务实例
        prompt_template (ChatPromptTemplate): 提示词模板（含 chat_history 占位）
        chat_model (BaseChatModel): LLM 聊天模型实例
        history_service (ChatHistoryService): 对话历史服务实例
        chain (Runnable): LangChain LCEL 检索链
    """

    def __init__(self, session_id="default"):
        """
        初始化 RAG 服务，加载向量检索器、LLM 模型、对话历史服务并构建检索链

        Args:
            session_id (str): 会话唯一标识，用于区分不同用户的对话历史
        """
        self.session_id = session_id
        # 初始化向量检索服务，使用配置中选定的 embedding 模型
        self.vector_service = VectorStorService(get_embedding_model())
        # 初始化对话历史服务，根据 session_id 关联独立的历史文件
        self.history_service = ChatHistoryService(self.session_id)
        # 构建服装客服场景的提示词模板，包含历史对话占位符
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "你是一名服装行业的客服助手，请根据以下参考资料回答用户问题。\n"
                        '如果参考资料中没有相关信息，请如实说明"参考资料中未找到相关信息"。'
                    ),
                ),
                (
                    "human",
                    (
                        "历史对话：\n"
                        "{chat_history}\n\n"
                        "参考资料：\n"
                        "{context}\n\n"
                        "用户问题：{input}\n"
                        "回答："
                    ),
                ),
            ]
        )
        # 根据 llm_flag 选择 LLM 模型
        self.chat_model = get_chat_model()
        # 构建 LCEL 检索链
        self.chain = self.__get_chain()

    def __get_chain(self):
        """
        使用 LangChain LCEL 构建 RAG 检索链

        链路流程：
            1. 通过 retriever 检索相关文档
            2. 将文档拼接为上下文字符串
            3. 填入提示词模板（含历史对话、参考资料、用户问题）
            4. 送入 LLM 生成回答
            5. 解析输出为纯文本字符串

        Returns:
            Runnable: LCEL 检索链，可通过
                      invoke({"input": question, "chat_history": history}) 调用
        """
        retriever = self.vector_service.get_retriever()
        chain = (
            {
                "context": itemgetter("input") | retriever | _format_docs,
                "input": itemgetter("input"),
                "chat_history": itemgetter("chat_history"),
            }
            | self.prompt_template
            | RunnableLambda(_log_prompt)
            | self.chat_model
            | StrOutputParser()
        )
        return chain

    def query(self, question):
        """
        执行 RAG 问答，结合历史对话和知识库检索生成回答

        每次调用会：
            1. 加载最近 N 轮历史对话文本
            2. 检索知识库中的相关参考资料
            3. 将历史 + 资料 + 问题组装为 Prompt 送入 LLM
            4. 将本轮的问答对写入对话历史

        Args:
            question (str): 用户输入的问题

        Returns:
            str: LLM 生成的回答文本
        """
        # 获取最近 N 轮对话的格式化文本
        chat_history = self.history_service.get_recent_history()
        # 调用 LCEL 链：传入问题和历史对话
        answer = self.chain.invoke({"input": question, "chat_history": chat_history})
        # 将本轮问答存入对话历史，供后续对话使用
        self.history_service.add_user_message(question)
        self.history_service.add_ai_message(answer)
        return answer


if __name__ == "__main__":
    rag = RagService(session_id="test_session")
    answer = rag.query("我的朋友体重：145 斤，身高180cm，建议尺码是多少？")
    print(answer)
    answer = rag.query("我的朋友体重是多少公斤？")
    print(answer)
