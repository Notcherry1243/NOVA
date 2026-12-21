from collections.abc import AsyncIterator
import json

import httpx

from app.models import OllamaModel


class OllamaUnavailableError(RuntimeError):
    pass


class OllamaModelMissingError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout_seconds: float) -> None:
        self.base_url = base_url
        self.model = model
        self.timeout_seconds = timeout_seconds

    async def get_models(self) -> list[OllamaModel]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                payload = response.json()
        except (httpx.HTTPError, json.JSONDecodeError, ValueError) as exc:
            raise OllamaUnavailableError("Ollama is unavailable") from exc

        models = []
        for item in payload.get("models", []):
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                models.append(
                    OllamaModel(
                        name=item["name"],
                        size=item.get("size"),
                        modified_at=item.get("modified_at"),
                    )
                )
        return models

    async def check_status(self) -> tuple[bool, bool, str]:
        try:
            models = await self.get_models()
        except OllamaUnavailableError:
            return False, False, "Ollama is unavailable"

        model_available = any(model.name == self.model for model in models)
        if model_available:
            return True, True, f"Model '{self.model}' is available"
        return True, False, f"Model '{self.model}' is not installed"

    async def stream_chat(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        payload = {"model": self.model, "messages": messages, "stream": True}
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/chat",
                    json=payload,
                    timeout=self.timeout_seconds,
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        try:
                            event = json.loads(line)
                        except json.JSONDecodeError as exc:
                            raise OllamaUnavailableError(
                                "Ollama returned invalid streaming data"
                            ) from exc
                        if event.get("error"):
                            raise OllamaUnavailableError(str(event["error"]))
                        content = event.get("message", {}).get("content")
                        if content:
                            yield content
                        if event.get("done") is True:
                            return
        except OllamaUnavailableError:
            raise
        except (httpx.HTTPError, ValueError) as exc:
            raise OllamaUnavailableError("Ollama is unavailable") from exc
