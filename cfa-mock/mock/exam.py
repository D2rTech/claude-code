"""Builds exams and grades them. Question ids are self-describing, so the server keeps no state:
<kind>:<topic>:<key>:<seed>   kind c = hand-written, r = RAG-generated, g = calculation."""
import hashlib
import json
import random
from pathlib import Path

from .blueprint import SESSION_MINUTES, TOPICS
from .calc import GENERATORS

ROOT = Path(__file__).resolve().parent
MAX_VARIANTS = 2  # most variants of one calculation generator in a single exam


def stem_key(stem):
    return hashlib.sha1(stem.encode()).hexdigest()[:10]


def load_bank(root=ROOT):
    """{(kind, topic, key): row}; row = [stem, correct, wrong1, wrong2, explanation, source?]"""
    bank = {}
    for kind, folder in (("c", "questions"), ("r", "generated")):
        for topic in TOPICS:
            path = root / folder / f"{topic}.json"
            if path.exists():
                for row in json.loads(path.read_text(encoding="utf-8")):
                    bank[(kind, topic, stem_key(row[0]))] = row
    return bank


BANK = load_bank()


def materialise(qid):
    """Return (topic, stem, options, answer_index, explanation, source) for an id."""
    kind, topic, key, seed = qid.split(":")
    rng = random.Random(int(seed))
    if kind == "g":
        row = list(GENERATORS[topic][key](rng))
    else:
        row = BANK[(kind, topic, key)]
    options = list(row[1:4])
    rng.shuffle(options)
    source = row[5] if len(row) > 5 else None
    return topic, row[0], options, options.index(row[1]), row[4], source


def public(qid):
    topic, stem, options, *_ = materialise(qid)
    return {"id": qid, "topic": topic, "stem": stem, "options": options}


def pool_size(topic):
    fixed = sum(1 for (_, t, _) in BANK if t == topic)
    return fixed + MAX_VARIANTS * len(GENERATORS.get(topic, {}))


def pick(topic, count, rng):
    pool = [(kind, key) for (kind, t, key) in BANK if t == topic]
    pool += [("g", name) for name in GENERATORS.get(topic, {}) for _ in range(MAX_VARIANTS)]
    chosen = rng.sample(pool, min(count, len(pool)))
    ids, stems = [], set()
    for kind, key in chosen:
        while True:  # two variants of one generator must not be identical
            qid = f"{kind}:{topic}:{key}:{rng.randrange(10**9)}"
            stem = materialise(qid)[1]
            if stem not in stems:
                break
        stems.add(stem)
        ids.append(qid)
    return ids


def full_exam(seed=None):
    rng = random.Random(seed)
    sessions = []
    for number in (1, 2):
        ids = []
        for topic, (_, session, count, *_rest) in TOPICS.items():
            if session == number:
                ids += pick(topic, count, rng)
        sessions.append({"name": f"Session {number}", "minutes": SESSION_MINUTES,
                         "questions": [public(i) for i in ids]})
    return {"mode": "full", "sessions": sessions}


def topic_test(topic, count, seed=None):
    if topic not in TOPICS:
        raise ValueError("unknown topic")
    ids = pick(topic, max(1, count), random.Random(seed))
    return {"mode": "topic", "sessions": [{
        "name": TOPICS[topic][0], "minutes": len(ids) * 3 // 2 or 1,  # 90 seconds a question
        "questions": [public(i) for i in ids]}]}


def grade(ids, answers):
    """answers: {id: option index}. Unanswered counts as wrong; no negative marking."""
    review, topics, score = [], {}, 0
    for qid in ids:
        topic, stem, options, correct, explanation, source = materialise(qid)
        given = answers.get(qid)
        ok = given == correct
        score += ok
        stats = topics.setdefault(topic, {"name": TOPICS[topic][0], "correct": 0, "total": 0})
        stats["correct"] += ok
        stats["total"] += 1
        review.append({"id": qid, "topic": topic, "stem": stem, "options": options, "given": given,
                       "correct": correct, "explanation": explanation, "source": source})
    return {"score": score, "total": len(ids), "topics": topics, "review": review}


def meta():
    return {"topics": [{"id": k, "name": v[0], "session": v[1], "fullCount": v[2], "available": pool_size(k)}
                       for k, v in TOPICS.items()]}
