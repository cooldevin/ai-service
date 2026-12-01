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
    ``` 代码块里的 # 是注释（比如 bash），不是标题，不能拿来分节。
    """
    parts: list[tuple[str, str]] = []
    heading = ""
    buf: list[str] = []
    in_code = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            buf.append(line)
            continue
        m = None if in_code else re.match(r"^(#{1,3})\s+(.*)$", line)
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


def _pack(pieces: list[str], sep: str, chunk_size: int) -> list[str]:
    """把小片段按顺序攒成不超过 chunk_size 的块（单个片段本身超长时原样成块）。"""
    out: list[str] = []
    cur = ""
    for s in pieces:
        if cur and len(cur) + len(sep) + len(s) > chunk_size:
            out.append(cur)
            cur = s
        else:
            cur = f"{cur}{sep}{s}" if cur else s
    if cur:
        out.append(cur)
    return out


def _split_long_paragraph(para: str, chunk_size: int) -> list[str]:
    """一段话本身超过 chunk_size 时逐级往细切：句子 → 行 → 硬切。

    1. 先按中文句号/感叹号/问号切（句号保留在句尾），每句读起来还是完整的；
    2. 代码块、英文内容没有中文句号，单句仍超长就按换行切；
    3. 单行还超长（极少见），只能按字数硬切兜底。
    """
    if len(para) <= chunk_size:
        return [para]
    pieces: list[str] = []
    for s in re.split(r"(?<=[。！？])", para):
        if not s.strip():
            continue
        if len(s) <= chunk_size:
            pieces.append(s)
            continue
        for line_block in _pack(s.splitlines(keepends=True), "", chunk_size):
            if len(line_block) <= chunk_size:
                pieces.append(line_block)
            else:
                pieces.extend(line_block[k:k + chunk_size] for k in range(0, len(line_block), chunk_size))
    return _pack(pieces, "", chunk_size)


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
            # 但如果"重叠段 + 新段"已经超长，就放弃重叠，保证块不超过 chunk_size
            if len(cur[-1]) + len(p) <= chunk_size:
                cur = [cur[-1]]
                cur_len = len(cur[-1])
            else:
                cur, cur_len = [], 0
        cur.append(p)
        cur_len += len(p)
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks


def chunk_document(doc_id: str, text: str, chunk_size: int = 500) -> list[Chunk]:
    """整篇文档切分入口：先按标题分节，每节再按段落攒块，块号全局连续。

    定位说明：相邻块有重叠，下一块的开头落在上一块的 [char_start, char_end) 里，
    所以从上一块的 char_start 往后找，而不是从 char_end 往后找。
    """
    text = text.replace("\r\n", "\n")
    chunks: list[Chunk] = []
    pos = 0
    for heading, body in split_markdown_by_heading(text):
        sec_start = text.find(body, pos)
        if sec_start < 0:
            sec_start = pos
        search_from = sec_start
        for block in chunk_section(heading, body, chunk_size):
            i = text.find(block[:60], search_from)
            if i < 0:
                i = search_from
            # 块内段落用 "\n\n" 拼接，原文可能有多个空行，用块尾 60 字定位真实结束位置
            tail = block[-60:]
            j = text.find(tail, i)
            end = j + len(tail) if j >= 0 else i + len(block)
            chunks.append(Chunk(
                doc_id=doc_id,
                chunk_id=len(chunks),
                heading=heading,
                text=block,
                char_start=i,
                char_end=end,
            ))
            search_from = i
        pos = sec_start + len(body)
    return chunks