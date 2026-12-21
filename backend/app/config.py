from dataclasses import dataclass
from pathlib import Path
import os


BACKEND_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3.5:4b"
    database_path: Path = BACKEND_DIR / "nova.db"
    request_timeout_seconds: float = 120.0
    max_message_length: int = 50_000
    max_request_bytes: int = 1_048_576


def load_settings() -> Settings:
    env_path = BACKEND_DIR / ".env"
    if env_path.exists():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

    return Settings(
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/"),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen3.5:4b"),
        database_path=Path(os.getenv("DATABASE_PATH", str(BACKEND_DIR / "nova.db"))),
        request_timeout_seconds=float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120")),
        max_message_length=int(os.getenv("MAX_MESSAGE_LENGTH", "50000")),
        max_request_bytes=int(os.getenv("MAX_REQUEST_BYTES", "1048576")),
    )
