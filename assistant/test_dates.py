"""Run with Ollama running:  python test_dates.py

These phrases are only for measuring. The assistant never sees this list.
"""
from chat import MODEL, understand
from date_parser import WEEKDAYS, get_today

TODAY = get_today()


def offsets(*numbers):
    return set(numbers)


def next_weekdays(*names):
    return offsets(*[(WEEKDAYS.index(n) - TODAY.weekday()) % 7 or 7 for n in names])


CASES = [
    ("what is the prediction for after tomorrow", offsets(2)),
    ("the day after tmrw?", offsets(2)),
    ("overmorrow", offsets(2)),
    ("how about 2moro", offsets(1)),
    ("tmr output", offsets(1)),
    ("in 3 days", offsets(3)),
    ("two days from now", offsets(2)),
    ("5 days from today", offsets(5)),
    ("in a week", offsets(7)),
    ("next two days", offsets(1, 2)),
    ("whats sat gonna be like", next_weekdays("saturday")),
    ("this weekend?", next_weekdays("saturday", "sunday")),
    ("tomorrow and in 4 days", offsets(1, 4)),
    ("how much today", offsets(0)),
    ("what about in 10 days", offsets(10)),
    ("and yesterday?", offsets(-1)),
    ("what data were you trained on", set()),
]

if __name__ == "__main__":
    passed = 0
    for text, expected in CASES:
        got, _ = understand(text)
        ok = got == expected
        passed += ok
        if not ok:
            print(f"FAIL {text!r}: expected days {sorted(expected)}, got {sorted(got)}")
    print(f"{passed}/{len(CASES)} passed with {MODEL}")
