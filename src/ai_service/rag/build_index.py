"""
RAG 离线建库脚本（Build Index）
【业务含义】：读取本地 Markdown 知识库文件 -> 按规则切分成文本块 -> 调用 Embedding 模型生成向量 -> 持久化写入本地 JSON 向量库。
【运行方式】：在项目根目录执行 `uv run python -m ai_service.rag.build_index`
"""

from __future__ import annotations

# `pathlib.Path` 是 Python 3 现代面向对象的路径操作类（替代老式的 `os.path` 字符串拼接，自动兼容 Windows `\` 与 Linux `/`）
from pathlib import Path

# 相对导入（开头的 `.` 表示“当前包 `ai_service.rag` 下”）：
# 为什么用相对导入：包内模块互相引用时写 `.chunking`，以后即使整个 `rag` 包改名或移动目录，内部引用也不容易断
from .chunking import chunk_document
from .embeddings import MODEL_NAME, embed
from .store import JsonVectorStore


def build(docs_dir: str = "data/docs", index_path: str = "data/rag_index.json") -> None:
    """扫描 `docs_dir` 下所有 `.md` 文件，切块并向量化后保存到 `index_path`。"""
    # `Path(docs_dir).glob("*.md")` 找出目录下所有 `.md` 文件；
    # 为什么套一层 `sorted(...)`：不同操作系统遍历文件夹的返回顺序不固定，排序后能保证每次建库块顺序一致、结果可复现
    files = sorted(Path(docs_dir).glob("*.md"))
    # Python 中空列表 `[]` 在布尔上下文中判定为 False，所以用 `if not files:` 判断列表是否为空（比 `len(files) == 0` 更地道）
    if not files:
        # `raise SystemExit(...)`：脚本式报错退出——直接向控制台打印提示并以非 0 状态码结束进程，不打出一长串让使用者困惑的 Traceback
        raise SystemExit(f"{docs_dir} 下没有 .md 文件，先把语料放进去再跑")

    all_chunks = []
    for f in files:
        # `read_text(encoding="utf-8")` 一次性读取整个文件为字符串；
        # 为什么必须显式写 `encoding="utf-8"`：Windows 下 Python 默认编码可能是 GBK，读含中文的 Markdown 文件如果不指定 UTF-8 很容易乱码或报错
        text = f.read_text(encoding="utf-8")
        chunks = chunk_document(f.name, text)
        # 为什么用 `extend` 而不是 `append`：`chunks` 本身是一个列表，`append` 会把整个列表塞进去变成嵌套列表 `[[...]]`，`extend` 则是把元素逐个平铺追加进 `all_chunks`
        all_chunks.extend(chunks)
        print(f"{f.name}：原文 {len(text)} 字，切成 {len(chunks)} 块")

    # 列表推导式 `[c.text for c in all_chunks]`：从每个 Chunk 对象中提取出纯文本列表，一次性批量送给 `embed()` 算向量（比循环调多次更快）
    vectors = embed([c.text for c in all_chunks])
    store = JsonVectorStore(index_path)
    store.add(all_chunks, vectors, model=MODEL_NAME)
    store.save()
    print(f"入库完成：共 {len(all_chunks)} 块，向量 {store.dim} 维，存到 {index_path}")


# Python 模块入口守卫：
# 只有通过命令行直接运行本文件（`python -m ai_service.rag.build_index`）时，`__name__` 才等于 `"__main__"`；
# 如果是被别的模块 `import build_index` 导入复用 `build()` 函数，这里的 `build()` 不会自动执行
if __name__ == "__main__":
    build()