"""Elasticsearch storage for L0/L1/L2 (separate indices) and the full-text / vector search calls.

Indices (prefix LEVELS_INDEX_PREFIX, default lab3):
  <p>-l0  one record per document: folder, path, title, hash, L1 pointer, counts      (no vectors)
  <p>-l1  one record per document: title, description, summary, keywords, structure_text,
          sections (object array: id, title, range, fragment ids) + embedding of the L1 text
  <p>-l2  one record per fragment: ids, section, line/page range, exact text + embedding
Record ids are the stable document_id / fragment_id, so re-indexing overwrites instead of duplicating.
Vectors: dense_vector, cosine, HNSW (index: true), dims = EMBED_DIMS.
"""
from __future__ import annotations

import base64
import json

from elasticsearch import Elasticsearch, helpers
from elasticsearch import exceptions as es_exc

from .config import NavConfig
from .embed import Embedder
from .levels import Levels

TEXT = {"type": "text", "analyzer": "english", "fields": {"std": {"type": "text", "analyzer": "standard"}}}


def mappings(dims: int) -> dict:
    vec = {"type": "dense_vector", "dims": dims, "index": True, "similarity": "cosine"}
    common = {"document_id": {"type": "keyword"}, "path": {"type": "keyword"}, "folder": {"type": "keyword"},
              "title": {**TEXT, "fields": {**TEXT["fields"], "raw": {"type": "keyword"}}},
              "content_hash": {"type": "keyword"}, "indexed_at": {"type": "date"}}
    return {
        "l0": {"dynamic": "strict", "properties": {
            **common, "description": TEXT, "l1_ref": {"type": "keyword"}, "l1_status": {"type": "keyword"},
            "kind": {"type": "keyword"},
            "n_sections": {"type": "integer"}, "n_fragments": {"type": "integer"}, "pages": {"type": "integer"},
            "n_lines": {"type": "integer"}}},
        "l1": {"dynamic": "strict", "properties": {
            **common, "description": TEXT, "summary": TEXT, "keywords": {**TEXT, "fields": {"kw": {"type": "keyword"}}},
            "structure_text": TEXT, "n_fragments": {"type": "integer"}, "pages": {"type": "integer"},
            "sections": {"type": "object", "enabled": False}, "embedding": vec}},
        "l2": {"dynamic": "strict", "properties": {
            **common, "fragment_id": {"type": "keyword"}, "section_id": {"type": "keyword"},
            "section_title": TEXT, "ordinal": {"type": "integer"}, "start_line": {"type": "integer"},
            "end_line": {"type": "integer"}, "page_start": {"type": "integer"}, "page_end": {"type": "integer"},
            "text": TEXT, "tokens": {"type": "integer"}, "prev_id": {"type": "keyword"},
            "next_id": {"type": "keyword"}, "embedding": vec}},
    }


class LevelIndex:
    def __init__(self, cfg: NavConfig, embedder: Embedder | None = None):
        self.cfg = cfg
        self.es = Elasticsearch(cfg.es_url, request_timeout=30, max_retries=1, retry_on_timeout=True)
        self.embedder = embedder

    def name(self, level: str) -> str:
        return {"l0": self.cfg.l0, "l1": self.cfg.l1, "l2": self.cfg.l2}[level.lower()]

    def ensure(self) -> dict:
        created = []
        for lvl, mp in mappings(self.cfg.embed_dims).items():
            idx = self.name(lvl)
            if not self.es.indices.exists(index=idx):
                try:
                    self.es.indices.create(index=idx, settings={"number_of_shards": 1, "number_of_replicas": 0},
                                           mappings=mp)
                    created.append(idx)
                except es_exc.BadRequestError as e:
                    if "resource_already_exists" not in str(e):
                        raise
        return {"created": created}

    def drop(self):
        for lvl in ("l0", "l1", "l2"):
            self.es.indices.delete(index=self.name(lvl), ignore_unavailable=True)

    # writing
    def index_document(self, levels: Levels, document_id: str) -> dict:
        """Write L0 + L1 + all L2 fragments of one document (with embeddings). Idempotent."""
        from .levels import now_iso
        l1 = levels.load_l1(document_id)
        if not l1:
            return {"ok": False, "error": {"code": "NO_L1", "message": "write_l1 must succeed before indexing"}}
        frags = levels.load_fragments(document_id)
        l0 = next((r for r in levels.l0_records() if r["document_id"] == document_id), None)
        self.ensure()
        ts = now_iso()
        l1_text = "\n".join([l1["title"], l1.get("description", ""), l1["summary"], levels.structure_text(l1)])
        vecs = self.embedder.embed([l1_text] + [f"{f['section_title']}\n{f['text']}" for f in frags], "passage")
        actions = [{"_index": self.cfg.l0, "_id": document_id, "_source": {
            k: l0[k] for k in ("document_id", "path", "folder", "title", "description", "content_hash", "l1_ref",
                               "l1_status", "n_sections", "n_fragments", "pages", "n_lines", "kind")} | {"indexed_at": ts}},
                   {"_index": self.cfg.l1, "_id": document_id, "_source": {
                       "document_id": document_id, "path": l1["path"], "folder": l1["folder"], "title": l1["title"],
                       "description": l1.get("description", ""), "summary": l1["summary"],
                       "keywords": l1.get("keywords", []), "structure_text": levels.structure_text(l1),
                       "sections": l1["sections"], "n_fragments": l1["n_fragments"], "pages": l1["pages"],
                       "content_hash": l1["content_hash"], "indexed_at": ts, "embedding": vecs[0]}}]
        for f, v in zip(frags, vecs[1:]):
            actions.append({"_index": self.cfg.l2, "_id": f["fragment_id"], "_source": {
                k: f[k] for k in ("fragment_id", "document_id", "section_id", "section_title", "ordinal", "start_line",
                                  "end_line", "page_start", "page_end", "text", "tokens", "prev_id", "next_id", "path",
                                  "folder", "title", "content_hash")} | {"indexed_at": ts, "embedding": v}})
        ok, errors = helpers.bulk(self.es, actions, raise_on_error=False, refresh="wait_for")
        # stale fragments of an older version of this document (only after a content change)
        stale = self.es.delete_by_query(index=self.cfg.l2, refresh=True, conflicts="proceed", query={"bool": {
            "filter": [{"term": {"document_id": document_id}}],
            "must_not": [{"term": {"content_hash": l1["content_hash"]}}]}})
        return {"ok": not errors, "document_id": document_id, "l0": 1, "l1": 1, "l2": len(frags),
                "bulk_ok": ok, "errors": [str(e)[:200] for e in errors[:3]],
                "stale_fragments_removed": stale.get("deleted", 0)}

    def sync_l0(self, levels: Levels) -> dict:
        """L0 in ES = every catalogued document in data/ (also empty ones without L1). Idempotent."""
        from .levels import now_iso
        self.ensure()
        recs = levels.l0_records()
        keys = ("document_id", "path", "folder", "title", "description", "content_hash", "l1_ref", "l1_status",
                "n_sections", "n_fragments", "pages", "n_lines", "kind")
        acts = [{"_index": self.cfg.l0, "_id": r["document_id"], "_source": {k: r[k] for k in keys} | {"indexed_at": now_iso()}}
                for r in recs]
        ok, errors = helpers.bulk(self.es, acts, raise_on_error=False, refresh="wait_for")
        live = {r["document_id"] for r in recs}
        gone = [i for i in self.ids("l0", "document_id") if i not in live]
        for i in gone:
            self.es.delete(index=self.cfg.l0, id=i, refresh=True)
        return {"l0_records": len(recs), "bulk_ok": ok, "errors": len(errors), "removed": len(gone)}

    def counts(self) -> dict:
        out = {}
        for lvl in ("l0", "l1", "l2"):
            try:
                out[lvl] = self.es.count(index=self.name(lvl))["count"]
            except es_exc.NotFoundError:
                out[lvl] = 0
        return out

    def ids(self, level: str, field: str) -> list[str]:
        """Every value of `field` in an index (duplicate checks)."""
        res = helpers.scan(self.es, index=self.name(level), query={"query": {"match_all": {}}}, _source=[field])
        return [h["_source"][field] for h in res]

    # searching
    @staticmethod
    def scope_filter(folder: str | None, document_ids: list[str] | None) -> list[dict]:
        flt = []
        if folder:
            flt.append({"term": {"folder": folder.strip().strip("/").removeprefix("data/")}})
        if document_ids:
            flt.append({"terms": {"document_id": list(document_ids)}})
        return flt

    @staticmethod
    def enc(sort_values) -> str:
        return base64.urlsafe_b64encode(json.dumps(sort_values).encode()).decode()

    @staticmethod
    def dec(cursor: str):
        return json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())

    def fulltext(self, level: str, query: str, *, folder=None, document_ids=None, page_size=8, cursor=None,
                 ranked=True) -> dict:
        """BM25 full-text search. ranked=True: best first (sort by score). ranked=False (exhaustive):
        EVERY matching record in document/reading order; total is exact; the cursor reaches all hits."""
        lvl = level.lower()
        if lvl == "l1":
            must = {"multi_match": {"query": query, "fields": ["title^3", "keywords^2", "description^2", "summary",
                                                               "structure_text", "title.std", "summary.std"]}}
            hl = {"summary": {}, "structure_text": {}, "description": {}, "title": {}}
            sort = ([{"_score": "desc"}, {"document_id": "asc"}] if ranked else [{"path": "asc"}, {"document_id": "asc"}])
        else:
            must = {"multi_match": {"query": query, "fields": ["text", "text.std", "section_title^0.5"]}}
            hl = {"text": {"fragment_size": 220, "number_of_fragments": 2}}
            sort = ([{"_score": "desc"}, {"fragment_id": "asc"}] if ranked else [{"path": "asc"}, {"ordinal": "asc"}])
        body = {"query": {"bool": {"must": [must], "filter": self.scope_filter(folder, document_ids)}},
                "sort": sort, "size": page_size, "track_total_hits": True,
                "highlight": {"fields": hl, "pre_tags": ["**"], "post_tags": ["**"]},
                "_source": {"excludes": ["embedding", "sections"]}}
        if cursor:
            body["search_after"] = self.dec(cursor)
        r = self.es.search(index=self.name(lvl), **body)
        hits = r["hits"]["hits"]
        total = r["hits"]["total"]["value"]
        nxt = self.enc(hits[-1]["sort"]) if len(hits) == page_size else None
        return {"total": total, "hits": hits, "next_cursor": nxt}

    def vector(self, level: str, query: str, *, folder=None, document_ids=None, k=8) -> dict:
        lvl = level.lower()
        qv = self.embedder.embed([query], "query")[0]
        knn = {"field": "embedding", "query_vector": qv, "k": k, "num_candidates": max(50, k * 8)}
        flt = self.scope_filter(folder, document_ids)
        if flt:
            knn["filter"] = flt
        r = self.es.search(index=self.name(lvl), knn=knn, size=k, _source={"excludes": ["embedding", "sections"]})
        return {"hits": r["hits"]["hits"], "k": k}

    def get(self, level: str, _id: str) -> dict | None:
        try:
            return self.es.get(index=self.name(level), id=_id, source_excludes=["embedding"])["_source"]
        except es_exc.NotFoundError:
            return None
