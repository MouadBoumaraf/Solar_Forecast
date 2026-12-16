from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from chat import MODEL, ask

app = FastAPI(title="Solar assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class DayValue(BaseModel):
    date: str
    kwh: float


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    selected_date: Optional[str] = None
    days: list[DayValue] = Field(default_factory=list, max_length=14)


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.post("/chat")
def chat(req: ChatRequest):
    days = [d.model_dump() for d in req.days]
    return {"answer": ask(req.message, req.selected_date, days)}