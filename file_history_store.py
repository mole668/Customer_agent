"""
对话历史存储服务模块
使用 FileChatMessageHistory 以本地 JSON 文件持久化对话记录
"""
import os
from langchain_community.chat_message_histories import FileChatMessageHistory
import config_data as config


class ChatHistoryService(object):
    """
    对话历史服务类，管理单个会话的聊天记录持久化

    每个 session_id 对应一个独立的 JSON 文件，存储在 chat_history_dir 目录下。
    当前使用 FileChatMessageHistory 实现，后续可替换为数据库存储。

    Attributes:
        session_id (str): 会话唯一标识
        file_path (str): 历史记录文件的完整路径
        history (FileChatMessageHistory): LangChain 文件历史实例
    """

    def __init__(self, session_id="default"):
        """
        初始化对话历史服务，根据 history_flag 选择存储后端

        history_flag 取值说明：
            1 — 本地文件存储（FileChatMessageHistory）
            2 — 数据库存储（预留，待实现）

        Args:
            session_id (str): 会话唯一标识，用于区分不同用户的对话记录

        Raises:
            ValueError: 当 history_flag 值不在支持范围内时抛出
        """
        self.session_id = session_id
        if config.history_flag == 1:
            # flag=1：使用本地文件存储
            self.file_path = os.path.join(
                config.chat_history_dir,
                f"{config.chat_history_file_prefix}_{self.session_id}.json",
            )
            # 确保存储目录存在
            os.makedirs(config.chat_history_dir, exist_ok=True)
            self.history = FileChatMessageHistory(self.file_path)
        else:
            # 预留数据库等其他存储方式
            raise ValueError(
                f"不支持的 history_flag 值：{config.history_flag}，仅支持 1（本地文件存储）"
            )

    def add_user_message(self, content):
        """
        追加一条用户消息到历史记录

        Args:
            content (str): 用户消息文本内容
        """
        self.history.add_user_message(content)

    def add_ai_message(self, content):
        """
        追加一条 AI 助手消息到历史记录

        Args:
            content (str): AI 回复文本内容
        """
        self.history.add_ai_message(content)

    def get_messages(self):
        """
        获取完整的历史消息列表

        Returns:
            list[BaseMessage]: LangChain 消息对象列表
        """
        return self.history.messages

    def get_recent_history(self, max_rounds=None):
        """
        获取最近 N 轮对话的格式化文本

        用于注入 RAG Prompt 的 chat_history 占位符

        Args:
            max_rounds (int, optional): 最大轮数，默认使用 config.history_max_rounds

        Returns:
            str: 格式化的历史对话文本，无历史时返回空提示
        """
        if max_rounds is None:
            max_rounds = config.history_max_rounds
        messages = self.history.messages
        if not messages:
            return "（暂无历史对话）"
        # 取最近 max_rounds 轮（每轮 2 条消息：用户 + AI）
        recent = messages[-(max_rounds * 2):]
        lines = []
        for msg in recent:
            role = "用户" if msg.type == "human" else "助手"
            lines.append(f"{role}：{msg.content}")
        return "\n".join(lines)

    def clear(self):
        """
        清空当前会话的对话历史
        """
        self.history.clear()