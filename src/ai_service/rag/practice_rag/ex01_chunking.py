from dataclasses import dataclass


@dataclass
class Chunk:
    doc_id: str
    chunk_id: int
    heading: str
    text: str
    char_start: int
    char_end: int
"""
逻辑要求：

1. 按一至三级 Markdown 标题分节；标题前的开头保留，标题记为空串；空节不返回。
2. 每节先按空行拆段落；单段超过 `chunk_size` 时，按中文句末标点切句再攒，句号、问号、叹号留在句尾。
3. 按段落攒块。当前块再加下一段会超过 `chunk_size` 时先封块；下一块必须先带上上一块的最后一段，再继续攒，这一段就是重叠。
4. `chunk_document` 给所有块连续编号，编号从 0 开始；每块保留所属标题、正文和原文字符区间。带重叠块的字符位置允许小偏差，正文不能错。
5. 只用标准库。不要按固定字数硬切整篇文档。
"""

