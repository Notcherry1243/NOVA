from pathlib import Path
import sqlite3
import uuid


class ConversationService:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    title TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(conversation_id) REFERENCES conversations(conversation_id)
                        ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                    ON messages(conversation_id, id);
                """
            )

    def create_conversation(self, first_message: str) -> str:
        conversation_id = str(uuid.uuid4())
        title = first_message.strip().replace("\n", " ")[:80]
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO conversations(conversation_id, title) VALUES (?, ?)",
                (conversation_id, title),
            )
        return conversation_id

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP "
                "WHERE conversation_id = ?",
                (conversation_id,),
            )
            if cursor.rowcount == 0:
                raise KeyError(conversation_id)
            connection.execute(
                "INSERT INTO messages(conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content),
            )

    def get_history(self, conversation_id: str) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT role, content FROM messages "
                "WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()
        return [{"role": row[0], "content": row[1]} for row in rows]

    def get_conversation(self, conversation_id: str) -> dict | None:
        with self._connect() as connection:
            conversation = connection.execute(
                "SELECT conversation_id, title, created_at, updated_at "
                "FROM conversations WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()
            if conversation is None:
                return None
            messages = connection.execute(
                "SELECT role, content, created_at FROM messages "
                "WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()

        return {
            "conversation_id": conversation[0],
            "title": conversation[1],
            "created_at": conversation[2],
            "updated_at": conversation[3],
            "messages": [
                {"role": row[0], "content": row[1], "created_at": row[2]}
                for row in messages
            ],
        }

    def list_conversations(self) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT conversation_id, title, created_at, updated_at "
                "FROM conversations ORDER BY updated_at DESC"
            ).fetchall()
        return [
            {
                "conversation_id": row[0],
                "title": row[1],
                "created_at": row[2],
                "updated_at": row[3],
            }
            for row in rows
        ]

    def conversation_exists(self, conversation_id: str) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM conversations WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()
        return row is not None

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection
