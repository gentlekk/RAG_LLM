md5_path = "./md5.txt"

# chroma
collection_name = "rag"
persist_directory = "./chroma_db"

#spliter
chunk_size = 1000
chunk_overlap = 100
separators = ['\n\n', '\n', ' ', '']
max_spliter_char_number = 1000  # 文本分割阈值

#相似度阈值
similarity_threshold = 1    # 检索返回匹配的文档数量

#编码模型
embedding_model = "text-embedding-v4"
#聊天模型
chat_model = "qwen3-max"

#
session_config = {
    "configurable": {
        "session_id": "user_001",
    }
}