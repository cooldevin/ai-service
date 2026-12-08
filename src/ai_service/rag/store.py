"""
极简 JSON 向量库（Vector Store）
【业务含义】：把切分好的文档块及对应向量保存到本地 JSON 文件，并在提问时按余弦相似度检索最相关的 Top-K 块。
【为什么先用 JSON 手写而不是直接上 Milvus / Chroma】：
数据量在几百到几千块以内时，纯 Python 暴力算一遍余弦相似度只需几毫秒，零外部数据库部署成本，同时能直观理解向量检索的底层数学原理。
"""

from __future__ import annotations

import json
import math
# `dataclass` 自动生成 `__init__`、`__repr__` 等样板代码（类似 Java Lombok `@Data`）；
# `asdict` 可把 dataclass 实例递归转成普通字典 `dict`，方便序列化成 JSON；
# `field(default_factory=list)` 用于给可变类型（列表/字典）设置默认值。
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .chunking import Chunk


@dataclass
class StoredChunk:
    """持久化存储的文档块数据结构：在原 `Chunk` 基础上多存了 `vector`（向量）和 `score`（检索相似度分数）。"""

    chunk_id: int
    heading: str
    text: str
    char_start: int
    char_end: int
    # 为什么必须写 `field(default_factory=list)` 而不能直接写 `vector: list[float] = []`：
    # Python 中如果直接用可变对象 `[]` 作为类属性/函数参数默认值，所有实例会共享同一块列表内存！
    # `default_factory=list` 保证每次创建新实例时都会调用 `list()` 生成一个独立的新空列表。
    vector: list[float] = field(default_factory=list)
    score: float = 0.0  # 只在检索结果里填，入库时是 0.0


def _cosine(a: list[float], b: list[float]) -> float:
    """
    余弦相似度计算：点积除以两个向量模长（长度）的乘积，结果范围 [-1, 1]，越接近 1 语义越相似。
    向量已做过 L2 归一化时，na 和 nb 都接近 1。
    """
    # `zip(a, b)` 把两个列表按位置两两配对成元组 `(x, y)`，再用生成器表达式求和算出点积
    dot = sum(x * y for x, y in zip(a, b))
    # 计算向量 a 和 b 的欧几里得模长（各分量平方和开根号）
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    # 防除零保护：如果出现全 0 向量直接返回 0.0，避免触发 `ZeroDivisionError`
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class JsonVectorStore:
    """一个 JSON 文件就是一个向量库：`save()` 落盘，`load()` 读盘，`search()` 查 Top-K。"""

    def __init__(self, path: str | Path = "data/rag_index.json"):
        # 无论调用方传入字符串还是 Path 对象，统一转成 `Path` 方便后续调用 `.parent`、`.read_text()` 等方法
        self.path = Path(path)
        self.model = ""
        self.dim = 0
        self.chunks: list[StoredChunk] = []

    def add(self, chunks: list[Chunk], vectors: list[list[float]], model: str) -> None:
        """把切分结果和它对应的向量一起存进内存，顺序必须一一对应。"""
        # `assert` 契约校验：开发期尽早暴露“文档块数量和向量数量不一致”的致命 Bug
        assert len(chunks) == len(vectors), "块数和向量数对不上，先检查 embed 的输入"
        self.model = model
        # 取第 0 条向量的长度作为向量维度（如 512）；如果列表为空则维度记为 0
        self.dim = len(vectors[0]) if vectors else 0
        # 列表推导式 + `zip(chunks, vectors)`：把每个 `Chunk` 和对应的向量合并构造为 `StoredChunk`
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

    def save(self) -> None:
        """把内存里的模型信息与全部向量块持久化写入 JSON 文件。"""
        # `parents=True` 自动递归创建不存在的父目录（如 `data/`），`exist_ok=True` 目录已存在时不报错
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "model": self.model,
            "dim": self.dim,
            "chunks": [asdict(c) for c in self.chunks],
        }
        # `ensure_ascii=False` 让中文原样输出而不是被转义成 `\u4e2d\u6587`；`indent=2` 美化缩进方便肉眼检查文件
        # 显式指定 `encoding="utf-8"`，避免 Windows 默认用 GBK 写入导致 `load()` 按 UTF-8 读取时报错
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path = "data/rag_index.json") -> "JsonVectorStore":
        """
        类方法（工厂方法，类似 Java 的静态工厂方法 `JsonVectorStore.load(...)`）：
        从磁盘读取 JSON 文件并还原成一个可用的 `JsonVectorStore` 实例。
        文件不存在会直接报错，说明还没跑过建库脚本，需先跑建库。
        """
        # `@classmethod` 的第一个参数是类本身 `cls`（即 `JsonVectorStore`），`cls(path)` 等价于调用 `__init__` 创建实例
        store = cls(path)
        data = json.loads(store.path.read_text(encoding="utf-8"))
        store.model = data["model"]
        store.dim = data["dim"]
        # `**c` 是字典解包语法（类似把 `{"chunk_id": 0, "heading": ...}` 展开为关键字参数 `chunk_id=0, heading=...` 传给构造函数）
        store.chunks = [StoredChunk(**c) for c in data["chunks"]]
        return store

    def search(self, query_vector: list[float], top_k: int = 3) -> list[StoredChunk]:
        """暴力检索：每块都算一次余弦相似度，按分数从高到低取前 `top_k` 块。"""
        # `{**asdict(c), "score": ...}`：复制原 StoredChunk 的全部字段字典，并用新算出的 `"score"` 覆盖旧值，
        # 这样不会污染内存里 `self.chunks` 原始对象的 `score` 字段（保持无副作用）
        scored = [
            StoredChunk(**{**asdict(c), "score": _cosine(query_vector, c.vector)})
            for c in self.chunks
        ]
        # `key=lambda c: c.score`：匿名函数指定按对象的 `score` 属性排序；`reverse=True` 表示降序（分数高的排前面）
        scored.sort(key=lambda c: c.score, reverse=True)
        # 列表切片 `[:top_k]`：只返回前 `top_k` 条（即使总数不足 `top_k` 也不会越界报错）
        return scored[:top_k]