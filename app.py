from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from agents import AgentWorkflow
from database import init_db, save_run, list_runs, get_stats


app = FastAPI(title="AI Agent Workflow Project", version="1.0.0")
workflow = AgentWorkflow()


class RunRequest(BaseModel):
    task: str
    business_context: str = ""


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
      <head>
        <title>AI Agent Workflow Project</title>
        <style>
          body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; line-height: 1.6; }
          textarea { width: 100%; padding: 10px; margin: 8px 0; }
          button { padding: 10px 18px; cursor: pointer; }
          pre { background: #f5f5f5; padding: 16px; white-space: pre-wrap; }
        </style>
      </head>
      <body>
        <h1>AI Agent Workflow Project</h1>
        <p>可直接运行的多 Agent 业务自动化演示系统。</p>

        <h3>输入任务</h3>
        <textarea id="task" rows="3">帮我为一个AI客服产品生成一份面向电商商家的推广文案</textarea>

        <h3>业务背景</h3>
        <textarea id="context" rows="4">目标客户是中小型电商商家，痛点是客服响应慢、夜间无人值守、人工成本高。</textarea>

        <button onclick="runAgent()">运行 Agent 工作流</button>

        <p>
          <a href="/logs">查看运行日志</a> |
          <a href="/stats">查看统计数据</a> |
          <a href="/docs">查看 API 文档</a>
        </p>

        <pre id="result">等待运行...</pre>

        <script>
          async function runAgent() {
            document.getElementById("result").innerText = "Agent 正在运行...";
            const res = await fetch("/run", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                task: document.getElementById("task").value,
                business_context: document.getElementById("context").value
              })
            });
            const data = await res.json();
            document.getElementById("result").innerText = JSON.stringify(data, null, 2);
          }
        </script>
      </body>
    </html>
    """


@app.post("/run")
def run_agent(req: RunRequest):
    result = workflow.run(req.task, req.business_context)
    save_run(req.task, req.business_context, result, result["tokens_estimated"])
    return result


@app.get("/logs")
def logs(limit: int = 20):
    return list_runs(limit=limit)


@app.get("/stats")
def stats():
    return get_stats()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
