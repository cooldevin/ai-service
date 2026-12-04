from audioop import avg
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
print(scores[0],scores[-1])
scores.sort()
print(scores)
print("=============")
print(len(scores),max(scores),min(scores),sum(scores))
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
nums = [10,20,30,40,50]
print(nums[-1],nums[-2])
names = ["c","a","b"]
names.append("d")
print(names)

a = [1,2]
b = [3,4]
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
new_nums = [ n for n in nums if n % 2 == 0 ]
print(new_nums)
prices = [10, 25, 8, 40]
new_prices = [p*0.8 for p in prices]
print(new_prices)
names = ["张三", "李四", "王五"]