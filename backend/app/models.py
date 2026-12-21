from pydantic import BaseModel


class OllamaModel(BaseModel):
    name: str
    size: int | None = None
    modified_at: str | None = None


class ModelListResponse(BaseModel):
    models: list[OllamaModel]
