"""
文档切块（Chunking）手动快速验证脚本
【业务含义】：在不调用大模型和向量模型的前提下，快速测试 `chunk_document` 对真实 Markdown 文档的切分块数与长度分布。
"""

from pathlib import Path
from ai_service.rag.chunking import chunk_document

# `__file__` 是当前脚本文件路径；`.parent` 取其所在目录（`src/ai_service/`），再用 `/` 运算符拼接同级文件 `单测结果.md`
text = (Path(__file__).parent / "单测结果.md").read_text(encoding="utf-8")
chunks = chunk_document("单测结果.md", text)
print(f"原文 {len(text)} 字，切成 {len(chunks)} 块")
# 生成器表达式 `len(c.text) for c in chunks` 直接喂给 `sum()` / `max()`，无需先构造完整临时列表，更省内存；`:.0f` 表示四舍五入取整
print(f"平均每块 {sum(len(c.text) for c in chunks) / len(chunks):.0f} 字，最长 {max(len(c.text) for c in chunks)} 字")
# `chunks[0].text[:40]` 使用字符串切片取前 40 个字符做预览
print(f"第 0 块标题：{chunks[0].heading}，开头：{chunks[0].text[:40]}")
# 测试结果：
# uv run python src/ai_service/test_rag.py
# 原文 3603 字，切成 13 块
# 平均每块 334 字，最长 1371 字
# 第 0 块标题：验证接口，开头：```bash