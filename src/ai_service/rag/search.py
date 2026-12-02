from __future__ import annotations

import sys

from .embeddings import embed_one
from .store import JsonVectorStore


def search(query: str, top_k: int = 3) -> None:
    store = JsonVectorStore.load()
    qv = embed_one(query, is_query=True)
    print(f"库：{store.model}，{len(store.chunks)} 块，{store.dim} 维")
    for i, c in enumerate(store.search(qv, top_k=top_k), start=1):
        print(f"\n[{i}] 分数 {c.score:.3f}｜标题：{c.heading or '（无标题）'}")
        print(c.text[:120].replace("\n", " "))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit('用法：uv run python -m ai_service.rag.search "你的问题"')
    search(" ".join(sys.argv[1:]))