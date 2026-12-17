"""Measure the RAG assistant.

  py test_rag.py            only the search part (fast, needs the embedding model)
  py test_rag.py --answers  also checks the final answers (slow, uses the chat model)

The questions are in ../tests/rag_questions.json. Add your own 40-60 questions there.
"source": null means the documents cannot answer it, so the assistant should say it doesn't know.
Keep these questions out of the docs/ folder so they are never indexed.
"""
import json
import re
import sys
from pathlib import Path

from rag import MIN_SIMILARITY, TOP_K, retrieve

QUESTIONS = Path(__file__).resolve().parent.parent / "Docs" / "rag_questions.json"
DONT_KNOW = r"(don't|do not|doesn't|does not) know"


def main(check_answers: bool):
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    answerable = [q for q in questions if q["source"]]
    unanswerable = [q for q in questions if not q["source"]]

    hits, reciprocal, best_answerable, best_unanswerable = 0, 0.0, [], []
    for q in answerable:
        results, best = retrieve(q["question"], gate=False)
        best_answerable.append(best)
        sources = [r.chunk.source for r in results]
        if q["source"] in sources:
            hits += 1
            reciprocal += 1 / (sources.index(q["source"]) + 1)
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

    if not check_answers:
        return
    from chat import answer_general

    passed = 0
    for q in questions:
        answer = answer_general(q["question"])
        text = answer.lower()
        if q["source"]:
            ok = all(fact.lower() in text for fact in q["must_include"])
            ok = ok and not re.search(DONT_KNOW, text)
        else:
            ok = bool(re.search(DONT_KNOW, text))
        passed += ok
        if not ok:
            print(f"FAIL  {q['question']!r}\n      answer: {answer[:200]!r}")
    print(f"\nAnswers: {passed}/{len(questions)} passed")


if __name__ == "__main__":
    main("--answers" in sys.argv)
