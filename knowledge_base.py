"""
知识库
"""
import os
import config_data
import hashlib
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from datetime import datetime

def check_md5(md5_str : str):
    """
    检查传入的md5是否被处理过了
    :return  False代表没有被处理过 True代表文件被处理过了
    """
    if not os.path.exists(config_data.md5_path):
        # 如果文件不存在代表md5肯定没背处理过返回False
        with open(config_data.md5_path,"w",encoding="utf-8") as f:
            f.write("")
            return False
    else:
        # 文件存在 里面没内容 或者有内容 读取文件
        for line in open(config_data.md5_path,"r",encoding="utf-8").readlines():
            line = line.strip() # 去掉换行符
            if line.strip() == md5_str:
                return True
    return  False


def save_md5 (md5_str : str):
    """
    保存md5
    """
    with open(config_data.md5_path , "a" , encoding="utf-8") as f:
        f.write(md5_str + "\n")

def get_string_md5(md5_str : str,encoding = "utf-8"):
    """
    获取字符串的md5
    """
    #将字符串转为 bytes字节数组
    str_bytes = md5_str.encode( encoding =  encoding)
    # 创建md5对象
    md5_obj = hashlib.md5()
    md5_obj.update(str_bytes) # 更新md5对象 传入即将要转换的字节数组
    md5_hex = md5_obj.hexdigest() # 获取md5对象转换后的16进制字符串
    return md5_hex

class KnowledgeBaseService:
    """
    知识库服务
    """
    def __init__(self):
        """
        初始化
        """
        self.chroma =  Chroma(
            collection_name = config_data.collection_name,  # 指定向量库名称
            embedding_function = DashScopeEmbeddings(model = "text-embedding-v4"),  # 指定模型
            persist_directory = config_data.persist_directory   # 指定向量存储目录
        )# 向量存储的示例 chroma向量库对象
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size = config_data.chunk_size,
            chunk_overlap = config_data.chunk_overlap,
            separators =config_data.separators ,
            length_function = len
        ) # 文本分割的对象

    def upload_by_str(self,data: str,filename):
        """
        将传入的字符串进行向量化传入向量库中
        """
        md5_hex = get_string_md5(data)
        if check_md5(md5_hex):
            # print("文件已经处理过了")
            return "[内容]已经存在知识库中"
        if len(data) > config_data.max_spliter_char_number:
            knowledge_chunks : list[str] = self.spliter.split_text( data)
        else:
            knowledge_chunks = [data]

        metadata = {
            "filename" : filename,
            "create_time" : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator" : "kkk"
        }
        self.chroma.add_texts(          # 内容加载到向量数据库
            knowledge_chunks,
            metadatas=[metadata for _ in range(len(knowledge_chunks))]
        )
        save_md5(md5_hex)
        return "[内容]成功上传向量库"

if __name__ == '__main__':
    service = KnowledgeBaseService()
    print(service.upload_by_str("我怕靠谱带只剩玫瑰一片", "玫瑰.txt"))
    print(service.upload_by_str("送你一朵小红花", "小红花.txt"))
