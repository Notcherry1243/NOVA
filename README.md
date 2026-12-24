# NOVA
# NOVA — Local AI Desktop Agent

**A local-first AI assistant that can chat, observe the desktop, and propose computer actions for human approval.**

NOVA is a Windows desktop-agent project built with Python, FastAPI, HTML, CSS, JavaScript, and Ollama. The goal is to turn a local language model into an assistant that can understand what is on the screen and interact with applications under the user's control.

NOVA is designed to run locally without requiring a paid AI API subscription.

## Project status

| Feature | Status |
| --- | --- |
| Local AI chat and streaming | Implemented |
| Conversation history with SQLite | Implemented |
| Responsive web interface | Implemented |
| Ollama model discovery | Implemented |
| Desktop screenshot capture | Implemented |
| Vision-based action proposals | Implemented |
| Mouse movement and clicks | Implemented |
| Manual approval and one-time tokens | Implemented |
| Emergency stop and proposal expiry | Implemented |
| Screen-change validation | Implemented; usability issue under investigation |
| Keyboard control | Planned |
| Multi-step visual agent | Planned |

## How NOVA works

NOVA has three main components:

- **Frontend:** A browser-based interface for chat, settings, screenshots, proposals, and approvals.
- **Backend:** A FastAPI server that manages conversations, screenshots, model requests, proposals, and desktop actions.
- **Local AI:** Ollama runs the language and vision models on the user's computer.

### Mouse proposal lifecycle

1. The user describes a desired action.
2. The backend captures a desktop screenshot using MSS.
3. The screenshot is resized, encoded, and sent to the vision model.
4. The model returns proposed coordinates and a reason.
5. The backend stores the proposal and the frontend displays it.
6. The user approves or rejects the proposal.
7. The backend validates the proposal, including its expiry and screen-change checks.
8. An approved action can be executed using PyAutoGUI.

The AI does not receive unrestricted permission to click the desktop. Actions require explicit approval.

## Technology stack

| Component | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Local inference | Ollama |
| Screenshot capture | MSS |
| Mouse control | PyAutoGUI |
| Database | SQLite |
| HTTP requests | HTTPX |
| Operating system | Windows 11 |

## Project structure

```text
NOVA/
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── ollama_client.py
│   │   ├── routes/
│   │   │   ├── control.py
│   │   │   └── screen.py
│   │   ├── schemas/
│   │   │   └── control.py
│   │   └── services/
│   │       └── control.py
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── app.js
│   ├── config.js
│   └── styles.css
└── README.md
```

This is a simplified map of the main components, not an exhaustive file listing.

## Local models

Current model configuration:

- Chat: `qwen2.5-coder:3b`
- Vision: `qwen2.5vl:3b`

Other installed models include `qwen3.5:4b` and `qwen3-vl:4b`.

The vision model is separate from the chat model so each can be configured independently.

## Local services

| Service | Address |
| --- | --- |
| Frontend | http://127.0.0.1:5500 |
| Backend | http://127.0.0.1:8000 |
| Ollama | http://127.0.0.1:11434 |
| API documentation | http://127.0.0.1:8000/docs |

## Configuration

The backend reads optional settings from `backend/.env`. Use `backend/.env.example` as a template.

```env
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5-coder:3b
VISION_MODEL=qwen2.5vl:3b
OLLAMA_TIMEOUT_SECONDS=120
VISION_TIMEOUT_SECONDS=300
SCREEN_MAX_DIMENSION=1600
SCREEN_MAX_BYTES=10000000
CONTROL_PROPOSAL_TTL_SECONDS=60
CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

Environment variables already set in the process take precedence over values in the `.env` file.

## Safety controls

- Explicit approval before mouse actions.
- One-time approval tokens.
- Exact-action matching.
- Proposal expiration.
- Screen-change validation.
- Permanent rejection of invalidated proposals.
- Emergency-stop latch and explicit reset.

Keep these protections enabled while developing and testing NOVA.

## Known issues

### Screen-change validation during approval

When the user attempts to approve a proposal, NOVA may display:

```text
Screen changed; create a new screenshot and proposal.
```

The user reports that moving the mouse toward the Approve button appears to trigger this behavior. The exact cause is not yet confirmed.

Possible explanations to investigate:

- The NOVA interface itself changes between screenshot capture and approval.
- Hover effects or other dynamic screen elements change the captured image.
- Cursor rendering or capture behavior affects comparison.
- The screenshot comparison is too sensitive to small changes.

A browser test previously confirmed that a 409 response can invalidate the proposal and hide its card. That does not establish that the normal physical-mouse workflow works reliably.

**Acceptance criteria:** Moving the mouse to Approve and clicking it should work when the target application remains unchanged. A meaningful change to the target application should still invalidate the proposal.

### Intermittent vision inference failure

Ollama previously returned HTTP 500 with `prediction aborted, token repeat limit reached`. Subsequent live requests succeeded. Diagnostic logging has been added to help identify future failures.

## Development roadmap

### Phase 1 — Local assistant

- [x] FastAPI backend
- [x] Ollama integration
- [x] Streaming chat
- [x] SQLite history
- [x] Web interface

### Phase 2 — Desktop vision

- [x] Screenshot capture
- [x] Image resizing and validation
- [x] Vision model configuration

### Phase 3A — Mouse control

- [x] Mouse proposals and approval
- [x] Move, click, right-click, and double-click
- [x] Emergency stop and expiry
- [ ] Verify reliable physical-mouse approval without false screen-change rejection

### Phase 3B — Keyboard control

- [ ] Text entry
- [ ] Individual key presses
- [ ] Keyboard shortcuts
- [ ] Approval-gated execution

### Phase 4 — Visual agent

- [ ] Natural-language task planning
- [ ] Observe, propose, approve, execute, and re-observe loop
- [ ] Multi-step task progress
- [ ] Task cancellation and recovery

## Troubleshooting

**Ollama models are unavailable**

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/tags
```

**Check desktop-control status**

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/control/status
```

**Approval fails with HTTP 409**

Inspect the actual request to `/api/control/proposals/{id}/approve` in the browser Network panel. Check the response body and backend logs. A 409 may be an intentional rejection of an invalidated proposal, but repeated rejection of fresh proposals needs investigation.

**Frontend connects to the wrong backend**

Check the frontend settings and browser local storage. The expected backend port is `8000`, not `8001`.

## Project goal

NOVA should eventually be able to understand a task, inspect the desktop, propose appropriate actions, and complete approved steps while keeping the user in control of what happens on their computer.
