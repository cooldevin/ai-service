# ai-service

基于 FastAPI 的最小 HTTP 服务示例，提供 `/health` 健康检查和 `/hello` 问候接口。

## 项目生成
```bash
    生成骨架：uv init ai-service
    安装依赖：uv add fastapi uvicorn pydantic pytest httpx
```

## 启动服务

```bash
uv run uvicorn ai_service.main:app --reload
```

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
LLM_API_KEY：现在是空占位，调大模型时再填
仓库只保留 【.env.example】 真实【.env】不能提交
```
## 运行测试

```bash
uv run pytest
```

## 测试效果
### 异步测试效果
    async-sleep 5并发 2.0秒
    async-blocked 5并发 10.0秒 (async里写time.sleep会堵死事件循环)
    sync-sleep 5并发 2.0秒 占五个线程
### env测试效果：uv run pytest
LOG_LEVEL：默认INFO ,改 【.env】 即可
LLM_API_KEY：现在是空占位，调大模型时再填
仓库只保留 【.env.example】 真实【.env】不能提交
