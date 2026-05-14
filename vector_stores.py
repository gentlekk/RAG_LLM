from langchain_chroma import Chroma
import config_data


class VectorStoresService(object):
    """
    向量存储服务
    """
    def __init__(self,embedding):
        self.embedding = embedding
        self.vector_store = Chroma(
            collection_name = config_data.collection_name,
            embedding_function = self.embedding,
            persist_directory = config_data.persist_directory
        )


    def get_retriever(self):
        """
        获取向量库的检索器 方便加入chain
        """
        return self.vector_store.as_retriever(search_kwargs = {"k" : config_data.similarity_threshold})

if __name__ == '__main__':
    from langchain_community.embeddings import DashScopeEmbeddings
    vector_store_service = VectorStoresService(DashScopeEmbeddings(model = "text-embedding-v4"))
    retriever = vector_store_service.get_retriever()
    print(retriever.invoke("180斤应该选择什么尺码"))