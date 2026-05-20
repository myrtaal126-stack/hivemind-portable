# HiveMind Portable

HiveMind Portable is a first-version portable HiveMind AI console built with Python, FastAPI, SQLite, and DeepSeek through the OpenAI-compatible SDK.

The project is designed so future builds can be packaged with PyInstaller and run from an external drive. All runtime data is kept inside the project under `portable/`.

## Features

- FastAPI backend with a simple built-in HTML console
- DeepSeek API via OpenAI SDK compatibility
- No hardcoded API keys
- Settings loaded from `portable/config/settings.json`
- SQLite storage for chat history, task records, and memory
- Initial hive architecture:
  - `QueenAgent`
  - `Router`
  - `Guard`
  - `MemoryStore`
  - `WorkerBase`
  - `ChatWorker`
  - `TaskWorker`

## Project Layout

```text
hivemind-portable/
  app/
    agents/
    core/
    storage/
    workers/
    main.py
  portable/
    config/
    data/
    logs/
    memory/
    workspace/
  requirements.txt
  start-dev.bat
  start-dev.sh
```

## Run On Windows

Install Python 3.11 or newer first.

```bat
start-dev.bat
```

Then open:

```text
http://127.0.0.1:8000
```

## Run On macOS/Linux

Install Python 3.11 or newer first.

```bash
chmod +x start-dev.sh
./start-dev.sh
```

Then open:

```text
http://127.0.0.1:8000
```

## Configure DeepSeek

Open the web console and enter your DeepSeek API key, or create this file manually:

```json
{
  "deepseek_api_key": "your-api-key",
  "deepseek_model": "deepseek-chat"
}
```

Save it as:

```text
portable/config/settings.json
```

Do not commit real API keys.

## API Endpoints

- `GET /` - HTML console
- `POST /api/settings` - save settings
- `POST /api/chat` - chat with the hive
- `POST /api/hive/task` - ask the Queen to plan and route a task
- `GET /api/tasks` - list task records
- `GET /api/memory` - list memory records

## Future PyInstaller Packaging

This code avoids relying on user-home data paths. Runtime files live under `portable/`, which makes it suitable for a future executable layout such as:

```text
HiveMind.exe
portable/
```

A later packaging command can use PyInstaller with `app.main:app` served by an embedded launcher or a small executable entrypoint.
