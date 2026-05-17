# 服装商品智能客服技术设计

## 技术栈
- 前端：streamlit
- 后端：langchain
- 数据存储：chroma

## 项目结构

projectA/
│
├── app_file_upload.py       
├── app_qa.py                
├── config_data.py           
├── file_history_store.py    
├── knowledge_base.py        
├── rag.py                   
├── vector_stores.py         
├── requirements.txt         
│
├── data/                    
│   ├── 尺码推荐.txt           ← 初始知识库
│   ├── 洗涤养护.txt           ← 初始知识库
│   ├── 颜色选择.txt           ← 初始知识库
│   └── uploads/              ← 后续上传文件存放处
│
├── chroma_db/               # ChromaDB 持久化
│
└── chat_history/            # 对话历史存储

## 数据模型

### Transaction（交易记录）
- 

## 关键技术点
1. 