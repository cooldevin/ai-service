from __future__ import annotations

import asyncio
import sys

from ai_service import llm
from ai_service.rag.embeddings import embed_one
from ai_service.rag.store import StoredChunk, JsonVectorStore

SYSTEM_PROMPT = """
你是一个企业知识库问答助手，只根据下面给出的[资料]回答问题。
规则：
1. 答案必须能在资料里找到依据，不要用你自己的知识补充；
2. 回答后注明依据，例如“依据：资料 1、资料 3”；
3. 如果资料里没有相关内容，直接说“资料里没有相关内容”，不要猜。
"""
# 最高分低于它，说明库里没有依据，直接拒答
MIN_SCORE = 0.3


def build_prompt(question: str, chunks: list[StoredChunk]) -> str:
    """把 Top-K 块拼成一段带编号的“资料”，再接上用户问题。"""
    parts = []
    for i, c in enumerate(chunks, start=1):
        parts.append(f"[资料 {i}]标题：{c.heading or '（无标题）'}\n{c.text}")
    context = "\n\n---\n\n".join(parts)
    return f"[资料]\n{context}\n\n[问题]\n{question}"


async def answer_question(question: str, top_k: int = 3, min_score: float = MIN_SCORE) -> dict:
    """问答主流程：检索 -> 判分 -> 拼 Prompt -> 调模型 -> 返回答案 + 引用。"""
    store = JsonVectorStore.load()
    qv = embed_one(question, is_query=True)
    results = store.search(qv, top_k=top_k)
    if not results or results[0].score < min_score:
        return {
            "answer": "资料里没有相关内容，无法回答这个问题。",
            "refused": True,
            "sources": [
                {"chunk_id": c.chunk_id, "heading": c.heading, "score": round(c.score, 3)}
                for c in results
            ],
            "model": "",
            "input_tokens": 0,
            "output_tokens": 0,
            "duration_ms": 0,
        }
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_prompt(question, results)},
    ]
    result = await llm.chat_resilient(messages, temperature=0.2)
    return {
        "answer": result["reply"],
        "refused": False,
        "sources": [
            {"chunk_id": c.chunk_id, "heading": c.heading, "score": round(c.score, 3)}
            for c in results
        ],
        "model": result["model"],
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "duration_ms": result["duration_ms"],
    }


async def _main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit('用法：uv run python -m ai_service.rag.qa "你的问题"')
    question = " ".join(sys.argv[1:])
    result = await answer_question(question)
    print(f"问题：{question}")
    print(f"\n答案：{result['answer']}")
    print("\n引用：")
    for s in result["sources"]:
        print(f"  [chunk {s['chunk_id']}] 分数 {s['score']:.3f}｜{s['heading'] or '（无标题）'}")


if __name__ == "__main__":
    asyncio.run(_main())

"""
🌟🌟
验证：
uv run python -m ai_service.rag.qa "你的问题"
Loading weights: 100%|█████████████████████████████████████████████████████████████| 71/71 [00:00<00:00, 1340.54it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
问题：你的问题

答案：资料里没有相关内容。依据：资料 1、资料 2、资料 3 中未包含针对“你的问题”的具体说明或答案。

引用：
  [chunk 0] 分数 0.421｜验证接口
  [chunk 4] 分数 0.386｜验证接口
  [chunk 6] 分数 0.360｜验证接口
"""