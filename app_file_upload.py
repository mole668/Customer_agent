import streamlit as st
import os
from knowledge_base import KnowledgeBaseService

st.set_page_config(page_title="文件上传", layout="centered")

st.title("📄 TXT 文件上传")

# 全局缓存知识库服务实例，避免每次刷新重复初始化 Ollama 和 Chroma
@st.cache_resource
def get_kb_service():
    """
    创建并缓存 KnowledgeBaseService 单例实例

    使用 streamlit cache_resource 确保整个应用生命周期内只初始化一次
    Ollama embedding 模型和 ChromaDB 连接。

    Returns:
        KnowledgeBaseService: 初始化完毕的知识库服务实例
    """
    return KnowledgeBaseService()

uploaded_file = st.file_uploader("选择要上传的 .txt 文件", type=["txt"])

if uploaded_file is not None:
    st.subheader("文件信息")
    file_size = len(uploaded_file.getvalue())
    st.write(f"**文件名：** {uploaded_file.name}")
    st.write(f"**文件大小：** {file_size} 字节 ({file_size / 1024:.2f} KB)")
    st.write(f"**文件类型：** {uploaded_file.type}")

    raw_bytes = uploaded_file.getvalue()
    try:
        content = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        content = raw_bytes.decode("utf-8", errors="replace")
    st.subheader("文件内容预览（前 100 字符）")
    st.text(content[:100])

    # 上传至知识库按钮：将文件内容向量化后存入 ChromaDB
    if st.button("上传至知识库"):
        with st.spinner("正在解析入库..."):
            kb = get_kb_service()
            result = kb.upload_by_str(content, uploaded_file.name)
        if result == "成功载入向量库":
            st.success(f"✅ 入库成功：{uploaded_file.name}")
        else:
            st.info(f"⚠️ {result}")
