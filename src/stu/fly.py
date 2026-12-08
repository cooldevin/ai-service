import math
import time
from asyncio import sleep
from statistics import mean, geometric_mean, harmonic_mean

name = "张三"
score = 82
total = 100
print(f"{name} 考了 {score} 分，得分率为：{score / total:.0%},及格：{score >= 60}")
print("======变量类型与f-string=======")
# 变量 city = &quot;上海&quot;、temp = 21.5，用 f-string 打印出：上海今天 21.5 度（temp 要原样显示 21.5）。
city = "上海"
temp = 21.5
print(f"{city}今天{temp}度")

# 变量 a = 7、b = 3，一行打印出：7 + 3 = 10，7 / 3 ≈ 2.33（除法结果保留 2 位小 数，提示：:.2f）。
a = 7
b = 3
print(f"7 + 3 = {a + b}, 7 / 3 ≈ {a / b:.2f}")

# 变量 items = 5、unit = 12.5，打印：共 5 件，总价 62.5 元（总价要在 f-string 里直接算出来）
items = 5
unit = 12.5
print(f"共{items}件，总价{items * unit:.2f}元")
print("=====字符串操作=====")
raw = "  apple,banana,orange,tomato "
parts = [p.strip() for p in raw.split(",")]
print(parts)
print("|".join(parts))
# s = "2026-12-03"，切出年、月、日，分别打印。
s = "2016-12-03"
for m in s.split("-"):
    print(m)
# words = ["java", "python", "rust"]，拼成一个字符串：java/python/rust。
words = ["java", "python", "rust"]
ws = [w.strip() for w in words]
print("/".join(ws))
# email = "  User@Example.COM "，处理成干净的小写邮箱：user@example.com
email = "  User@Example.COM "
email_trim_lower = email.strip().lower()
print(email_trim_lower)
print("======列表======")
scores = [65, 92, 78, 92, 55]
# 打印第一个和最后一个
print(scores[0], scores[-1])
scores.sort()
print(scores)
print("=============")
print(len(scores), max(scores), min(scores), sum(scores))
# 求平均数
# 算数平均
print(mean(scores))
# 集合平均
print(geometric_mean(scores))
# 调和平均
print(harmonic_mean(scores))
"""
为什么没把 mean 做成内置
‌均值有多种算法‌：statistics 模块里就分别有 mean()（算术平均）、geometric_mean()（几何平均）、harmonic_mean()（调和平均），放哪个进内置都不合适。
‌保持内置精简‌：Python 的内置函数是所有程序启动时都会加载的，把偏统计用途的函数塞进去会拖慢启动、占用命名空间，而标准库或第三方库按需导入更合理。
‌组合已经足够简单‌：平均值本质就是“总和 ÷ 个数”，用 sum() 和 len() 一行就能搞定，没必要再单独造一个方法。

常用的几种求平均写法
‌最直接（内置函数）‌：sum(numbers) / len(numbers)，简单、不用导库，适合小数据。
‌更语义化（标准库）‌：import statistics; statistics.mean(numbers)，代码更清晰，空列表会抛 StatisticsError，能帮你发现异常。
‌大数据（NumPy）‌：import numpy as np; np.mean(numbers)，处理大数组时性能明显更好。
"""
"""
nums = [10, 20, 30, 40, 50]，取出最后两个组成新列表打印。
给 names = ["c", "a", "b"] 排序后，再往末尾加一个 "d"，打印整个列表。
a = [1, 2]、b = [3, 4]，合并成 [1, 2, 3, 4] 打印（注意别写成 [[1,2],[3,4]]，想想 append 和 extend 的区别）。
"""
nums = [10, 20, 30, 40, 50]
print(nums[-2:])
names = ["c", "a", "b"]
names.sort()
names.append("d")
print(names)

a = [1, 2]
b = [3, 4]
a.extend(b)
print(a)

print("============以下为列表推导式=============")
words = ["java", "go", "python", "rust", "c"]
long_words = [w.upper() for w in words if len(w) >= 4]
print(long_words)

"""
nums = [1, 2, 3, 4, 5, 6]，用推导式取出所有偶数。
prices = [10, 25, 8, 40]，用推导式把每个价格打八折，生成新列表。
names = ["张三", "李四", "王五"]，用推导式生成 ["第1位：张三", "第2位：李四", "第3位：王五"]（提示：需要下标，用 enumerate，第 7 组细讲，先试着写，写不出查一下）
"""
nums = [1, 2, 3, 4, 5, 6]
new_nums = [n for n in nums if n % 2 == 0]
print(new_nums)
prices = [10, 25, 8, 40]
new_prices = [p * 0.8 for p in prices]
print(new_prices)
names = ["张三", "李四", "王五"]
indexes = enumerate(names)
index_t = [f"第{i + 1}位：{n} " for i, n in indexes]
print(index_t)

print("==========dict============")

user = {"name": "Devin", "city": "上海", "age": 28}
user.get("name")
print(user.get("name", "未知"))
print(user.get("email", "无"))
name = user["name"]
print(name)

"""
建一个 dict 存书：书名 "三体"、作者 "刘慈欣"、价格 59.0，然后打印作者。
counts = {"a": 3, "b": 1}，把 "a" 的值加 1，把 "c" 设为 5，打印整个 dict。
cfg = {"host": "localhost"}，安全取出 "port"，没有就用 8080，打印出来（不能报错）
"""
print("============dict进阶 set===========")

books = {"book_name": "三体", "author": "刘慈欣", "price": 59.0}
print(books["author"])
counts = {"a": 3, "b": 1}
counts["a"] = counts["a"] + 1
counts["c"] = 5
print(counts)

nums = [1, 22, 22, 33, 44, 33, 77, 22, 99]
print(len(set(nums)))
evens = [n for n in nums if n % 2 == 0]
print(evens)

cfg = {"host": "localhost"}
port = cfg.get("port", 8080)
print(port)

"""
16.emails = ["a@x.com", "b@x.com", "a@x.com"]，求不重复的邮箱个数。
17.用字典推导式把 {"a": 1, "b": 2, "c": 3} 变成值翻倍的新 dict。
数一下 "hello world" 里每个字母出现几次（空格也算），用 get 模式自己写
"""

emails = ["a@x.com", "b@x.com", "a@x.com"]
size = len(set(emails))
print(f"不重复邮箱个数:{size}")

hello_str = "hello world"
hello = [h for h in hello_str]
count_h = {}
for h in hello_str:
    count_h[h] = count_h.get(h, 0) + 1

ori = {"a": 1, "b": 2, "c": 3}
act = ({k: v * 2 for k, v in ori.items()})
print(act)
"""
🌟🌟🌟🌟🌟🌟🌟🌟🌟
核心逻辑‌：count_h.get(h, 0) 会取当前字符的计数，如果字符还没出现过，就返回默认值 0，然后加 1 写入字典。
"""
print(count_h)

print("===========循环===========")
"""
19.用 enumerate 打印 ["a", "b", "c"]，格式：0:a、1:b、2:c。
20.xs = [1, 2, 3]、ys = [10, 20, 30]，用 zip 打印每对的和：11、22、33。
21.用 range 和循环打印 1 到 5 的平方，每个一行。
"""

abc = ["a", "b", "c"]
abc_map = {}
for index, value in enumerate(abc):
    abc_map[index] = value
print(abc_map)

xs = [1, 2, 3]
ys = [10, 20, 30]

sum_xy = [x + y for x, y in zip(xs, ys)]
print(sum_xy)

for i in range(1, 6):
    print(i * i)

print("========函數===========")
"""
22.写函数 is_adult(age)，返回是否 >= 18，调用两次验证。
23.写函数 rect(w, h)，同时返回周长和面积，用两个变量接住打印。
24.写函数 join_names(names, sep=",")，把列表拼成字符串，默认用逗号，调用时试一次默认、一次传 sep="|"。
"""


def is_adult(age):
    return age >= 18


print(is_adult(20))
print(is_adult(16))


def rect(w, h):
    return 2 * (w + h), w * h


print(rect(2, 3))


def join_names(names, sep=","):
    return sep.join(names)


names = ["a", "b", "c"]
print(join_names(names))
print(join_names(names, "|"))

print("=====条件、真值==========")
print("有货" if "" else "缺货")

"""
25.写 sign(n)：正数返回 "正"，负数返回 "负"，0 返回 "零"（用 if/elif/else）。
26.用三元一行写：msg = ...，当 name = "" 时 msg 是 "匿名"，否则是 name 本身（提示：三元里条件直接写 name 就行，想想为什么）。
判断 x = None 时打印 "空"，x = [1] 时打印 "非空"，用一个 if 写完两个分支
"""


def sign(n: int):
    if n > 0:
        return "正"
    elif n < 0:
        return "负"
    else:
        return "零"


print(sign(18))
print(sign(-18))
print(sign(0))
name = "Max"
print(name if name else "匿名")


def verify_none(x):
    # if x is None or x == []:
    if not x:
        print("空")
    elif x:
        print("非空")


verify_none([1])

print("=========异常处理==========")


def parse_age(_age):
    try:
        age = int(_age)
    except ValueError:
        return -1
    if age < 0:
        raise ValueError("年龄不能为负")
    return age


print(parse_age(29))
print(parse_age("dasdas"))
# print(parse_age(-1))
"""
28.写 safe_div(a, b)：b 为 0 时返回 None，不许程序崩（想想抓 ZeroDivisionError 还是先 if 判断，两种都写一下，体会区别）。
29.写 get_first(items)：列表为空时 raise ValueError("列表为空")，否则返回第一个元素。
把第 1 题改成：除零时不是返回 None，而是 raise 一个带说明的 ValueError，调用处再 try 住打印说明
"""


def safe_div(a, b):
    try:
        c = a / b
    except ZeroDivisionError:
        return None
    return c


def safe_div2(a, b):
    if b == 0:
        raise ValueError("除数不能为0")
    return a / b


try:
    print(safe_div2(4, 0))
except ValueError as e:
    print(e)

"""
🌟🌟🌟🌟🌟🌟🌟🌟🌟
if not是 Python 中用来对条件取反的语句‌，当条件为假时执行代码块，常用于检查变量是否为空或假值。‌
"""


def get_first(items):
    if not items:
        raise ValueError("列表为空")
    return items[0]
    # else:
    #     return items[0]


# print(get_first(None))
print(get_first([1, 2, 3]))

print("==============类与 dataclass===========")


class User:
    def __init__(self, username, age):
        self.username = username
        self.age = age

    def intro(self):
        return f"{self.username},{self.age}岁"


u = User("Mike", 22)
print(u.intro())

from dataclasses import dataclass


@dataclass
class Book:
    title: str
    price: float


b = Book("西游记", 20.4)

print(b)
print(b == Book("西游记", 20.4))

"""
31.用普通 class 写一个 Dog：字段 name，方法 bark() 返回 "旺旺，我是{name}"，建一个对象调用。
32.用 dataclass 写 Point(x, y)，建两个点打印，验证自动 toString。
给第 2 题的 Point 加一个普通方法 dist() 返回到原点的距离（提示：dataclass 里也能写方法，和普通类一样）
"""


class Dog:
    def __init__(self, dog_name):
        self.dog_name = dog_name

    def bark(self):
        return f"旺旺，我是{self.dog_name}"


d = Dog("旺财")
print(d.bark())


@dataclass
class Point:
    x: float
    y: float

    def print_point(self):
        print(f"打印两个点，x = {self.x} y = {self.y}")

    def dist(self):
        return math.hypot(self.x, self.y)


p = Point(2, 3)
dis = p.dist()
print(dis)

print("======文件与JSON========")

from pathlib import Path
import json

# text = Path("a.txt").read_text(encoding="utf-8")
# Path("b.txt").write_text(text,encoding="utf-8")
cfg = {"host": "localhost", "port": 8080}
BASE_DIR = Path(__file__).resolve().parent
cfg_path = BASE_DIR / "cfg.json"

cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

print("写入到:", cfg_path)
back = json.loads(cfg_path.read_text(encoding="utf-8"))
print(back["port"])

"""34.把 ["苹果", "香蕉"] 存成 JSON 文件，再读回来打印第二个元素。
35.逐行读一个文本文件并打印每行行号+内容（提示：for i, line in enumerate(Path(...).read_text(encoding="utf-8").splitlines(), 1)，先照这个思路自己写）。
36.把 dict {"a": 1} 用 dumps 打印两次：一次默认、一次 ensure_ascii=False 且内容换成中文 {"名字": "张三"}，亲眼看差别。"""

food =  ["苹果", "香蕉"]
food_path = BASE_DIR / "food.json"
food_path.write_text(json.dumps(food,ensure_ascii=False,indent=2),encoding="utf-8")
food_json =   json.loads(food_path.read_text(encoding="utf-8"))
print(food_json)

for i, line in enumerate(food_path.read_text(encoding="utf-8").splitlines(), 1):
    print(f"行号：{i}")
    print(f"内容：{line}")

dict1 =  {"a": 1}
tmp_path = BASE_DIR / "tmp.json"
tmp_json1 = json.dumps(dict1,indent=2)
tmp_json4 = json.dumps(dict1,ensure_ascii=False,indent=2)
print(tmp_json1)
print(tmp_json4)

dict2 = {"名字":"张三"}
tmp_json2 = json.dumps(dict2,ensure_ascii=False,indent=2)
tmp_json3 = json.dumps(dict2,indent=2)
print(tmp_json2)
print(tmp_json3)

"""
🌟🌟🌟🌟🌟🌟🌟🌟🌟🌟
记死三点：① 读写文本永远带 encoding="utf-8"，不带在 Windows 上必乱码；② 存中文 json 永远带 ensure_ascii=False；③ 小文件用 read_text/write_text 一把梭，大文件才逐行读
"""

print("=====模块与导入========")



print("=====标准库========")


from collections import Counter,defaultdict

text = "the quick brown fox jumps over the lazy dog the dog"
print(Counter(text.split()).most_common(3))
num_count = [1,1,22,22,33,33,33]

print(Counter(num_count).most_common(1))

value_c = [("a", 1), ("b", 2), ("a", 3)]

groups = defaultdict(list)

for k,v in value_c:
    groups[k].append(v)

print(dict(groups))

# scores = [("张三", 85), ("李四", 92), ("王五", 78)]，用 sorted 按分数从高到低排，打印结果

scores = [("张三", 85), ("李四", 92), ("王五", 78)]
result = sorted(scores, key=lambda x: x[1], reverse=True)
"""
key=lambda x: x[1] 指定按元组的第 2 个元素（分数）排序。
reverse=True 表示降序（从高到低）。
sorted() 会返回新列表，不会修改原来的 scores
"""
print(result)

print("==========================")
"""
43.写协程 say(word, delay)：等 delay 秒后打印 word；用 gather 同时跑 say("你好", 1) 和 say("世界", 2)，看打印顺序和总耗时。
44.把第 1 题改成串行 await 两个，比较总耗时差多少。
故意把 await asyncio.sleep(1) 的 await 去掉，运行看它报什么警告——认识“协程没 await 不执行”这个最常见的坑的脸
"""

import asyncio

async def say(word,delay):
    await asyncio.sleep(delay)
    print(word)


async def run_concurrent():
    start= time.perf_counter()
    await asyncio.gather(
        say("你好", 1),
        say("世界", 2),
    )
    print(f"并发总耗时：{time.perf_counter() - start:.2f} 秒")


async def run_serial():
    start = time.perf_counter()
    await say("你好",1)
    await say("世界",2)
    print(f"串行总耗时：{time.perf_counter() - start:.2f} 秒")

async def say_without_await(word, delay):
    asyncio.sleep(delay)
    print(word)

"""
public Map<String, Integer> countLongWords(List<String> lines) {
    Map<String, Integer> counts = new HashMap<>();
    for (String line : lines) {
        for (String w : line.trim().split("\\s+")) {
            String word = w.toLowerCase();
            if (word.length() >= 4) {
                counts.put(word, counts.getOrDefault(word, 0) + 1);
            }
        }
    }
    return counts;
}
"""
lines = ["Java is great", "Python is great too", "Java and Python"]
def count_long_words(lines):
    counts = {}
    for word in lines:
        ws = str(word).split(" ")
        Counter(ws).most_common()
        for w in ws:
            if len(w)>=4:
                counts[w] = counts.get(w,0)+1
    return counts

cn = count_long_words(lines)
print(cn)
# 参数：list
# 定义一个map
# 循环list 分割list中的字符串 转为小写 当字符串长度大于4时  map的key = 当前字符串  value = 出现的次数
# 返回map

async def run_missing_await():
    start = time.perf_counter()
    await say_without_await("你好", 1)
    print(f"漏写 await 总耗时：{time.perf_counter() - start:.4f} 秒")

if __name__ == "__main__":
    print("=== 43. 并发 gather ===")
    asyncio.run(run_concurrent())

    print("\n=== 44. 串行 await ===")
    asyncio.run(run_serial())

    print("\n=== 漏写 await 警告演示 ===")
    asyncio.run(run_missing_await())
