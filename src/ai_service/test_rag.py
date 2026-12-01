from pathlib import Path
from ai_service.rag.chunking import chunk_document

text = (Path(__file__).parent / "单测结果.md").read_text(encoding="utf-8")
chunks = chunk_document("单测结果.md", text)
print(f"原文 {len(text)} 字，切成 {len(chunks)} 块")
print(f"平均每块 {sum(len(c.text) for c in chunks) / len(chunks):.0f} 字，最长 {max(len(c.text) for c in chunks)} 字")
print(f"第 0 块标题：{chunks[0].heading}，开头：{chunks[0].text[:40]}")
# 测试结果：
# uv run python src/ai_service/test_rag.py
# 原文 3603 字，切成 13 块
# 平均每块 334 字，最长 1371 字
# 第 0 块标题：验证接口，开头：```bash