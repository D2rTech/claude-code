#!/usr/bin/env python3
"""Ingest licensed documents into a SQLite full-text (BM25) index.

  python3 -m rag.store                 # reads rag/sources.json
Every source needs a licence; sources without one are refused."""
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "index.db"
WORDS = 250


def read_text(path):
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md"):
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix in (".cnxml", ".xml"):
        return " ".join(ET.parse(path).getroot().itertext())
    if suffix == ".pdf":
        from pypdf import PdfReader  # optional: pip install pypdf
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return ""


def chunks(text):
    words = text.split()
    for start in range(0, len(words), WORDS - 40):
        piece = words[start:start + WORDS]
        if len(piece) >= 60:
            yield " ".join(piece)


def build(sources, db=DB):
    db.parent.mkdir(parents=True, exist_ok=True)
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.execute("CREATE VIRTUAL TABLE chunks USING fts5(body, source UNINDEXED, license UNINDEXED, tokenize='porter')")
    total = 0
    for src in sources:
        if not src.get("license"):
            raise SystemExit(f"Source {src.get('name')!r} has no licence. Add one, or leave the source out.")
        base = (ROOT / src["path"]).resolve()
        files = [base] if base.is_file() else sorted(p for p in base.rglob("*") if p.is_file())
        for path in files:
            for piece in chunks(read_text(path)):
                con.execute("INSERT INTO chunks VALUES (?,?,?)", (piece, src["name"], src["license"]))
                total += 1
    con.commit()
    con.close()
    return total


def search(query, limit=6, db=DB):
    terms = re.findall(r"[A-Za-z]{3,}", query)
    if not terms or not db.exists():
        return []
    con = sqlite3.connect(db)
    try:
        return con.execute("SELECT body, source, license FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks) LIMIT ?",
                           (" OR ".join(f'"{t}"' for t in terms), limit)).fetchall()
    finally:
        con.close()


if __name__ == "__main__":
    manifest = json.loads((ROOT / "rag" / "sources.json").read_text())
    print(f"Indexed {build(manifest)} chunks into {DB}")
