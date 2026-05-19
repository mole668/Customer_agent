# MD5 记录文件路径，用于存放已处理文件的 MD5 值
md5_path = "./server_data/md5.text"

# ChromaDB 向量数据库持久化存储目录
chroma_persist_directory = "./chroma_db"
# ChromaDB 集合名称
collection_name = "knowledge_base"

# 向量检索器返回的最大文档数量
retriever_k = 3

# 对话历史文件存放目录
chat_history_dir = "./chat_history"
# 对话历史文件名前缀，用于标识和过滤会话文件
chat_history_file_prefix = "qachat"
# 注入 Prompt 的最近对话轮数（1 轮 = 1 问 + 1 答）
history_max_rounds = 5
# 对话历史存储方式标志：1=本地文件存储，后续可扩展 2=数据库存储
history_flag = 1

# 文本分割器参数：每个分块的最大字符数
chunk_size = 1000
# 文本分割器参数：相邻分块之间的重叠字符数
chunk_overlap = 200
# 文本分割器的分隔符优先级列表，按优先级从高到低排列
separators = ["\n\n", "\n", "。", "，", "；", "：", "、", ".", " ", ""]

# embedding 模型选择标志：1=本地 Ollama 模型，2=云端 text-embedding-v4 模型
embedding_flag = 2

# Ollama 本地运行的 embedding 模型名称
embedding_model = "qwen3-embedding:0.6b"
# Ollama 服务的基础 URL 地址
ollama_base_url = "http://localhost:11434"

# LLM 模型选择标志：1=本地 Ollama 模型，2=云端 DeepSeek V4 模型
llm_flag = 2
# Ollama 本地运行的 LLM 模型名称
llm_model = "qwen2.5:7b"
# LLM 温度参数，越低回答越确定，越高越有创造性
llm_temperature = 0.1

# DeepSeek V4 云端模型配置（llm_flag=2 时使用）
deepseek_model = "deepseek-v4-flash"
deepseek_base_url = "https://api.deepseek.com"
deepseek_api_key = "sk-bbe8d3e06ca04f94b9bbf7f507a0adce"

# text-embedding-v4 云端模型配置（embedding_flag=2 时使用 DashScope）
text_embedding_v4_model = "text-embedding-v4"
text_embedding_v4_api_key = "sk-f962060da74e4216bbea91982abdbb2a"

if __name__ == "__main__":

    # 测试 API 连接
    import requests
    import json

    print("🔍 正在测试 DeepSeek API 连接...")
    print(f"模型: {deepseek_model}")
    print(f"Base URL: {deepseek_base_url}")
    print(f"API Key: {deepseek_api_key[:10]}...（已隐藏）")
    print("-" * 50)

    # 测试简单的聊天补全
    headers = {
        "Authorization": f"Bearer {deepseek_api_key}",
        "Content-Type": "application/json",
    }

    data = {
        "model": deepseek_model,
        "messages": [{"role": "user", "content": "请用一句话介绍你自己"}],
        "max_tokens": 50,
        "temperature": 0.7,
    }

    try:
        response = requests.post(
            f"{deepseek_base_url}/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30,
        )

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            print("✅ API 连接成功！")
            print(f"📝 模型回复: {answer}")

            # 可选：显示使用统计
            if "usage" in result:
                usage = result["usage"]
                print(f"📊 Token 使用: {usage}")
        else:
            print(f"❌ API 请求失败 (HTTP {response.status_code})")
            print(f"错误信息: {response.text}")

    except requests.exceptions.Timeout:
        print("❌ 连接超时，请检查网络连接")
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误，请检查 API 地址和网络设置")
    except Exception as e:
        print(f"❌ 发生错误: {e}")
