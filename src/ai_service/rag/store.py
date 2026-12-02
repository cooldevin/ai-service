from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .chunking import Chunk


@dataclass
class StoredChunk:
    chunk_id: int
    heading: str
    text: str
    char_start: int
    char_end: int
    vector: list[float] = field(default_factory=list)
    score: float = 0.0  # 只在检索结果里填，入库时是 0.0


def _cosine(a: list[float], b: list[float]) -> float:
    """余弦相似度：点积除以两个长度的乘积。向量已归一化时，分母接近 1。"""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)
class JsonVectorStore:
    """一个 JSON 文件就是一个库：save() 落盘，load() 读盘，search() 查 Top-K。"""
    def __init__(self, path: str | Path = "data/rag_index.json"):
        self.path = Path(path)
        self.model = ""
        self.dim = 0
        self.chunks: list[StoredChunk] = []

    def add(self, chunks: list[Chunk], vectors: list[list[float]], model: str) -> None:
        """把切分结果和它对应的向量一起存进内存，顺序必须一一对应。"""
        assert len(chunks) == len(vectors), "块数和向量数对不上，先检查 embed 的输入"
        self.model = model
        self.dim = len(vectors[0]) if vectors else 0
        self.chunks = [
            StoredChunk(
                chunk_id=c.chunk_id,
                heading=c.heading,
                text=c.text,
                char_start=c.char_start,
                char_end=c.char_end,
                vector=v,
            )
            for c, v in zip(chunks, vectors)
        ]
    def save(self)->None:
        self.path.parent.mkdir(parents=True,exist_ok=True)
        data = {
            "model":self.model,
            "dim":self.dim,
            "chunks":[asdict(c) for c in self.chunks]
        }
        self.path.write_text(json.dumps(data,ensure_ascii=False,indent=2))

    @classmethod
    def load(cls, path: str | Path = "data/rag_index.json") -> "JsonVectorStore":
        """读盘：文件不存在会直接报错，说明你还没跑过建库脚本，先跑建库。"""
        store = cls(path)
        data = json.loads(store.path.read_text(encoding="utf-8"))
        store.model = data["model"]
        store.dim = data["dim"]
        store.chunks = [StoredChunk(**c) for c in data["chunks"]]
        return store

    def search(self, query_vector: list[float], top_k: int = 3) -> list[StoredChunk]:
        """暴力检索：每块都算一次余弦相似度，按分数从高到低取前 top_k 块。"""
        scored = [
            StoredChunk(**{**asdict(c), "score": _cosine(query_vector, c.vector)})
            for c in self.chunks
        ]
        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:top_k]