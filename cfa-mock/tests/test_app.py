import json
import random
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from app import Handler
from mock import exam
from mock.blueprint import TOPICS
from mock.calc import GENERATORS


class Bank(unittest.TestCase):
    def test_every_generator_gives_three_distinct_options(self):
        for topic, gens in GENERATORS.items():
            for name, fn in gens.items():
                for seed in range(3000):
                    row = fn(random.Random(seed))
                    self.assertEqual(len(set(row[1:4])), 3, f"{topic}.{name} seed {seed}: {row[1:4]}")

    def test_hand_written_rows(self):
        stems = [row[0] for row in exam.BANK.values()]
        self.assertEqual(len(stems), len(set(stems)))
        for row in exam.BANK.values():
            self.assertEqual(len(set(row[1:4])), 3, row[0])

    def test_full_exam_matches_blueprint(self):
        for seed in range(50):
            sessions = exam.full_exam(seed)["sessions"]
            self.assertEqual([len(s["questions"]) for s in sessions], [90, 90])
            questions = [q for s in sessions for q in s["questions"]]
            self.assertEqual(len({q["stem"] for q in questions}), 180)
            for topic, (_, _, count, (low, high), _) in TOPICS.items():
                self.assertEqual(sum(q["topic"] == topic for q in questions), count)
                self.assertTrue(low <= 100 * count / 180 <= high, topic)

    def test_answers_are_not_sent_with_the_exam(self):
        q = exam.full_exam(1)["sessions"][0]["questions"][0]
        self.assertEqual(set(q), {"id", "topic", "stem", "options"})

    def test_grading(self):
        ids = [q["id"] for q in exam.topic_test("quant", 20, 3)["sessions"][0]["questions"]]
        right = {i: exam.materialise(i)[3] for i in ids}
        self.assertEqual(exam.grade(ids, right)["score"], 20)
        self.assertEqual(exam.grade(ids, {})["score"], 0)


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.log_message = lambda *a: None
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path, data=None):
        return json.load(urllib.request.urlopen(self.url + path, data))

    def test_round_trip(self):
        ids = [q["id"] for q in self.get("/api/exam?mode=topic&topic=econ&count=10")["sessions"][0]["questions"]]
        result = self.get("/api/grade", json.dumps({"ids": ids, "answers": {}}).encode())
        self.assertEqual(result["total"], 10)

    def test_bad_requests(self):
        for path, data in [("/api/exam?mode=topic&topic=nope", None), ("/api/grade", b'{"ids":["x"],"answers":{}}'),
                           ("/api/grade", b"[]")]:
            with self.assertRaises(urllib.error.HTTPError) as caught:
                self.get(path, data)
            self.assertEqual(caught.exception.code, 400)
            caught.exception.close()


class Rag(unittest.TestCase):
    def test_licence_is_required(self):
        from rag.store import build
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                build([{"name": "x", "path": tmp}], Path(tmp) / "i.db")

    def test_only_verified_and_original_questions_are_kept(self):
        from rag import generate as g
        passage = " ".join(f"word{i}" for i in range(40))
        questions = [g.Question(stem=s, correct="yes", wrong_1="no", wrong_2="maybe", explanation="e")
                     for s in ("Is this kept?", "Is this disputed?", passage)]

        def fake(client, system, prompt, schema):
            if schema is g.Batch:
                return g.Batch(questions=questions)
            options = [line for line in prompt.splitlines() if line[:3] in ("A. ", "B. ", "C. ")]
            answer = next(line[0] for line in options if line.endswith("yes"))
            return g.Verdict(answer="NONE" if "disputed" in prompt else answer, single_correct_answer=True)

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(g, "OUT", Path(tmp)), \
                mock.patch.object(g, "ask", fake), mock.patch.object(g.anthropic, "Anthropic"), \
                mock.patch.object(g, "search", lambda q: [(passage, "src", "CC BY")]):
            self.assertEqual(g.generate("econ", 3), 1)
            rows = json.loads((Path(tmp) / "econ.json").read_text())
        self.assertEqual([r[0] for r in rows], ["Is this kept?"])


if __name__ == "__main__":
    unittest.main()
