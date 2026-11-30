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
LLM_API_KEY：已填DeepSeek key,只在本地.env,不进仓库
仓库只保留 【.env.example】 真实【.env】不能提交
