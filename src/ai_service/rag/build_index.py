from __future__ import annotations

from pathlib import Path

from .chunking import chunk_document
from .embeddings import MODEL_NAME, embed
from .store import JsonVectorStore


def build(docs_dir: str = "data/docs", index_path: str = "data/rag_index.json") -> None:
    files = sorted(Path(docs_dir).glob("*.md"))
    if not files:
        raise SystemExit(f"{docs_dir} 下没有 .md 文件，先把语料放进去再跑")
    all_chunks = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        chunks = chunk_document(f.name, text)
        all_chunks.extend(chunks)
        print(f"{f.name}：原文 {len(text)} 字，切成 {len(chunks)} 块")
    vectors = embed([c.text for c in all_chunks])
    store = JsonVectorStore(index_path)
    store.add(all_chunks, vectors, model=MODEL_NAME)
    store.save()
    print(f"入库完成：共 {len(all_chunks)} 块，向量 {store.dim} 维，存到 {index_path}")


if __name__ == "__main__":
    build()