"""
文本上传WEB服务
"""
import time

import streamlit as st

from knowledge_base import KnowledgeBaseService

st.title("知识库更新服务")

if "service"  not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()

uploader_file = st.file_uploader(
    "上传文件",
    type = ["txt"],
    accept_multiple_files = False   # 是否允许上传多个文件 False不允许
)

if uploader_file is not None:
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024 #单位KB
    st.subheader(f"文件名:{file_name}")
    st.write(f"文件类型:{file_type} | 文件大小:{file_size : .2f}KB")
    # 文件内容 bytes -> decode(utf-8)
    text = uploader_file.getvalue().decode("utf-8")
    result = st.session_state["service"].upload_by_str(text,file_name)
    with st.spinner("上传中...."):         #在spinner执行代码的时候会有一个转圈动画
        time.sleep(1)
        st.write(result)