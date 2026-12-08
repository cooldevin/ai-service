# from .chunking import chunk_document
from ai_service.rag.chunking import chunk_document
from .embeddings import MODEL_NAME

print(MODEL_NAME)
print(len(chunk_document("demo","# 标题 \n\n 一段正文")))
"""
37.把上面 demo 改成用 from ai_service.rag import chunking 的绝对导入写法，跑通。
38.故意把 MODEL_NAME 拼成 MODEL_NAM，看报错长什么样，再改回来——认识 ImportError 的脸。
    "Cannot find reference MODEL_NAM in ai_service.rag.embeddings "
39.在 demo 里加一行 print(__name__)，再用 -m 跑一次；然后在别的模块里 import 这个 demo，看 __name__ 变成了什么。
"""

print(__name__)

