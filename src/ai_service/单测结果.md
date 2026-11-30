## 验证接口

```bash
# 1. 健康检查
curl http://127.0.0.1:8000/health

# 2. 调用 /hello 接口
curl -X POST http://127.0.0.1:8000/hello \
  -H "Content-Type: application/json" \
  -d '{"name": "world"}'
  
# 3.通过user_id查询用户信息
curl http://127.0.0.1:8000/users/1
# 4.查询用户分页信息
curl "http://127.0.0.1:8000/users/pageList?page=1&size=10"

#4.新增用户
#正常情况下：
  curl -X POST http://127.0.0.1:8000/create \
  -H "Content-Type: application/json" \
  -d '{"name":"Carol","age":28,"email":"carol@example.com","role":"user","address":{"city":"杭州","street":"西湖区文一西路"}}'
#异常情况下：
  curl -X POST http://127.0.0.1:8000/create \
  -H "Content-Type: application/json" \
  -d '{"name":"C","age":-1,"email":"carol@example.com","role":"user","address":{"city":"杭州","street":"西湖区文一西路"}}'
  
# 5. 对话接口（第 2 周 Day 1）
curl -X POST http://127.0.0.1:8000/chat \
-H "Content-Type: application/json" \
-d '{"message": "用一句话介绍 FastAPI"}'
# 返回 reply + model + input_tokens + output_tokens + duration_ms
# 默认 temperature=0.7，message 限 1-4000 字
# 每次真实调用日志里有一行：llm_call model=... input_tokens=... output_tokens=... duration_ms=... cost=...

# 6. 流式对话（第 2 周 Day 2）
curl -N -X POST http://127.0.0.1:8000/chat/stream \
-H "Content-Type: application/json" \
-d '{"message": "用三句话介绍 FastAPI"}'
# 返回 SSE，一行行 data: {"content": "..."}，最后 data: [DONE]；curl 要加 -N 才立刻看到每一段

# 7. 结构化抽取（第 2 周 Day 3）
curl -X POST http://127.0.0.1:8000/extract \
-H "Content-Type: application/json" \
-d '{"text": "张三，28岁，Java后端，10年经验，想转AI方向"}'
# 返回固定 5 字段 {"name", "age", "role", "years_experience", "target_direction"}；缺失填 null，不编数字；解析失败返回 502

# 8. 工具调用对话（第 2 周 Day 4）
curl -X POST http://127.0.0.1:8000/chat/tools \
-H "Content-Type: application/json" \
-d '{"message": "北京今天天气怎么样？顺便算一下 128*46 等于多少？"}'
# 返回 reply + used_tools；一次问答里 get_weather 和 calculate 两个工具都应被调到

## 大模型调用实测
# 温度实验（同一问题"给一个 Java 后端转 AI 方向的学习建议"，每档跑 1 次）：
# temperature=0：___（是否每次几乎一样）
# temperature=0.7：___
# temperature=1.2：___（是否每次说法都不同）
# 流式：首字延迟约 ___ 秒，总时长约 ___ 秒；/chat 总耗时约 ___ 毫秒。结论：流式省首字时间，不省总时间。
```
```bash
env测试：uv run pytest
LOG_LEVEL：默认INFO ,改 【.env】 即可
LLM_API_KEY：已填DeepSeek key,只在本地.env,不进仓库
仓库只保留 【.env.example】 真实【.env】不能提交
```
```bash
/extract 测试结果
uv run uvicorn ai_service.main:app --reload

http://127.0.0.1:8000/extract
  输入:
  {"text": "张三，28岁，Java后端，10年经验，想转AI方向"}
  输出：
  {
    "name": "李四",
    "age": null,
    "role": "前端工程师",
    "years_experience": 5,
    "target_direction": "全栈"
  }
  输入：{"text": "李四是一名5年经验的前端工程师，目标是全栈"}
  输出：{
  "name": "李四",
  "age": null,
  "role": "前端工程师",
  "years_experience": 5,
  "target_direction": "全栈"
  }
  输入：{"text": "王五，35岁，做了8年测试，想转AI测试"}
  输出： {
        "name": "王五",
        "age": 35,
        "role": "测试",
        "years_experience": 8,
        "target_direction": "AI测试"
  }
  输入：{"text": "赵六，Java开发，没写几年经验，想学大模型"}
  输出： {
    "name": "赵六",
    "age": null,
    "role": "Java开发",
    "years_experience": null,
    "target_direction": "大模型"
  }
输入：{"text": "陈七，40岁，架构师，15年经验，目标是AI架构师"}
输出： {
      "name": "陈七",
      "age": 40,
      "role": "架构师",
      "years_experience": 15,
      "target_direction": "AI架构师"
  }

http://127.0.0.1:8000/chat/tools
  输入：{"message": "上海今天天气怎么样？"}
  输出：{
        "reply": "上海今天天气情况如下：\n\n- **天气**：烟霾（Smoky haze）\n- **气温**：16°C（体感 14°C）\n- **风速**：9 km/h\n\n天气有烟霾，气温偏凉，体感比实际温度略低。出门建议戴口罩，比实际温度多穿一点。",
        "used_tools": [
        {
        "tool": "get_weather",
        "args": {
        "city": "上海"}}]}
  输入：{"message": "128*46 等于多少？"}
  输出： {
    "reply": "128 × 46 = **5888**",
    "used_tools": [
    {
    "tool": "calculate",
    "args": {
    "expression": "128*46"}}]}

    uv run pytest -v 全绿
```