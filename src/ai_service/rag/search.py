"""
RAG 命令行检索验证脚本（Search）
【业务含义】：输入一个自然语言问题 -> 用同一套 Embedding 模型把问题转成向量 -> 从本地 JSON 向量库找出最相似的 Top-K 文档块并打印出来。
【运行方式】：`uv run python -m ai_service.rag.search "你的问题"`
"""

from __future__ import annotations

# 标准库 `sys`：提供访问命令行参数列表 `sys.argv` 等系统级能力
import sys

from .embeddings import embed_one
from .store import JsonVectorStore


def search(query: str, top_k: int = 3) -> None:
    """加载本地向量库，对 `query` 做向量检索并打印前 `top_k` 条命中结果。"""
    store = JsonVectorStore.load()
    # 提问检索时必须传 `is_query=True`，按 BGE 规范拼接查询指令前缀，提高匹配准确度
    qv = embed_one(query, is_query=True)
    # f-string 格式化字符串：直接在 `{}` 中嵌入变量或表达式，比 `%s` 和 `.format()` 更直观高效
    print(f"库：{store.model}，{len(store.chunks)} 块，{store.dim} 维")
    # `enumerate(..., start=1)`：在遍历列表的同时自动生成从 1 开始的序号 `i`，省去手动写 `i = 1; i += 1`
    for i, c in enumerate(store.search(qv, top_k=top_k), start=1):
        # `{c.score:.3f}` 表示保留 3 位小数；`c.heading or '（无标题）'` 利用 `or` 短路求值提供空字符串兜底文案
        print(f"\n[{i}] 分数 {c.score:.3f}｜标题：{c.heading or '（无标题）'}")
        # `c.text[:120]` 只截取前 120 个字符做预览，`.replace("\n", " ")` 把换行符压成空格避免控制台刷屏
        print(c.text[:120].replace("\n", " "))


if __name__ == "__main__":
    # `sys.argv` 第 0 项是脚本路径本身，从第 1 项开始才是用户传入的参数；长度小于 2 说明没传问题参数
    if len(sys.argv) < 2:
        raise SystemExit('用法：uv run python -m ai_service.rag.search "你的问题"')
    # `" ".join(sys.argv[1:])`：即使用户提问没加双引号而被终端按空格拆成多个词，也重新用空格拼回完整句子
    search(" ".join(sys.argv[1:]))