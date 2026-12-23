#!/usr/bin/env python3
"""Generate new questions grounded in indexed passages.

  python3 -m rag.generate --topic fixed_income --count 10
A second model call answers each question without seeing the key; disagreements are dropped."""
import argparse
import json
import random
import re
from pathlib import Path

import anthropic
from pydantic import BaseModel

from mock.blueprint import TOPICS
from mock.exam import load_bank, stem_key
from rag.store import search

OUT = Path(__file__).resolve().parent.parent / "mock" / "generated"
MODEL = "claude-opus-5-6"
COPY_WORDS = 12


class Question(BaseModel):
    stem: str
    correct: str
    wrong_1: str
    wrong_2: str
    explanation: str


class Batch(BaseModel):
    questions: list[Question]


class Verdict(BaseModel):
    answer: str  # "A", "B", "C" or "NONE"
    single_correct_answer: bool


def ask(client, system, prompt, schema):
    response = client.beta.messages.parse(
        model=MODEL, max_tokens=16000, system=system,
        messages=[{"role": "user", "content": prompt}],
        output_format=schema, output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
    )
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise RuntimeError(f"No usable output (stop_reason={response.stop_reason})")
    return response.parsed_output


def shingles(text):
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i:i + COPY_WORDS]) for i in range(len(words) - COPY_WORDS + 1)}


def well_formed(q, passages, seen):
    options = [q.correct, q.wrong_1, q.wrong_2]
    if len({o.strip().lower() for o in options}) != 3 or not all(o.strip() for o in options):
        return False
    if stem_key(q.stem) in seen:
        return False
    return not any(shingles(q.stem) & shingles(body) for body, *_ in passages)


def verified(client, q, context):
    options = [q.correct, q.wrong_1, q.wrong_2]
    random.shuffle(options)
    listed = "\n".join(f"{letter}. {text}" for letter, text in zip("ABC", options))
    verdict = ask(client, "You are a careful examiner. Solve the question yourself. Answer NONE if no option is right.",
                  f"Reference passages:\n{context}\n\nQuestion: {q.stem}\n{listed}", Verdict)
    return verdict.single_correct_answer and verdict.answer in "ABC" and len(verdict.answer) == 1 \
        and options["ABC".index(verdict.answer)] == q.correct


def generate(topic, count):
    name, _, _, _, subtopics = TOPICS[topic]
    client = anthropic.Anthropic()
    path = OUT / f"{topic}.json"
    rows = json.loads(path.read_text()) if path.exists() else []
    seen = {key for (_, t, key) in load_bank() if t == topic}
    added = 0
    for subtopic in random.sample(subtopics, len(subtopics)) * 3:
        if added >= count:
            break
        passages = search(f"{name} {subtopic}")
        if not passages:
            print(f"  no passages for {subtopic!r}; skipped")
            continue
        context = "\n\n".join(f"[{source}] {body}" for body, source, _ in passages)
        batch = ask(
            client,
            "You write original multiple-choice practice questions at CFA Level I difficulty. Each has one correct "
            "option and two plausible distractors built from common mistakes. Test the concept in your own wording "
            "and with your own numbers; never copy sentences from the passages. The stem must be answerable without "
            "the passages. Explanations show the reasoning or calculation.",
            f"Topic: {name}\nSubtopic: {subtopic}\nWrite {min(3, count - added)} questions.\n\n"
            f"Passages for grounding:\n{context}",
            Batch,
        )
        sources = "; ".join(sorted({f"{s} ({lic})" for _, s, lic in passages}))
        for q in batch.questions:
            if added < count and well_formed(q, passages, seen) and verified(client, q, context):
                rows.append([q.stem, q.correct, q.wrong_1, q.wrong_2, q.explanation, sources])
                seen.add(stem_key(q.stem))
                added += 1
        OUT.mkdir(exist_ok=True)
        path.write_text(json.dumps(rows, indent=1), encoding="utf-8")
        print(f"  {subtopic}: {added}/{count} accepted")
    return added


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", choices=[*TOPICS, "all"], required=True)
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()
    for t in TOPICS if args.topic == "all" else [args.topic]:
        print(t)
        generate(t, args.count)
