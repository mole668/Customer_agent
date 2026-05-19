"""
服装行业智能客服 - Streamlit 在线问答界面
"""
import streamlit as st
from datetime import datetime
import os
import glob
import config_data as config
from rag import RagService
from file_history_store import ChatHistoryService

st.set_page_config(page_title="智能客服问答", layout="centered")

st.title("🤖 服装行业智能客服")

# ============================================================
# Session State 初始化
# ============================================================
if "session_id" not in st.session_state:
    st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history_loaded" not in st.session_state:
    st.session_state.history_loaded = False


def _load_history_for_display(session_id):
    """
    从持久化文件中加载会话历史消息，填充至 session_state.messages 用于 UI 展示

    仅在页面首次加载或切换会话时调用一次，
    后续由 query 交互过程中的 add_user_message / add_ai_message 保持同步

    Args:
        session_id (str): 会话唯一标识
    """
    chat_svc = ChatHistoryService(session_id)
    msgs = chat_svc.get_messages()
    st.session_state.messages = []
    for msg in msgs:
        role = "user" if msg.type == "human" else "assistant"
        st.session_state.messages.append({"role": role, "content": msg.content})
    st.session_state.history_loaded = True


# ============================================================
# RagService 缓存（必须在引用点之前定义）
# ============================================================
@st.cache_resource
def get_rag_service(session_id):
    """
    按 session_id 缓存 RagService 实例

    同一会话多次刷新复用同一个实例，避免重复初始化 embedding 模型和 Chroma 连接。
    不同 session_id 会创建独立的 RagService 实例。

    Args:
        session_id (str): 会话唯一标识

    Returns:
        RagService: 初始化完毕的 RAG 服务实例
    """
    return RagService(session_id=session_id)


# ============================================================
# 侧边栏：会话管理 + 历史对话展示
# ============================================================
with st.sidebar:
    st.header("⚙️ 会话管理")
    st.caption(f"当前会话：`{st.session_state.session_id}`")

    if st.button("➕ 新建会话", use_container_width=True):
        # 生成以当前日期时间为标识的新会话 ID
        st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.session_state.messages = []
        st.session_state.history_loaded = False
        st.rerun()

    # 扫描已有的历史会话文件列表
    st.divider()
    st.subheader("📋 历史会话")
    pattern = os.path.join(
        config.chat_history_dir, f"{config.chat_history_file_prefix}_*.json"
    )
    session_files = glob.glob(pattern)
    if not session_files:
        st.caption("暂无历史会话")
    else:
        for fpath in sorted(session_files, reverse=True):
            filename = os.path.basename(fpath)
            # 从 qachat_20260518_104530.json 提取 session_id
            sid = filename[len(config.chat_history_file_prefix) + 1 : -len(".json")]
            is_current = sid == st.session_state.session_id
            label = f"⭐ {sid}" if is_current else f"📁 {sid}"
            if st.button(label, key=f"session_{sid}", use_container_width=True):
                if not is_current:
                    # 切换到选中的历史会话
                    st.session_state.session_id = sid
                    st.session_state.messages = []
                    st.session_state.history_loaded = False
                    st.rerun()


# ============================================================
# 首次加载：从文件恢复历史对话
# ============================================================
if not st.session_state.history_loaded:
    _load_history_for_display(st.session_state.session_id)


# ============================================================
# 聊天消息展示
# ============================================================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ============================================================
# 用户输入与 RAG 问答
# ============================================================
if prompt := st.chat_input("请输入您的服装相关问题..."):
    # 立即展示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 调用 RAG 服务获取回答
    with st.chat_message("assistant"):
        with st.spinner("思考中..."):
            rag = get_rag_service(st.session_state.session_id)
            answer = rag.query(prompt)
        st.markdown(answer)

    # 将 AI 回答加入展示列表
    st.session_state.messages.append({"role": "assistant", "content": answer})
