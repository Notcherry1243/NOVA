# NOVA Backend

Local-first FastAPI backend for Project NOVA. It connects to a local Ollama server,
stores conversations in SQLite, and exposes a small JSON/SSE API.

## Requirements

- Windows 11
- Python 3.11 or newer
- Ollama installed and running locally

## Windows 11 setup

Open PowerShell in the project root and run:

```powershell
cd .\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks the activation script, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Start Ollama separately, then pull the configured model:

```powershell
ollama pull qwen3.5:4b
```

Start NOVA:

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is
available at `http://127.0.0.1:8000/docs`.

## Configuration

Copy `.env.example` to `.env`. The backend reads:

- `OLLAMA_BASE_URL` — Ollama base URL; default `http://127.0.0.1:11434`
- `OLLAMA_MODEL` — model name; default `qwen3.5:4b`
- `OLLAMA_TIMEOUT_SECONDS` — Ollama request timeout; default `120`
- `DATABASE_PATH` — SQLite file path; default `backend/nova.db`
- `MAX_MESSAGE_LENGTH` — maximum message characters; default `50000`
- `MAX_REQUEST_BYTES` — maximum request body bytes; default `1048576`

## API contract

### `GET /api/health`

Returns backend status and Ollama/model availability.

```json
{
  "status": "ok",
  "backend": "ok",
  "ollama": {
    "running": true,
    "model": "qwen3.5:4b",
    "model_available": true,
    "message": "Model 'qwen3.5:4b' is available"
  }
}
```

`status` is `"degraded"` when Ollama is unavailable or the selected model is missing.
The endpoint still returns HTTP 200 so clients can inspect status.

### `GET /api/models`

Returns installed Ollama models:

```json
{
  "models": [
    {
      "name": "qwen3.5:4b",
      "size": 123456789,
      "modified_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

HTTP 503 with `{"detail":"Ollama is unavailable"}` is returned if Ollama cannot
be reached or its response is invalid.

### `POST /api/chat`

Request:

```json
{
  "conversation_id": null,
  "message": "Hello",
  "stream": true
}
```

- `conversation_id` is optional. When omitted or `null`, a new conversation is created.
- `message` is required and may contain at most 50,000 characters.
- `stream` is optional and defaults to `true`.

When `stream` is `false`, the response is JSON:

```json
{
  "conversation_id": "uuid",
  "response": "Hello from NOVA"
}
```

When `stream` is `true`, the response uses `Content-Type: text/event-stream`.
Each event is separated by a blank line:

```text
event: delta
data: {"content":"Hello"}

event: delta
data: {"content":" from NOVA"}

event: done
data: {"conversation_id":"uuid","response":"Hello from NOVA"}
```

If Ollama fails during streaming, the backend sends:

```text
event: error
data: {"detail":"Ollama is unavailable"}
```

The stream then closes. A user message is stored before the Ollama request. An
assistant message is stored only after a successful complete response.

### `GET /api/conversations`

Returns conversation summaries, newest updates first:

```json
{
  "conversations": [
    {
      "conversation_id": "uuid",
      "title": "Hello",
      "created_at": "2026-01-01 00:00:00",
      "updated_at": "2026-01-01 00:00:00"
    }
  ]
}
```

### `GET /api/conversations/{conversation_id}`

Returns the complete conversation:

```json
{
  "conversation_id": "uuid",
  "title": "Hello",
  "created_at": "2026-01-01 00:00:00",
  "updated_at": "2026-01-01 00:00:00",
  "messages": [
    {
      "role": "user",
      "content": "Hello",
      "created_at": "2026-01-01 00:00:00"
    }
  ]
}
```

HTTP 404 with `{"detail":"Conversation not found"}` is returned for unknown IDs.

## Error responses

- `422` — invalid request JSON or validation failure
- `413` — request body exceeds `MAX_REQUEST_BYTES`
- `404` — unknown conversation
- `503` — Ollama unavailable
- `500` — generic internal server error; internal tracebacks are never returned

No shell execution or arbitrary computer control endpoints are implemented.
