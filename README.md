# AI Agent Workflow Project

一个可以直接运行的多 Agent 业务自动化示例项目，适合用于展示“Agent/AI 驱动构建成果”。

## 功能

- FastAPI 后端接口
- 多 Agent 工作流：任务理解、知识检索、内容生成、结果评估
- SQLite 运行日志
- Token 用量估算
- 内置 Demo 模式：没有 OpenAI Key 也能运行
- 支持接入 OpenAI API

## 快速开始

```bash
cd ai_agent_workflow_project
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

打开：

```text
http://127.0.0.1:8000
```

测试接口：

```bash
curl -X POST http://127.0.0.1:8000/run \
  -H "Content-Type: application/json" \
  -d '{"task":"帮我为一个AI客服产品生成一份面向电商商家的推广文案","business_context":"目标客户是中小型电商商家，痛点是客服响应慢、夜间无人值守、人工成本高。"}'
```

查看日志：

```text
http://127.0.0.1:8000/logs
```

查看统计：

```text
http://127.0.0.1:8000/stats
```

## 接入真实 OpenAI API

编辑 `.env`：

```env
OPENAI_API_KEY=你的key
MODEL_NAME=gpt-4o-mini
DEMO_MODE=false
```

然后重新运行：

```bash
python app.py
```
