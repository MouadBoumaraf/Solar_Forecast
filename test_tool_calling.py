import ollama
from datetime import date

MODEL = "llama3.2:1b"

def get_forecast(date: str) -> str:
    """Get the predicted solar energy production for a date.

    Args:
        date: The date in YYYY-MM-DD format, for example 2026-12-14.

    Returns:
        A short text with the predicted energy in kWh/day.
    """
    return f"Predicted production for {date}: 4.2 kWh/day"

messages = [
    {
        "role": "system",
        "content": f"Today is {date.today()}. You are a solar forecast assistant. "
           "You CAN give forecasts: the get_forecast tool provides them. "
           "Never say you cannot provide a forecast. "
           "Answer using only the tool result." ,
    },
    {"role": "user", "content": "How much solar energy will I get on 2026-12-14?"},
]

# First call: the model decides whether it needs the tool
response = ollama.chat(
    model=MODEL,
    messages=messages,
    tools=[get_forecast],
    options={"temperature": 0},
)
tool_calls = response.message.tool_calls or []
print("Tool calls requested:", tool_calls)

# Run the tool(s) and send the results back
# Run the tool(s) and send the results back
messages.append(response.message)
for call in tool_calls:
    if call.function.name == "get_forecast":
        result = get_forecast(**call.function.arguments)
        print("Tool result:", result)
        messages.append(
            {"role": "tool", "tool_name": call.function.name, "content": result}
        )

# NEW: remind the model what to do with the tool result
messages.append({
    "role": "user",
    "content": "Using only the tool result above, answer my question in one short sentence.",
})

# Second call: the model writes the final answer from the tool result
final = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
print("Answer:", final.message.content)