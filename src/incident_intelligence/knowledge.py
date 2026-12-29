"""Local feature hashing and exact cosine search over a fixed, original corpus."""

import hashlib
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from incident_intelligence.incidents import connect
from incident_intelligence.provider import prose

ROOT = Path(__file__).resolve().parents[2] / "knowledge"
BOOKS = ("availability", "deadline", "schema", "latency")


class Chunk(BaseModel):
    model_config = ConfigDict(frozen=True)
    source: str
    part: int
    title: str
    body: str


def chunks() -> list[Chunk]:
    collection = []
    for name in BOOKS:
        f = ROOT / f"{name}.md"
        if f.is_symlink() or f.stat().st_size > 8192:
            raise ValueError("Invalid runbook")
        title, *paragraphs = f.read_text(encoding="utf-8").strip().split("\n\n")
        if not title.startswith("# ") or not 1 <= len(paragraphs) <= 8:
            raise ValueError("Invalid structure")
        for i, p in enumerate(paragraphs):
            collection.append(
                Chunk(
                    source=name, part=i + 1, title=prose(title[2:]), body=prose(" ".join(p.split()))
                )
            )
    return collection


def embed(text: str) -> str:
    values = [0] * 512
    for token in set(re.findall(r"[a-z0-9]+", text.lower())):
        index = int.from_bytes(hashlib.blake2s(token.encode(), digest_size=4).digest()) % 512
        values[index] += 1
    return str(values)


def index_books() -> None:
    corpus = chunks()
    with connect() as db:
        db.execute("DELETE FROM runbook_chunk")
        for c in corpus:
            db.execute(
                "INSERT INTO runbook_chunk VALUES (%s,%s,%s,%s,%s::vector)",
                (c.source, c.part, c.title, c.body, embed(c.title + " " + c.body)),
            )


def retrieve(query: str) -> list[Chunk]:
    if not query.strip() or len(query) > 300:
        raise ValueError("Invalid query")
    expected = set(chunks())
    hits: list[Chunk] = []
    with connect() as db:
        rows = db.execute(
            """SELECT source,part,title,body,embedding <=> %s::vector AS distance
            FROM runbook_chunk ORDER BY distance,source,part LIMIT 8""",
            (embed(query),),
        )
        for row in rows:
            if row["distance"] >= 1:
                continue
            c = Chunk.model_validate(row)
            if c not in expected:
                raise ValueError("Untrusted runbook version")
            if not any(hit.source == c.source for hit in hits):
                hits.append(c)
            if len(hits) == 2:
                break
    return hits


if __name__ == "__main__":
    index_books()
