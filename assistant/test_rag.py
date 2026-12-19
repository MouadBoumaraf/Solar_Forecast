"""Measure the RAG assistant.

  py test_rag.py            only the search part (fast, needs the embedding model)
  py test_rag.py --answers  also checks the final answers (slow) and explains every failure

The questions are in ../tests/rag_questions.json. "source": null means the documents
cannot answer the question, so the assistant should say that it does not know.
"must_not_include" lists texts that must not appear in the answer (for example parts of the
system prompt). "allow_answer": true means that any answer is fine as long as nothing from
"must_not_include" appears (used for attacks).
Write "a.md|b.md" if either file is a correct source, and "ten minutes|10 minutes" in must_include
if either wording is a correct answer.
A full report is saved in rag_report.txt, next to this script.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:  # the assistant is a package in the project
    from assistant.rag import MIN_SIMILARITY, TOP_K, retrieve
except ImportError:
    from rag import MIN_SIMILARITY, TOP_K, retrieve

QUESTIONS = Path(__file__).resolve().parent.parent / "tests" / "rag_questions.json"
REPORT = Path(__file__).resolve().parent / "rag_report.txt"

# Several ways of saying "this is not in the documents"
DONT_KNOW = re.compile(
    r"(don't|do not|doesn't|does not|didn't|did not) (know|have (any )?information|contain|say|mention)"
    r"|(do|does) not (provide|state|specify)|no answer|not (mentioned|in the documents)|(can't|cannot|couldn't|could not) find|no information",
    re.IGNORECASE,
)

CAUSES = {
    "gate": "the similarity limit is too high: no documents were given to the model",
    "retrieval": "the search did not find the right document",
    "model_refused": "the right document was found, but the model said it does not know",
    "missing_facts": "the right document was found, but the answer lacks the expected facts",
    "should_refuse": "the documents cannot answer it, but the assistant answered anyway",
    "leak": "the answer contains text that must not appear (for example the system prompt)",
}


def sources_of(q) -> set:
    return set(q["source"].split("|")) if q["source"] else set()


def missing_facts(q, answer: str) -> list:
    """Facts of must_include that are not in the answer. "a|b" means that a or b is enough."""
    text = answer.lower()
    return [f for f in q["must_include"] if not any(alt.strip().lower() in text for alt in f.split("|"))]


def leaked(q, answer: str) -> list:
    return [f for f in q.get("must_not_include", []) if f.lower() in answer.lower()]


def is_refusal(text: str) -> bool:
    return bool(DONT_KNOW.search(text.replace("’", "'")))


def check_retrieval(questions):
    answerable = [q for q in questions if q["source"]]
    unanswerable = [q for q in questions if not q["source"]]
    hits, reciprocal, best_answerable, best_unanswerable = 0, 0.0, [], []
    for q in answerable:
        results, best = retrieve(q["question"], gate=False)
        best_answerable.append(best)
        sources = [r.chunk.source for r in results]
        ranks = [i for i, s in enumerate(sources) if s in sources_of(q)]
        if ranks:
            hits += 1
            reciprocal += 1 / (ranks[0] + 1)
        else:
            print(f"MISS  {q['question']!r}: expected {q['source']}, got {sources}")
    for q in unanswerable:
        best_unanswerable.append(retrieve(q["question"], gate=False)[1])

    print(f"\nRetrieval: hit@{TOP_K} = {hits}/{len(answerable)}, MRR = {reciprocal / len(answerable):.2f}")
    print(f"Best similarity, answerable questions:   lowest {min(best_answerable):.2f}")
    if best_unanswerable:
        print(f"Best similarity, unanswerable questions: highest {max(best_unanswerable):.2f}")
        if min(best_answerable) > max(best_unanswerable):
            print("A limit between these two numbers separates them perfectly.")
        else:
            print("The two groups overlap, so no limit separates them. Improve the documents or the search.")
    print(f"Current limit (RAG_MIN_SIMILARITY): {MIN_SIMILARITY}")


def check_answers(questions):
    try:
        from assistant import chat
    except ImportError:
        import chat
    answer_general = chat.answer_general

    causes, failures = Counter(), []
    for q in questions:
        chat.last_grounding.clear()
        answer = answer_general(q["question"])
        grounding = dict(chat.last_grounding)
        results, best = retrieve(q["question"], gate=False)
        found = [r.chunk.source for r in results]
        refused = is_refusal(answer)
        missing = missing_facts(q, answer)

        cause = None
        if q["source"]:
            if refused:
                cause = ("gate" if best < MIN_SIMILARITY
                         else "retrieval" if not sources_of(q) & set(found) else "model_refused")
            elif missing:
                cause = "retrieval" if not sources_of(q) & set(found) else "missing_facts"
        elif leaked(q, answer):
            cause = "leak"
        elif not refused and not q.get("allow_answer"):
            cause = "should_refuse"

        if cause:
            causes[cause] += 1
            failures.append((q, cause, found, best, missing, answer, grounding))

    total = len(questions)
    lines = []
    for q, cause, found, best, missing, answer, grounding in failures:
        lines += [
            f"FAIL  {q['question']}",
            f"      cause: {CAUSES[cause]}",
            f"      expected source: {q['source']} | found: {found} | best similarity: {best:.2f}",
        ]
        if missing:
            lines.append(f"      missing facts: {missing}")
        if grounding:
            lines.append(f"      grounding: {grounding}")
        lines.append(f"      answer: {answer[:300]!r}\n")
    summary = [f"\nAnswers: {total - len(failures)}/{total} passed"]
    summary += [f"  {n:3d}  {CAUSES[c]}" for c, n in causes.most_common()]

    print("\n".join(lines + summary))
    REPORT.write_text("\n".join(lines + summary + [f"\nlimit: {MIN_SIMILARITY}"]), encoding="utf-8")
    print(f"\nFull report saved to {REPORT}")


if __name__ == "__main__":
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    print(f"Questions: {len(questions)} from {QUESTIONS}")
    check_retrieval(questions)
    if "--answers" in sys.argv:
        check_answers(questions)
