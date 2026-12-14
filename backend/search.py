import asyncio
import logging
import re
from pathlib import Path

from .store import Store


def extract(path: Path, mime: str) -> list[str]:
    if mime == "text/plain":
        with path.open("rb") as f:
            return [f.read(200000).decode("utf-8", "replace")]
    if mime == "application/pdf" and path.stat().st_size <= 16000000:
        from pypdf import PdfReader

        reader = PdfReader(path)
        return [(p.extract_text() or "")[:8000] for p in reader.pages[:50]]
    return []


async def index(s: Store):
    while True:
        for (
            row
        ) in s.rows("""select id,mime from resources where status='ready' and id not in
                    (select resource from pages) limit 5"""):
            key = row["id"]
            s.readers[key] += 1
            try:
                texts = await asyncio.to_thread(extract, s.path(key), row["mime"])
            except Exception:
                logging.getLogger(__name__).exception("document extraction failed")
                texts = []
            finally:
                s.readers[key] -= 1
            with s.db:
                s.db.executemany(
                    "insert into pages values(?,?,?)",
                    [(key, i, text) for i, text in enumerate(texts or [""], 1)],
                )
        await asyncio.sleep(1)


def find(s: Store, q: str):
    tokens = re.findall(r"\w+", q)[:12]
    if not tokens:
        return []
    match = " OR ".join('"' + word + '"*' for word in tokens)
    return s.rows(
        """select resource,page,snippet(pages,2,'','','…',20) as excerpt,title from pages
                join resources on id=resource where pages match ? and status='ready' order by rank limit 25""",
        match,
    )
