"""
文档切分（Chunking）—— RAG 流水线的第一步。

================================================================================
一、RAG 是什么？
================================================================================
RAG = Retrieval-Augmented Generation，检索增强生成。

大模型本身只知道训练时见过的公开知识，不知道你的私有资料（项目文档、接口说明、
测试记录……）。RAG 的思路很简单：

    先从你的资料里“查”出和问题最相关的几段，再把这几段连同问题一起交给模型，
    让模型“照着资料回答”。

打个比方：模型是一个聪明但没读过你资料的同事。RAG 就是你在他回答前，
先从资料柜里抽出最相关的几页递给他，他看着这几页作答——既不用他背下所有资料，
也能减少他“瞎编”（幻觉）。

================================================================================
二、RAG 完整流程（两个阶段）
================================================================================

【离线阶段：建索引 —— 提前把资料整理好】

    原始文档 ──① 切分──> 文本块(Chunk) ──② 向量化──> 向量 ──③ 入库──> 向量数据库

    ① 切分（本文件负责）：把长文档切成一块块几百字的小段。
    ② 向量化（Embedding）：用 embedding 模型把每块文字变成一串数字（向量），
       比如 1024 个浮点数。语义相近的文字，向量在空间里也挨得近。
       例："流式接口怎么调" 和 "6. 流式对话 curl -N ..." 的向量距离会很近。
    ③ 入库：把 (向量, 块原文, doc_id, 位置等元数据) 存进向量数据库
       （如 Chroma / Milvus / pgvector），方便之后按相似度快速查找。

【在线阶段：问答 —— 用户每提一个问题时执行】

    用户问题 ──④ 向量化──> 问题向量 ──⑤ 相似度检索──> Top-K 个最相关块
            ──⑥ 拼进 Prompt──> 大模型 ──⑦ 生成──> 答案（可附带出处）

    ④ 用同一个 embedding 模型把问题也变成向量。
    ⑤ 在向量库里找和问题向量最相似（通常用余弦相似度）的 K 个块，K 一般 3~10。
    ⑥ 把这 K 块原文拼成“参考资料”，和问题一起放进提示词，例如：
           请根据以下资料回答问题，资料里没有的就说不知道。
           [资料1] ...  [资料2] ...
           问题：流式接口怎么调？
    ⑦ 模型基于资料生成答案。因为每块都记了 doc_id 和 char_start/char_end，
       还能告诉用户“答案出自 单测结果.md 第 x 字附近”。

================================================================================
三、为什么必须先切分，而不是把整篇文档直接给模型？
================================================================================
1. 上下文装不下、也太贵：
   知识库可能有成百上千篇文档，模型上下文窗口放不下；就算放得下，
   每次提问都塞全文，token 费用和响应延迟都会成倍增长。
   而且上下文越长，模型越容易忽略中间部分（lost in the middle）。

2. 检索不准：
   一个向量只能代表一段文字的“平均意思”。一整篇讲了十个话题的文档，
   它的向量是十个话题的混合体，跟任何一个具体问题都“不太像”。
   切成小块后，每块话题单一，问题才能精准命中对应的那一块。

================================================================================
四、切多大合适？（本文件默认 chunk_size=500 字）
================================================================================
- 太大：一块里混了多个话题，向量语义被稀释，检索不准；被召回后还会把大量
  无关内容塞给模型，浪费 token、干扰回答。
  （例：曾经切出过一个 1371 字的块，把七八个接口的 curl 命令全混在一起。）
- 太小：一块缺少上下文，单独看不知所云，向量几乎是噪音。
  （例：只有一句 "uv run pytest -v 全绿" 的块，看不出是哪个项目、测什么。）
- 原则：一块最好是“一个能独立读懂的完整意思”。
  所以本文件的策略是：优先沿自然边界切（标题 → 段落），实在太长才往细切
  （句子 → 行 → 硬切）。

================================================================================
五、为什么要重叠（overlap）？
================================================================================
切分时，一个完整的意思可能正好跨在两块的边界上，被“拦腰剪断”。
重叠 = 新块开头重复上一块结尾的一段，这样边界附近的内容至少在某一块里是完整的。

代价：重叠越大，块数越多（存储、embedding 成本上升），检索时相邻块内容相似，
容易一起挤进 Top-K，导致结果重复、真正不同的信息被挤掉。
一般重叠 10%~20% 就够；本文件用“上一块的最后一整段”做重叠（见 chunk_section）。

================================================================================
六、本文件的切分流程总览
================================================================================
    chunk_document(整篇文本)
      └─ split_markdown_by_heading   按 #/##/### 标题分成若干“节”
           └─ chunk_section          每节按空行分段，把段落攒成 ≤chunk_size 的块（带重叠）
                └─ _split_long_paragraph   单段超长时：句子 → 行 → 硬切
                     └─ _pack              通用工具：把小片段按顺序攒成不超长的块
      最后为每块计算它在原文中的位置 [char_start, char_end)，包装成 Chunk 对象。
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """一个文本块：RAG 中检索和送给模型的最小单位。

    除了正文 text，还带上“元数据”（来自哪篇文档、哪一节、原文哪个位置）。
    元数据在 RAG 里很重要：
      - 检索后可以告诉用户答案出处（引用 / 溯源）；
      - 可以按 doc_id 过滤（只在某几篇文档里搜）；
      - 可以根据位置把相邻块合并、或去掉重叠部分的重复。
    """

    # 文档名 / 文档唯一标识，例如 "单测结果.md"
    doc_id: str
    # 块序号：在整篇文档内从 0 开始全局连续编号
    chunk_id: int
    # 该块所属小节的标题（没有标题的开头部分为空串）。
    # 实践中常把标题拼到正文前再做 embedding，给块补充上下文，提高检索准确度。
    heading: str
    # 块正文：将来会被向量化，并在检索命中后拼进 prompt 交给模型
    text: str
    # 在原文中的起始字符位置（包含）
    char_start: int
    # 在原文中的结束字符位置（不含），即左闭右开区间 [char_start, char_end)
    char_end: int


def split_markdown_by_heading(text: str) -> list[tuple[str, str]]:
    """第一层切分：按 Markdown 的 # / ## / ### 标题把全文拆成 (标题, 节正文) 列表。

    为什么先按标题切？
        标题是作者自己划定的“话题边界”，同一节内讲的是同一件事。
        沿着它切，最不容易把一个完整的意思拆散，这是最自然、最优先的切分边界。

    两个细节：
      1. 没有标题的开头部分，标题记为空串，照样保留——丢了开头等于丢数据。
      2. ``` 代码块里的 # 是注释（比如 bash 的 "# 1. 健康检查"），不是标题，
         不能拿来分节，否则一个代码块会被拆得七零八落。

    返回示例：[("验证接口", "```bash\\n# 1. 健康检查\\ncurl ..."), ("下一节标题", "...")]
    """
    parts: list[tuple[str, str]] = []  # 结果：[(标题, 正文), ...]
    heading = ""                       # 当前所在节的标题
    buf: list[str] = []                # 当前节已收集的正文行
    in_code = False                    # 当前是否处在 ``` 代码块内部

    for line in text.splitlines():
        # 遇到 ``` 就切换“是否在代码块内”的状态（开始 ↔ 结束）
        if line.lstrip().startswith("```"):
            in_code = not in_code
            buf.append(line)  # ``` 本身也属于正文，保留
            continue

        # 只有在代码块外，才尝试识别标题：1~3 个 # 后跟空白，再跟标题文字
        m = None if in_code else re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            # 遇到新标题 → 把上一节收尾存起来
            if buf or heading:
                parts.append((heading, "\n".join(buf).strip()))
            # 开始新的一节
            heading = m.group(2).strip()
            buf = []
        else:
            # 普通行 → 归入当前节正文
            buf.append(line)

    # 循环结束，别忘了最后一节
    if buf or heading:
        parts.append((heading, "\n".join(buf).strip()))

    # 去掉正文为空的节（比如两个标题紧挨着），空块对检索毫无价值
    return [(h, b) for h, b in parts if b]


def _pack(pieces: list[str], sep: str, chunk_size: int) -> list[str]:
    """通用工具：把小片段按顺序“攒”成不超过 chunk_size 的块。

    就像往箱子里装东西：一件件往里放，再放就超重了，就封箱，换一个新箱子。
    单个片段本身就超长时，它会独占一个箱子（由调用方再进一步处理）。

    pieces: 待攒的片段（句子、行等），保持原有顺序
    sep:    片段之间的连接符（段落用 "\\n\\n"，句子/带换行的行用 ""）
    """
    out: list[str] = []
    cur = ""  # 当前正在装的“箱子”
    for s in pieces:
        if cur and len(cur) + len(sep) + len(s) > chunk_size:
            # 再放就超了 → 封箱，s 作为新箱子的第一件
            out.append(cur)
            cur = s
        else:
            # 还放得下 → 接到当前箱子后面
            cur = f"{cur}{sep}{s}" if cur else s
    if cur:
        out.append(cur)  # 最后一个箱子
    return out


def _split_long_paragraph(para: str, chunk_size: int) -> list[str]:
    """兜底切分：一段话本身就超过 chunk_size 时，逐级往更细的边界切。

    切分粒度从粗到细（越粗越能保留完整语义，越细越能保证不超长）：
      1. 句子：按中文句号/感叹号/问号切，标点保留在句尾，每句读起来仍然完整；
      2. 行：  代码块、英文内容没有中文句号，单句仍超长时按换行切；
               （用 keepends=True 保留换行符，拼回去和原文一字不差，便于后续定位）
      3. 硬切：单行还超长（极少见，比如一行超长的 JSON），只能按字数硬切。
               这会切断语义，所以放在最后，作为保证“块不超长”的最后防线。

    切细之后，再用 _pack 把碎片重新攒成尽量接近 chunk_size 的块，
    避免产生一堆太小的碎块（太小的块缺乏上下文，检索效果差）。
    """
    if len(para) <= chunk_size:
        return [para]

    pieces: list[str] = []
    # (?<=[。！？]) 是“后顾断言”：在这些标点之后切，但不吃掉标点本身
    for s in re.split(r"(?<=[。！？])", para):
        if not s.strip():
            continue
        if len(s) <= chunk_size:
            pieces.append(s)  # 第 1 级：句子够短，直接用
            continue
        # 第 2 级：句子仍超长 → 按行切，再把行攒成不超长的块
        for line_block in _pack(s.splitlines(keepends=True), "", chunk_size):
            if len(line_block) <= chunk_size:
                pieces.append(line_block)
            else:
                # 第 3 级：单行仍超长 → 按 chunk_size 硬切
                pieces.extend(
                    line_block[k:k + chunk_size] for k in range(0, len(line_block), chunk_size)
                )
    # 把所有碎片重新攒成尽量满的块
    return _pack(pieces, "", chunk_size)


def chunk_section(heading: str, body: str, chunk_size: int = 500) -> list[str]:
    """第二层切分：把一节正文按段落攒成块，相邻两块共用“上一块的最后一段”做重叠。

    步骤：
      1. 按空行（"\\n\\n"）把正文分成段落——段落是标题之下的次一级自然边界；
      2. 超长段落交给 _split_long_paragraph 切细；
      3. 把段落依次装进当前块，装不下就封块，下一块以上一块的最后一段开头（重叠）。

    为什么重叠用“整段”而不是固定“截 75 个字”？
        截字可能把一句话拦腰切断，重叠部分本身就读不通；
        整段重叠保证重叠部分是完整的一段话。

    为什么有时放弃重叠？
        如果“重叠段 + 新段”已经超过 chunk_size，强行重叠会让块接近 2 倍大小，
        违背了控制块大小的初衷，此时宁可不重叠。
    """
    # 1~2. 切成段落，超长段落再切细
    paras: list[str] = []
    for p in body.split("\n\n"):
        p = p.strip()
        if p:
            paras.extend(_split_long_paragraph(p, chunk_size))

    # 3. 把段落攒成块
    chunks: list[str] = []
    cur: list[str] = []  # 当前块包含的段落
    cur_len = 0          # 当前块的字数（不含段落间的连接符，近似值）
    for p in paras:
        if cur and cur_len + len(p) > chunk_size:
            # 装不下了 → 封块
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
        chunks.append("\n\n".join(cur))  # 最后一块
    return chunks


def chunk_document(doc_id: str, text: str, chunk_size: int = 500) -> list[Chunk]:
    """整篇文档切分入口（RAG 离线建索引的第①步）。

    流程：先按标题分节 → 每节再按段落攒块 → 给每块编号并算出它在原文中的位置。
    返回的 Chunk 列表，下一步会逐块做 embedding 并存入向量库。

    为什么要记录位置 [char_start, char_end)？
        检索命中后可以回到原文高亮出处（引用溯源），也可以把相邻块拼回更大的上下文。

    定位方法：
        块的文字来自原文，所以用块开头 60 个字在原文里 find 就能找到起点，
        用块结尾 60 个字找到终点（块内段落用 "\\n\\n" 重新拼接过，原文可能有多个空行，
        所以终点不能简单用 起点+len(block)）。
        注意：相邻块有重叠，下一块的开头落在上一块的 [char_start, char_end) 里，
        所以下一次要从上一块的 char_start 往后找，而不是从 char_end 往后找。
    """
    # 统一换行符，保证和 split_markdown_by_heading 里 splitlines 的结果能对上
    text = text.replace("\r\n", "\n")

    chunks: list[Chunk] = []
    pos = 0  # 下一节在原文中的搜索起点，保证按顺序往后找，不会找回前面重复的内容
    for heading, body in split_markdown_by_heading(text):
        # 定位这一节正文在原文中的起点
        sec_start = text.find(body, pos)
        if sec_start < 0:
            sec_start = pos
        search_from = sec_start

        for block in chunk_section(heading, body, chunk_size):
            # 用块开头 60 字定位起点
            i = text.find(block[:60], search_from)
            if i < 0:
                i = search_from
            # 用块尾 60 字定位真实结束位置
            tail = block[-60:]
            j = text.find(tail, i)
            end = j + len(tail) if j >= 0 else i + len(block)

            chunks.append(Chunk(
                doc_id=doc_id,
                chunk_id=len(chunks),  # 全局连续编号
                heading=heading,
                text=block,
                char_start=i,
                char_end=end,
            ))
            # 下一块可能和本块重叠，所以从本块起点（而非终点）往后找
            search_from = i
        # 下一节从本节正文之后开始找
        pos = sec_start + len(body)
    return chunks
