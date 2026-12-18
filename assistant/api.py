from fastapi import APIRouter
from pydantic import BaseModel, Field

from assistant.chat import MODEL, ask

router = APIRouter(prefix="/assistant", tags=["assistant"])


class DayValue(BaseModel):
    date: str
    kwh: float


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    selected_date: str | None = None
    days: list[DayValue] = Field(default_factory=list, max_length=14)


@router.get("/health")
def assistant_health():
    return {"status": "ok", "model": MODEL}


@router.post("/chat")
def chat(req: ChatRequest):
    days = [day.model_dump() for day in req.days]
    return {
        "answer": ask(
            req.message,
            selected_date=req.selected_date,
            days=days,
        )
    }
