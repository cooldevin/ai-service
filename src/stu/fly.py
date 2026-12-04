name = "张三"
score = 82
total = 100
print(f"{name} 考了 {score} 分，得分率为：{score / total:.0%},及格：{score >= 60}")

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
