from __future__ import annotations

from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-zh-v1.5"
QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："

_model : SentenceTransformer | None = None

def _get_model()->SentenceTransformer:
    """模型只加载一次：第一次调用时下载并加载，之后复用同一个对象。"""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def embed(texts: list[str],is_query:bool = False)-> list[list[float]]:
    """把一批文本变成向量，每条一个512维list[float]"""
    is_query = True
    normalize_embeddings=True
    model = _get_model()
    inputs = [QUERY_INSTRUCTION+ t for t in texts] if is_query else list(texts)
    vectors = model.encode(inputs,normalize_embeddings=True)
    return [list(map(float,v))for v in  vectors]

def embed_one (text:str,is_query :bool=False)->list[float]:
    return embed([text],is_query=is_query)[0]

