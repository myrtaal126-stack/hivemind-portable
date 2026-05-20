import logging
from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.agents.guard import Guard
from app.agents.queen import QueenAgent
from app.agents.router import Router
from app.core.deepseek import DeepSeekClient, MissingAPIKeyError
from app.core.logging import configure_logging
from app.core.paths import ensure_portable_dirs
from app.core.settings import AppSettings, SettingsStore
from app.storage.memory_store import MemoryStore
from app.workers.chat_worker import ChatWorker
from app.workers.task_worker import TaskWorker


configure_logging()
ensure_portable_dirs()

logger = logging.getLogger(__name__)
app = FastAPI(title="HiveMind Portable", version="0.1.0")
settings_store = SettingsStore()
memory_store = MemoryStore()
guard = Guard()


class SettingsRequest(BaseModel):
    deepseek_api_key: str = Field(default="", min_length=0)
    deepseek_model: str = Field(default="deepseek-chat", min_length=1)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class TaskRequest(BaseModel):
    task: str = Field(min_length=1)


def build_hive() -> tuple[QueenAgent, Router]:
    settings = settings_store.load()
    deepseek = DeepSeekClient(settings)
    queen = QueenAgent(deepseek)
    router = Router(ChatWorker(deepseek), TaskWorker(deepseek))
    return queen, router


def missing_key_response() -> dict[str, Any]:
    return {
        "ok": False,
        "needs_settings": True,
        "message": "DeepSeek API Key is not configured. Please save it in the settings panel first.",
    }


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    settings = settings_store.load()
    status = "configured" if settings.has_api_key else "missing"
    html = INDEX_HTML.replace("__SETTINGS_STATUS__", status).replace("__MODEL__", settings.deepseek_model)
    return HTMLResponse(html)


@app.post("/api/settings")
async def save_settings(request: SettingsRequest) -> dict[str, Any]:
    saved = settings_store.save(
        AppSettings(
            deepseek_api_key=request.deepseek_api_key,
            deepseek_model=request.deepseek_model,
        )
    )
    logger.info("Settings updated. model=%s key_configured=%s", saved.deepseek_model, saved.has_api_key)
    return {
        "ok": True,
        "has_api_key": saved.has_api_key,
        "deepseek_model": saved.deepseek_model,
    }


@app.post("/api/chat")
async def chat(request: ChatRequest) -> dict[str, Any]:
    allowed, reason = guard.check(request.message)
    if not allowed:
        return {"ok": False, "message": reason}

    queen, router = build_hive()
    worker = router.select("chat", request.message)

    try:
        memory_store.add_chat("user", request.message)
        result = await worker.run(request.message)
        memory_store.add_chat("assistant", result)
        memory_store.add_memory("chat", result, worker.name)
        return {"ok": True, "worker": worker.name, "message": result}
    except MissingAPIKeyError:
        return missing_key_response()
    except Exception as exc:
        logger.exception("Chat failed")
        return {"ok": False, "message": f"Chat failed: {exc}"}


@app.post("/api/hive/task")
async def hive_task(request: TaskRequest) -> dict[str, Any]:
    allowed, reason = guard.check(request.task)
    if not allowed:
        memory_store.add_task("Blocked task", request.task, "", "Guard", "blocked", reason)
        return {"ok": False, "message": reason}

    queen, router = build_hive()
    worker = router.select("task", request.task)

    try:
        plan = await queen.plan(request.task)
        result = await worker.run(request.task, plan)
        task_id = memory_store.add_task(
            title=request.task[:80],
            input_text=request.task,
            plan=plan,
            worker=worker.name,
            status="completed",
            result=result,
        )
        memory_store.add_memory("task", f"Plan:\n{plan}\n\nResult:\n{result}", worker.name)
        return {
            "ok": True,
            "task_id": task_id,
            "worker": worker.name,
            "plan": plan,
            "result": result,
        }
    except MissingAPIKeyError:
        return missing_key_response()
    except Exception as exc:
        logger.exception("Hive task failed")
        task_id = memory_store.add_task(
            title=request.task[:80],
            input_text=request.task,
            plan="",
            worker=worker.name,
            status="failed",
            result=str(exc),
        )
        return {"ok": False, "task_id": task_id, "message": f"Hive task failed: {exc}"}


@app.get("/api/tasks")
async def list_tasks() -> dict[str, Any]:
    return {"ok": True, "tasks": memory_store.list_tasks()}


@app.get("/api/memory")
async def list_memory() -> dict[str, Any]:
    return {
        "ok": True,
        "memory": memory_store.list_memories(),
        "chats": memory_store.list_chats(),
    }


INDEX_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>HiveMind Portable</title>
  <style>
    :root {
      color-scheme: light;
      --ink: #17202a;
      --muted: #5d6978;
      --line: #d9e1ea;
      --panel: #ffffff;
      --page: #eef4f8;
      --accent: #0f7c80;
      --accent-2: #b5462f;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      color: var(--ink);
      background: var(--page);
    }
    header {
      padding: 22px clamp(18px, 4vw, 42px);
      background: #12333d;
      color: white;
      border-bottom: 4px solid #d89c37;
    }
    h1 {
      margin: 0;
      font-size: 28px;
      letter-spacing: 0;
    }
    header p {
      margin: 8px 0 0;
      color: #d8e8ee;
    }
    main {
      width: min(1120px, calc(100% - 28px));
      margin: 22px auto;
      display: grid;
      grid-template-columns: 360px 1fr;
      gap: 18px;
    }
    section {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }
    h2 {
      margin: 0 0 12px;
      font-size: 18px;
    }
    label {
      display: block;
      margin: 12px 0 6px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }
    input, textarea, select {
      width: 100%;
      border: 1px solid #b9c7d4;
      border-radius: 6px;
      padding: 10px;
      font: inherit;
      background: white;
      color: var(--ink);
    }
    textarea {
      min-height: 130px;
      resize: vertical;
    }
    button {
      border: 0;
      border-radius: 6px;
      padding: 10px 14px;
      margin-top: 12px;
      background: var(--accent);
      color: white;
      font-weight: 700;
      cursor: pointer;
    }
    button.secondary {
      background: var(--accent-2);
    }
    .status {
      padding: 10px;
      border-radius: 6px;
      background: #fff8e4;
      border: 1px solid #dfbf69;
      color: #604a12;
      font-size: 14px;
    }
    .output {
      min-height: 280px;
      white-space: pre-wrap;
      background: #f8fbfd;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      overflow-wrap: anywhere;
    }
    .row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }
    .row button {
      flex: 1 1 150px;
    }
    @media (max-width: 860px) {
      main { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <h1>HiveMind Portable</h1>
    <p>QueenAgent, Router, Guard, MemoryStore, ChatWorker, and TaskWorker are online.</p>
  </header>
  <main>
    <section>
      <h2>Settings</h2>
      <div class="status" id="settingsStatus">DeepSeek API key: __SETTINGS_STATUS__ | Model: __MODEL__</div>
      <label for="apiKey">DeepSeek API Key</label>
      <input id="apiKey" type="password" autocomplete="off" placeholder="sk-...">
      <label for="model">Model</label>
      <input id="model" value="__MODEL__">
      <button onclick="saveSettings()">Save Settings</button>

      <h2 style="margin-top:22px;">Memory</h2>
      <div class="row">
        <button onclick="loadTasks()">Tasks</button>
        <button onclick="loadMemory()">Memory</button>
      </div>
    </section>
    <section>
      <h2>Hive Console</h2>
      <label for="mode">Mode</label>
      <select id="mode">
        <option value="chat">ChatWorker</option>
        <option value="task">QueenAgent + TaskWorker</option>
      </select>
      <label for="prompt">Prompt</label>
      <textarea id="prompt" placeholder="Talk to the hive..."></textarea>
      <div class="row">
        <button onclick="sendPrompt()">Send</button>
        <button class="secondary" onclick="clearOutput()">Clear Output</button>
      </div>
      <label>Output</label>
      <div class="output" id="output">Ready.</div>
    </section>
  </main>
  <script>
    const output = document.getElementById("output");

    function show(value) {
      output.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
    }

    function clearOutput() {
      output.textContent = "Ready.";
    }

    async function saveSettings() {
      const response = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          deepseek_api_key: document.getElementById("apiKey").value,
          deepseek_model: document.getElementById("model").value || "deepseek-chat"
        })
      });
      const data = await response.json();
      document.getElementById("settingsStatus").textContent =
        `DeepSeek API key: ${data.has_api_key ? "configured" : "missing"} | Model: ${data.deepseek_model}`;
      show(data);
    }

    async function sendPrompt() {
      const mode = document.getElementById("mode").value;
      const text = document.getElementById("prompt").value.trim();
      if (!text) {
        show("Please enter a prompt.");
        return;
      }
      const endpoint = mode === "task" ? "/api/hive/task" : "/api/chat";
      const body = mode === "task" ? { task: text } : { message: text };
      show("Working...");
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      show(await response.json());
    }

    async function loadTasks() {
      const response = await fetch("/api/tasks");
      show(await response.json());
    }

    async function loadMemory() {
      const response = await fetch("/api/memory");
      show(await response.json());
    }
  </script>
</body>
</html>
"""
