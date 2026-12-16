"""Solar assistant: the LLM cleans up slang, Python does the dates and numbers."""
import os
import re
from datetime import date, timedelta
from typing import Optional

import ollama
from pydantic import BaseModel, ValidationError

from date_parser import find_days, get_today
from tools import ForecastError, fetch_kwh

MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
HORIZON = 7

class Reading(BaseModel):
    english: str          # the message without slang or typos
    wants_forecast: bool  # unreliable on small models, so not used


READ_PROMPT = (
    "Do not answer the message. "
    "english: rewrite it in standard English, writing out abbreviations, slang "
    "and misspellings in full. Keep the same meaning and the same numbers. "
    "wants_forecast: true if it asks about solar energy production or about a day."
)


def label(d: date) -> str:
    return f"{d:%A} {d.day} {d:%B}"


def read(question: str) -> Reading:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": READ_PROMPT},
                  {"role": "user", "content": question}],
        format=Reading.model_json_schema(),
        options={"temperature": 0},
    )
    return Reading.model_validate_json(response.message.content)


def understand(question: str):
    """Return (day numbers, is it a forecast question)."""
    today = get_today()
    days = find_days(question, today)
    try:
        reading = read(question)
    except ValidationError:
        return days, bool(days)
    print("DEBUG reading:", reading)
    if len(reading.english) > 3 * len(question) + 40:  # it answered instead of rewriting
        return days, bool(days)
    cleaned = find_days(reading.english, today)
    if cleaned >= days:  # accept the model's rewrite only if it loses nothing
        days = cleaned
    return days, bool(days)


def answer_forecast(dates: list[date], days: Optional[list]) -> str:
    """Numbers are written by code, so the LLM cannot change or invent them."""
    today = get_today()
    first, last = today + timedelta(days=1), today + timedelta(days=HORIZON)
    valid = [d for d in dates if first <= d <= last]
    limits = f"I can only forecast from {label(first)} to {label(last)}."
    if not valid:
        return limits

    shown = {d["date"]: d["kwh"] for d in days or []}
    try:
        values = {d: shown[d.isoformat()] if d.isoformat() in shown else fetch_kwh(d) for d in valid}
    except ForecastError as error:
        return f"Sorry, {error}"

    text = "; ".join(f"{label(d)}: {kwh:.2f} kWh" for d, kwh in values.items()) + "."
    if len(values) > 1:
        best, worst = max(values, key=values.get), min(values, key=values.get)
        text += f" Highest: {label(best)}. Lowest: {label(worst)}."
    if len(valid) < len(dates):
        text += f" {limits}"
    return text


def answer_general(question: str) -> str:
    system = (
        "You are a solar forecast assistant. Answer in short sentences. "
        "Never state a forecast number. "
        "If they want a forecast but named no day, ask which day. "
        "The model is HistGradientBoosting on 13 daily weather features from Open-Meteo, "
        "trained on PVGIS data for a 5 kWp system at FH Hagenberg. "
        "Validation MAE on 2022 was 2.51 kWh/day."
    )
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": question}],
        options={"temperature": 0},
    )
    return response.message.content


def ask(question: str, selected_date: Optional[str] = None, days: Optional[list] = None) -> str:
    offsets, _ = understand(question)
    if offsets:
        today = get_today()
        return answer_forecast([today + timedelta(days=n) for n in sorted(offsets)], days)

    if selected_date and re.search(r"\b(this|that|selected) (day|date)\b", question.lower()):
        try:
            return answer_forecast([date.fromisoformat(selected_date)], days)
        except ValueError:
            pass
    return answer_general(question)


if __name__ == "__main__":
    while True:
        q = input("You: ")
        if q.strip().lower() in {"exit", "quit"}:
            break
        print("Assistant:", ask(q))
