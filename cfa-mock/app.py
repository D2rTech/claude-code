#!/usr/bin/env python3
"""CFA Level I mock test server. Standard library only:  python3 app.py"""
import argparse
import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from mock import exam

STATIC = Path(__file__).resolve().parent / "static"
MAX_BODY = 200_000


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def send_json(self, data, status=HTTPStatus.OK):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/meta":
            return self.send_json(exam.meta())
        if url.path == "/api/exam":
            q = parse_qs(url.query)
            try:
                if q.get("mode") == ["full"]:
                    return self.send_json(exam.full_exam())
                return self.send_json(exam.topic_test(q["topic"][0], int(q.get("count", ["10"])[0])))
            except (KeyError, ValueError):
                return self.send_json({"error": "Choose a valid topic and question count."}, HTTPStatus.BAD_REQUEST)
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/grade":
            return self.send_error(HTTPStatus.NOT_FOUND)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_BODY:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if len(data["ids"]) > 200:
                raise ValueError
            return self.send_json(exam.grade(data["ids"], data["answers"]))
        except (KeyError, ValueError, TypeError, AttributeError):
            return self.send_json({"error": "This attempt could not be graded. The question bank may have "
                                            "changed since it started."}, HTTPStatus.BAD_REQUEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    print(f"Mock exam running at http://{args.host}:{args.port}")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
