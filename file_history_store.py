import json
import os
from typing import Sequence
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict

# keys 获取会话历史信息
def get_history(session_id):
    return FileChatMessageHistory(session_id,storage_path="./chat_history")


class FileChatMessageHistory(BaseChatMessageHistory):
    """Chat message history stored in a file."""
    def __init__(self,session_id,storage_path):
        self.session_id = session_id # 会话ID
        self.storage_path = storage_path # 不同会话ID的存储文件所在文件夹的路径
        # 完整的文件路径
        self.file_path = os.path.join(self.storage_path , self.session_id)

        # 创建存储文件夹
        os.makedirs((os.path.dirname(self.file_path)),exist_ok= True)


    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        """
        Add messages to the chat message history.
        """
        """
        messages是BaseMessage类的一个对象写入文件是一堆二进制,需要转化为字典
        [消息,消息,.....] -> [字典 , 字典,....] 
        """
        # 获取当前会话的所有消息
        all_messages = list(self.messages)
        # 将新消息添加到当前会话中
        all_messages.extend(messages)

        # 将数据存放在本地文件
        #keys 类对象(messages)写入文件得到的是一堆二进制,可以把BaseMessage消息转为字典 (借助json模块以及json字符串写入文件)
        # keys 官方提供message_to_dict 把单个消息对象转化成字典  单个消息对象(BaseMessage类示例) -> 字典
        # new_messages = []
        # for message in all_messages:
        #     d = messages_to_dict(message)
        #     new_messages.append(d)
        # 使用列表推导式
        new_messages = [message_to_dict(message) for message in all_messages]

        # 写入文件
        with open(self.file_path, "w",encoding="utf-8") as f:
            json.dump(new_messages, f, ensure_ascii=False, indent=2)


    @ property  #keys property把messages方法变成成员属性
    # 获取当前会话的所有消息
    def messages(self) -> list[BaseMessage]:
        """Get all messages from the chat message history."""
        #keys 当前存储的形式是[字典,字典,....]要转化为[BaseMessage类实例,BaseMessage类实例,....]
        # keys 官方提供messages_from_dict [字典 , 字典,......] -> [消息,消息,.......]
        try :
            with open(self.file_path, "r",encoding="utf-8") as f:
                message_data = json.load(f)
                return messages_from_dict(message_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        """Clear session messages."""
        with open(self.file_path, "w",encoding="utf-8") as f:
            json.dump([], f)


