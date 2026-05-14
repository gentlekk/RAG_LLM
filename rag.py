from langchain_community.chat_models import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
from vector_stores import VectorStoresService
import config_data as config
from file_history_store import get_history


def print_prompt( prompt):
    print("="*10,"提示词start","="*10)
    print(prompt.to_string())
    print("="*10,"提示词end","="*10)
    return  prompt

class RagService(object):
    """
    RAG服务
    """
    def __init__(self):
        self.vector_stores_service = VectorStoresService(
            DashScopeEmbeddings(model = config.embedding_model)
        )
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system" , "以我提供的已知参考资料为主,简洁专业的回答用户问题,参考资料{context}"),
                ("system" , "并且我提供历史对话记录如下:"),
                MessagesPlaceholder("history"),
                ("user" , "用户提问:{input}")
            ]
        )
        self.chat_model = ChatTongyi(model = config.chat_model)
        self.chain = self.__get_chain()

    def __get_chain(self):
        """
        最终的执行链
        :return:
        """
        def formate_document(docs: list[str]):
            """
            :param docs:
            :return: 字符串形式
            """
            if not docs:
                return "无此参考资料"
            formate_str = ""
            for doc in docs:
                formate_str += f"文档片段:{doc.page_content} \n 文档元数据:{doc.metadata} \n\n"
            return formate_str

        retriever = self.vector_stores_service.get_retriever()

        def formate_for_retriever(value : dict) -> str:
            return value["input"]

        def formate_for_template(value):
            new_dic = {
                "input" : value["input"]["input"],
                "history" : value["input"]["history"],
                "context" : value["context"]
            }
            return new_dic

        chain = (
            {
                "input" : RunnablePassthrough() ,
             "context" : formate_for_retriever | retriever | formate_document
             } | RunnableLambda(formate_for_template) | self.prompt_template | print_prompt |self.chat_model | StrOutputParser()
        )

        conversation_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key = "input",       # 输入消息的key
            history_messages_key = "history"        # 用户输入在模板中的占位符
        )


        return conversation_chain

if __name__ == '__main__':
    session_config = {
        "configurable" : {
            "session_id" : "user_001"
        }
    }
    print(RagService().chain.invoke({"input":"大学生应该穿什么颜色衣服"},session_config))