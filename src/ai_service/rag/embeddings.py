"""
文本向量化（Embedding）模块
【业务含义】：把一段中文文本（知识库切块或用户提问）转换成固定长度（512 维）的浮点数列表（向量），供后续计算语义相似度。
【技术含义】：封装 `sentence-transformers` 推理库与单例模型加载，对外只暴露简单的 `embed()` 和 `embed_one()` 函数。
"""

# `from __future__ import annotations` 必须写在文件最前面：
# 作用：推迟类型注解的求值时机（把类型注解当作字符串延迟解析），这样在 Python 3.9+ 里可以放心写 `list[str]`、`X | None` 等现代语法，且避免循环引用报错。
from __future__ import annotations

# 从第三方库 `sentence_transformers` 导入核心类 `SentenceTransformer`（专门用于加载和运行句向量模型）
from sentence_transformers import SentenceTransformer

# 模型在 Hugging Face Hub 上的仓库 ID（大写变量名按 PEP 8 规范表示“全局常量”，约定运行时不修改）
MODEL_NAME = "BAAI/bge-small-zh-v1.5"

# BGE 系列中文模型官方推荐的“查询指令前缀”：
# 为什么这么写：BGE 模型训练时采用了非对称检索设计，用户提问（短文本）加上这句前缀后，更容易匹配到长文档块的正文。
QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："

# 模块级私有全局变量（前缀 `_` 按 Python 约定表示“模块内部使用，外部不要直接访问”）。
# `SentenceTransformer | None = None` 是联合类型注解，表示“要么是模型对象，要么是空（None）”，初始未加载时为 None。
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    """
    模型只加载一次（懒加载单例模式 Lazy Singleton）：第一次调用时加载，之后复用同一个对象。

    【为什么这么写】：
    1. 加载 95MB 模型权重到内存大约需要 0.5~2 秒，如果每次调用 `embed()` 都重新加载，接口会极慢且爆内存；
    2. 不在模块 `import` 时直接加载，而是等到真正需要算向量时再加载，避免启动服务或跑无关单测时白白耗费内存。

    【如何默认加载本地模型文件（避免每次联网检查 Hugging Face 超时）】：
    当前直接传 `MODEL_NAME` 时，底层每次会尝试联网校验远端 commit hash（国内直连可能超时报 WinError 10060 再回退缓存）。
    若已把模型下载到项目根目录 `models/bge-small-zh-v1.5`，可通过以下两种方式改为纯本地加载：
    方式 1（推荐，优先读项目内 models 目录）：
        from pathlib import Path
        LOCAL_MODEL_DIR = Path(__file__).resolve().parents[3] / "models" / "bge-small-zh-v1.5"
        source = str(LOCAL_MODEL_DIR) if LOCAL_MODEL_DIR.exists() else MODEL_NAME
        _model = SentenceTransformer(source)
    方式 2（强制只读系统默认缓存 ~/.cache/huggingface，不改路径）：
        _model = SentenceTransformer(MODEL_NAME, local_files_only=True)
        # 或在命令行提前设置环境变量：$env:HF_HUB_OFFLINE = "1"
    """
    # `global _model`：告诉 Python 下面要修改的是模块顶层的 `_model` 变量；
    # 为什么必须写这句：在 Python 中，如果在函数内直接给变量赋值（`_model = ...`），Python 默认会把它当作“函数局部变量”，从而无法修改外层的全局单例。
    global _model
    # Python 中判断变量是否为 None，规范写法是用 `is None`（比较内存身份），而不是 `== None`
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed(texts: list[str], is_query: bool = False) -> list[list[float]]:
    """
    把一批文本变成向量，每条文本对应一个 512 维的 `list[float]`。

    【参数说明】：
    - `texts: list[str]`：待向量化的字符串列表（支持批量传入，批量推理比逐条循环快得多）
    - `is_query: bool = False`：是否为“用户提问”。默认 False（用于文档块入库），提问检索时传 True
    """
    # ⚠️ 注意：这里硬编码覆盖了传入的 `is_query` 参数（原教学代码保留未动），会导致文档入库时也加上查询前缀
    is_query = True
    normalize_embeddings = True
    # 获取全局唯一已加载的模型实例
    model = _get_model()
    # 三元表达式 `A if 条件 else B`（类似 Java 的 `条件 ? A : B`）：
    # 配合列表推导式 `[expr for t in texts]`，把每条文本按需拼上前缀并生成新的 `list[str]`（`list(texts)` 保证传给模型的是标准列表）
    inputs = [QUERY_INSTRUCTION + t for t in texts] if is_query else list(texts)
    # `model.encode(...)` 返回的是 NumPy 二维数组（`numpy.ndarray`），元素类型是 `numpy.float32`；
    # `normalize_embeddings=True` 表示做 L2 归一化（把向量长度缩放到 1），后续计算余弦相似度时可直接等价于点积，精度与效率更好
    vectors = model.encode(inputs, normalize_embeddings=True)
    # 为什么不能直接 `return vectors`：
    # NumPy 的 `float32` 不能直接被标准库 `json.dumps()` 序列化成 JSON（会报 TypeError），
    # 所以用嵌套列表推导式 + `map(float, v)` 把每行 NumPy 向量转成 Python 原生 `list[float]`
    return [list(map(float, v)) for v in vectors]


def embed_one(text: str, is_query: bool = False) -> list[float]:
    """
    便捷函数：把单条文本转成向量（内部复用批量接口 `embed`）。
    为什么这么写：把单条包装成 `[text]` 复用批量逻辑，取返回结果第 0 项 `[0]`，避免重复写一遍模型调用代码（DRY 原则）。
    """
    return embed([text], is_query=is_query)[0]

