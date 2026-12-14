"""Optional latent semantic indexing, bounded to a small local document set."""

import asyncio
from importlib.util import find_spec
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.store import Store


class LocalSearch:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.version = None
        self.documents = []

    async def query(self, store: "Store", query: str) -> list[dict]:
        if find_spec("sklearn") is None or self.lock.locked():
            return []
        async with self.lock:
            version = tuple(
                tuple(row)
                for row in store.sql(
                    "select resource,count(*) from pages where body!='' group by resource order by resource limit 500"
                )
            )
            if not version:
                return []
            if self.version != version:
                pages = store.rows("""select resource,title,page,substr(body,1,8000) as body from pages
                    join resources on id=resource where status='ready' and body!='' order by resource,page limit 500""")
                try:
                    await asyncio.to_thread(self.build, pages)
                except (ImportError, ValueError):
                    return []
                self.version = version
            matches = await asyncio.to_thread(self.lookup, query)
            return [m for m in matches if store.get(m["resource"])["status"] == "ready"]

    def build(self, pages):
        from sklearn.decomposition import TruncatedSVD
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.preprocessing import normalize

        documents = []
        for p in pages:
            for start in range(0, len(p["body"]), 480):
                documents.append(
                    {
                        "resource": p["resource"],
                        "page": p["page"],
                        "title": p["title"],
                        "excerpt": p["body"][start : start + 540].strip(),
                    }
                )
                if len(documents) >= 2000:
                    break
            if len(documents) >= 2000:
                break
        vectorizer = TfidfVectorizer(
            stop_words="english", max_features=12000, sublinear_tf=True
        )
        matrix = vectorizer.fit_transform(
            [d["title"] + " " + d["excerpt"] for d in documents]
        )
        dimensions = min(48, *matrix.shape) - 1
        if dimensions < 2:
            raise ValueError("Use keyword search for tiny corpora")
        svd = TruncatedSVD(n_components=dimensions, random_state=0)
        vectors = normalize(svd.fit_transform(matrix))
        self.documents, self.vectorizer, self.svd, self.vectors, self.matrix = (
            documents,
            vectorizer,
            svd,
            vectors,
            matrix,
        )

    def lookup(self, query):
        import numpy as np
        from sklearn.preprocessing import normalize

        vector = self.vectorizer.transform([query])
        if not vector.nnz:
            return []
        semantic = self.vectors @ normalize(self.svd.transform(vector))[0]
        # A reduced basis may discard a rare, exact match. Keep its lexical score.
        lexical = (self.matrix @ vector.T).toarray().ravel()
        scores = np.maximum(lexical, 0.6 * semantic + 0.4 * lexical)
        return [
            self.documents[i] | {"similarity": float(scores[i])}
            for i in scores.argsort()[::-1][:25]
            if scores[i] > 0.18
        ]
