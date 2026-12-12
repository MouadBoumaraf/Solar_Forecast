import os
from datetime import date, timedelta

import ollama

from tools import get_forecast, get_week_forecast

MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

MODEL_FACTS = (
    " About the model: HistGradientBoosting on 13 daily weather features from "
    "Open-Meteo, trained on PVGIS data for a 5 kWp system at FH Hagenberg; "
    "validation MAE on 2022 was 2.51 kWh/day."
)


def clean_arguments(args: dict) -> dict:
    """Small models sometimes nest the real arguments inside a 'properties' key."""
    if isinstance(args.get("properties"), dict):
        args = args["properties"]
    return {k: v for k, v in args.items() if k == "date"}


def date_reference() -> str:
    names = {1: "tomorrow", 2: "the day after tomorrow / in 2 days"}
    rows = []
    for i in range(1, 8):
        d = date.today() + timedelta(days=i)
        label = names.get(i, f"in {i} days")
        rows.append(f"{label} = {d.isoformat()} ({d.strftime('%A')})")
    return (
        " Date reference: " + "; ".join(rows) + ". "
        "Always pass the exact YYYY-MM-DD date from this reference to get_forecast."
    )


def build_system_prompt(selected_date, days, include_facts=False) -> str:
    prompt = (
        f"Today is {date.today()}. You are a solar forecast assistant. "
        "You CAN give forecasts: the get_forecast tool provides them. "
        "Forecasts exist only for tomorrow and later. If the user asks about today, "
        "say today's forecast is not available and offer tomorrow's. "
        "Never invent numbers. Answer in short sentences."
    )
    if days:
        shown = "; ".join(f"{d['date']}: {d['kwh']:.2f} kWh" for d in days)
        prompt += f" The page currently shows these predictions: {shown}."
        prompt += " Use them when they answer the question; use get_forecast for other dates."
    if selected_date:
        prompt += f" The user selected {selected_date}."
    return prompt + date_reference() + (MODEL_FACTS if include_facts else "")


def ask(question: str, selected_date=None, days=None) -> str:
    if days is None:
        days = get_week_forecast()
    print("DEBUG days:", days)

    q = question.lower()
    include_facts = any(
        w in q for w in ("model", "accura", "how good", "error", "mae", "feature", "input", "trained")
    )

    messages = [
        {"role": "system", "content": build_system_prompt(selected_date, days, include_facts)},
        {"role": "user", "content": question},
    ]

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        tools=[get_forecast],
        options={"temperature": 0},
    )
    messages.append(response.message)

    tool_calls = response.message.tool_calls or []
    if not tool_calls:
        return response.message.content

    for call in tool_calls:
        print("DEBUG tool call:", call.function.arguments)
        if call.function.name == "get_forecast":
            try:
                result = get_forecast(**clean_arguments(call.function.arguments))
            except TypeError:
                result = "Error: missing date. Call get_forecast with a date in YYYY-MM-DD format."
            messages.append(
                {"role": "tool", "tool_name": call.function.name, "content": result}
            )

    messages.append({
        "role": "user",
        "content": "Using only the tool result above, answer my question in one short sentence.",
    })

    final = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
    return final.message.content


if __name__ == "__main__":
    while True:
        q = input("You: ")
        if q.strip().lower() in {"exit", "quit"}:
            break
        print("Assistant:", ask(q))