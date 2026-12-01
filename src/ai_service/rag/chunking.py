from __future__ import annotations

import re

from  dataclasses import dataclass

@dataclass
class Chunk:
    # 文档名
    doc_id :str
    # 文档序号：从0开始
    chunk_id : int
    # 文档小节标题
    heading:str
    # 正文
    text:str
    # 起始字符位置(包含)
    char_start: int
    # 结束字符位置(不含) 左闭右开
    char_end:int

def split_markdown_by_heading(text: str) -> list[tuple[str, str]]:
    """按 Markdown 的 # / ## / ### 标题把全文拆成 (标题, 节正文) 的列表。

    没有标题的开头部分，标题记为空串，照样保留——丢了开头等于丢数据。
    """
    parts: list[tuple[str, str]] = []
    heading = ""
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            if buf or heading:
                parts.append((heading, "\n".join(buf).strip()))
            heading = m.group(2).strip()
            buf = []
        else:
            buf.append(line)
    if buf or heading:
        parts.append((heading, "\n".join(buf).strip()))
    return [(h, b) for h, b in parts if b]


def _split_long_paragraph(para: str, chunk_size: int) -> list[str]:
    """一段话本身超过 chunk_size 时，按中文句号/感叹号/问号切成句子再攒。

    句号保留在句尾（用 (?<=[。！？]) 切），这样每句读起来还是完整的。
    """
    if len(para) <= chunk_size:
        return [para]
    sentences = [s for s in re.split(r"(?<=[。！？])", para) if s.strip()]
    out, cur = [], ""
    for s in sentences:
        if cur and len(cur) + len(s) > chunk_size:
            out.append(cur)
            cur = s
        else:
            cur += s
    if cur:
        out.append(cur)
    return out


def chunk_section(heading: str, body: str, chunk_size: int = 500) -> list[str]:
    """把一节正文按段落攒成块。相邻两块共用上一块的最后一段做重叠。

    为什么重叠用“整段”而不是“截 75 个字”：截字可能把一句话拦腰切断，
    整段重叠保证重叠部分本身就是完整的一段话，读得通。
    """
    paras: list[str] = []
    for p in body.split("\n\n"):
        p = p.strip()
        if p:
            paras.extend(_split_long_paragraph(p, chunk_size))
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for p in paras:
        if cur and cur_len + len(p) > chunk_size:
            chunks.append("\n\n".join(cur))
            # 下一块从上一块的最后一段开始：这就是重叠，别漏了这行
            cur = [cur[-1]]
            cur_len = len(cur[-1])
        cur.append(p)
        cur_len += len(p)
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks


def chunk_document(doc_id: str, text: str, chunk_size: int = 500) -> list[Chunk]:
    """整篇文档切分入口：先按标题分节，每节再按段落攒块，块号全局连续。"""
    chunks: list[Chunk] = []
    pos = 0
    for heading, body in split_markdown_by_heading(text):
        start = text.find(body, pos)
        for block in chunk_section(heading, body, chunk_size):
            i = text.find(block[:60], start)
            chunks.append(Chunk(
                doc_id=doc_id,
                chunk_id=len(chunks),
                heading=heading,
                text=block,
                char_start=i if i >= 0 else start,
                char_end=(i + len(block)) if i >= 0 else start + len(block),
            ))
            start = chunks[-1].char_end
    return chunks