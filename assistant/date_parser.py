"""Finds days in standard English. Returns numbers: today = 0, tomorrow = 1."""
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
N = r"(\d+|an?|" + "|".join(WORDS) + r")"
DAY = "(?:" + "|".join(WEEKDAYS) + ")"


SHORT = {"mon": "monday", "tue": "tuesday", "tues": "tuesday", "wed": "wednesday",
         "thu": "thursday", "thur": "thursday", "thurs": "thursday",
         "fri": "friday", "sat": "saturday"}


def get_today() -> date:
    return datetime.now(ZoneInfo("Europe/Vienna")).date()


def number(text: str) -> int:
    if text in ("a", "an"):
        return 1
    if text in WORDS:
        return WORDS.index(text) + 1
    return min(int(text), 365)


def find_days(text: str, today: date) -> set:
    text = text.lower()
    text = re.sub(rf"\b({'|'.join(SHORT)})\b", lambda m: SHORT[m[1]], text)
    # "two days after friday" is too complex: better to ask than to guess
    if re.search(rf"\b(days?|weeks?) (after|before|from) {DAY}", text):
        return set()

    found = set()

    def rule(pattern, days):
        """Apply a rule, then remove what it matched so it is not counted twice."""
        nonlocal text
        for match in re.finditer(pattern, text):
            found.update(days(match))
        text = re.sub(pattern, " ", text)

    # Longest expressions first
    rule(rf"\b{N} days? after tomorrow\b", lambda m: [number(m[1]) + 1])
    rule(r"\b((the )?day after tomorrow|after tomorrow|overmorrow)\b", lambda m: [2])
    rule(r"\b(the )?day before yesterday\b", lambda m: [-2])
    rule(rf"\b(next|coming) {N} days\b", lambda m: range(1, number(m[2]) + 1))
    rule(rf"\bin {N} days?\b", lambda m: [number(m[1])])
    rule(rf"\b{N} days? (from now|from today|later)\b", lambda m: [number(m[1])])
    rule(r"\b(in (a|one|1) week|(a|one|1) week from (now|today))\b", lambda m: [7])
    rule(r"\bweekend\b", lambda m: [(d - today.weekday()) % 7 or 7 for d in (5, 6)])
    rule(r"\b(this|next|the) week\b", lambda m: range(1, 8))
    rule(rf"\b{DAY}\b", lambda m: [(WEEKDAYS.index(m[0]) - today.weekday()) % 7 or 7])
    rule(r"\btoday\b", lambda m: [0])
    rule(r"\btomorrow\b", lambda m: [1])
    rule(r"\byesterday\b", lambda m: [-1])
    return found
