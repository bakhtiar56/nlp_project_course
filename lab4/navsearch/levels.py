"""L0 / L1 / L2 corpus organization (own implementation; no ready-made corpus organizer).

On disk (workspace/levels/, the durable source the Elasticsearch indices are built from):
  l0.json                 L0: every catalogued document in data/ -> folder, title, hash, L1 pointer
  l1/<document_id>.json   L1: title, description, summary, keywords and the section structure
                          (each section -> line/page range and the ids of its L2 fragments)
  l2/<document_id>.jsonl  L2: ALL text of the document in fragments (fragment_id, section_id, line
                          and page range, exact text copied from the file, prev/next ids)

Who decides what
  * the ingestion AGENT chooses the folder, title, description, summary, keywords and the section
    boundaries (content-dependent; e.g. it merges tiny headings or splits an un-headed .txt);
  * deterministic CODE validates them (IDs, ranges inside the file, ordering, no overlap, every
    non-blank line covered, file hash unchanged since cataloguing) and cuts each section into
    L2 fragments of at most MAX_FRAGMENT_LINES / MAX_FRAGMENT_CHARS at blank lines or page markers.
IDs: document_id comes from the Lab 1 catalog; section_id = <document_id>#sNN, fragment_id =
<document_id>#fNNN (ordinal in reading order). L1 for an unchanged file (same content hash) is never
rebuilt, so repeated ingestion creates no duplicates.
"""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from organizer.catalog import Catalog
from organizer.workspace import ToolError, Workspace, file_hash, read_text_utf8

from .config import MAX_FRAGMENT_CHARS, MAX_FRAGMENT_LINES, MAX_SECTIONS, SUMMARY_MAX_CHARS, SUMMARY_MIN_CHARS

PAGE_RX = re.compile(r"^<!--\s*page:\s*(\d+)\s*-->\s*$")
MD_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TXT_HEADING = re.compile(r"^([A-Z][A-Za-z0-9 ,/&()'-]{1,70}):\s*$")
UPPER_TITLE = re.compile(r"^[A-Z0-9][A-Z0-9 ,/&()':-]{3,80}$")


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def page_starts(lines: list[str]) -> list[tuple[int, int]]:
    """[(line_no, page)] for every page marker."""
    return [(i, int(m.group(1))) for i, ln in enumerate(lines, 1) if (m := PAGE_RX.match(ln.strip()))]


def page_at(starts: list[tuple[int, int]], line_no: int) -> int | None:
    page = None
    for ln, p in starts:
        if ln <= line_no:
            page = p
        else:
            break
    return page


def detect_structure(lines: list[str]) -> dict:
    """Deterministic hints for the agent (not the final structure): headings and page markers."""
    heads = []
    for i, ln in enumerate(lines, 1):
        s = ln.rstrip()
        if m := MD_HEADING.match(s):
            heads.append({"line": i, "level": len(m.group(1)), "title": m.group(2)[:100]})
        elif m := TXT_HEADING.match(s):
            heads.append({"line": i, "level": 2, "title": m.group(1)[:100], "style": "label:"})
        elif i <= 3 and UPPER_TITLE.match(s) and len(s) > 6:
            heads.append({"line": i, "level": 1, "title": s.title()[:100], "style": "UPPERCASE"})
    ps = page_starts(lines)
    return {"n_lines": len(lines), "non_blank_lines": sum(1 for x in lines if x.strip()),
            "pages": len(ps), "first_page_lines": [ln for ln, _ in ps[:3]], "headings": heads}


def cut_fragments(lines: list[str], start: int, end: int) -> list[tuple[int, int]]:
    """Split [start, end] (1-based, inclusive) into fragment ranges: <= MAX_FRAGMENT_LINES lines and
    <= MAX_FRAGMENT_CHARS chars, cutting preferably before a blank line / page marker / heading.
    Leading and trailing blank lines and bare page markers are trimmed; empty ranges vanish."""
    def content(i):
        s = lines[i - 1].strip()
        return bool(s) and not PAGE_RX.match(s)

    out, cur = [], start
    while cur <= end:
        while cur <= end and not content(cur):
            cur += 1
        if cur > end:
            break
        stop, chars, best_cut = cur, 0, None
        while stop <= end:
            chars += len(lines[stop - 1]) + 1
            if stop - cur + 1 > MAX_FRAGMENT_LINES or chars > MAX_FRAGMENT_CHARS:
                if stop == cur:          # a single over-long line is its own fragment
                    best_cut = stop
                break
            nxt = lines[stop].strip() if stop < len(lines) else ""
            if stop < end and (not nxt or PAGE_RX.match(nxt) or MD_HEADING.match(nxt)):
                best_cut = stop
            stop += 1
        else:
            best_cut = end
        if stop <= end and best_cut is None:
            best_cut = stop - 1
        last = best_cut if best_cut is not None else min(stop, end)
        e = last
        while e > cur and not content(e):
            e -= 1
        out.append((cur, e))
        cur = last + 1
    return out


class Levels:
    def __init__(self, ws: Workspace, catalog: Catalog | None = None):
        self.ws = ws
        self.catalog = catalog or Catalog(ws)
        self.dir = ws.root / "levels"
        (self.dir / "l1").mkdir(parents=True, exist_ok=True)
        (self.dir / "l2").mkdir(parents=True, exist_ok=True)

    # paths / io
    def l1_path(self, doc_id: str) -> Path:
        return self.dir / "l1" / f"{doc_id}.json"

    def l2_path(self, doc_id: str) -> Path:
        return self.dir / "l2" / f"{doc_id}.jsonl"

    @staticmethod
    def _atomic(path: Path, text: str):
        tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        tmp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(tmp, path)

    def load_l1(self, doc_id: str) -> dict | None:
        p = self.l1_path(doc_id)
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    def load_fragments(self, doc_id: str) -> list[dict]:
        p = self.l2_path(doc_id)
        if not p.exists():
            return []
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]

    def fragment(self, fragment_id: str) -> dict | None:
        doc_id = fragment_id.split("#", 1)[0]
        return next((f for f in self.load_fragments(doc_id) if f["fragment_id"] == fragment_id), None)

    def doc_entry(self, key: str) -> dict:
        d = self.catalog.find(key)
        if not d:
            raise ToolError("UNKNOWN_DOCUMENT", f"No catalogued document '{key}'. Use l0_list to see document ids.")
        return d

    def source_lines(self, entry: dict) -> list[str]:
        p = self.ws.resolve(entry["current_path"])
        return read_text_utf8(p).splitlines()

    # build L1 + L2
    def build(self, document_id: str, *, title: str, description: str, summary: str, keywords: list[str],
              sections: list[dict], task_id: str | None = None) -> tuple[dict, list[dict], str]:
        """Validate the agent's L1 proposal and write L1 + L2. Returns (l1, fragments, outcome) where
        outcome is created | unchanged | rebuilt (file content changed since the last build)."""
        entry = self.doc_entry(document_id)
        doc_id = entry["document_id"]
        if not entry["current_path"].startswith("data/"):
            raise ToolError("NOT_ORGANIZED", "Move the document into a data/<folder>/ first (organize_files skill).")
        path = self.ws.resolve(entry["current_path"])
        h = file_hash(path)
        if h != entry["content_hash"]:
            raise ToolError("HASH_MISMATCH", "File content differs from the catalog hash; re-catalogue it first.")
        old = self.load_l1(doc_id)
        if old and old["content_hash"] == h:
            return old, self.load_fragments(doc_id), "unchanged"
        lines = read_text_utf8(path).splitlines()
        n = len(lines)
        errors = []
        title, description, summary = (title or "").strip(), (description or "").strip(), (summary or "").strip()
        if not title or len(title) > 160:
            errors.append("title must be 1-160 characters")
        if len(description) > 400:
            errors.append("description must be <= 400 characters")
        if not (SUMMARY_MIN_CHARS <= len(summary) <= SUMMARY_MAX_CHARS):
            errors.append(f"summary must be {SUMMARY_MIN_CHARS}-{SUMMARY_MAX_CHARS} characters (got {len(summary)})")
        if not sections:
            errors.append("at least one section is required")
        if len(sections or []) > MAX_SECTIONS:
            errors.append(f"at most {MAX_SECTIONS} sections")
        norm = []
        for i, s in enumerate(sections or [], 1):
            try:
                a, b = int(s["start_line"]), int(s["end_line"])
            except (KeyError, TypeError, ValueError):
                errors.append(f"section {i}: start_line and end_line must be integers")
                continue
            t = str(s.get("title") or "").strip()
            if not t:
                errors.append(f"section {i}: title is required")
            if not (1 <= a <= b <= n):
                errors.append(f"section {i} '{t}': range {a}-{b} is outside 1-{n} or reversed")
            norm.append({"title": t[:160], "start_line": a, "end_line": b,
                         "summary": str(s.get("summary") or "").strip()[:400]})
        norm.sort(key=lambda s: s["start_line"])
        for x, y in zip(norm, norm[1:]):
            if y["start_line"] <= x["end_line"]:
                errors.append(f"sections '{x['title']}' ({x['start_line']}-{x['end_line']}) and '{y['title']}' "
                              f"({y['start_line']}-{y['end_line']}) overlap")
        covered = set()
        for s in norm:
            covered.update(range(s["start_line"], s["end_line"] + 1))
        uncovered = [i for i in range(1, n + 1) if lines[i - 1].strip() and i not in covered]
        if uncovered and norm:
            runs, a = [], uncovered[0]
            for x, y in zip(uncovered, uncovered[1:] + [None]):
                if y != x + 1:
                    runs.append(f"{a}-{x}" if a != x else str(a))
                    a = y
            errors.append(f"non-blank lines not covered by any section: {', '.join(runs[:8])}"
                          + (" ..." if len(runs) > 8 else "") + " (L2 must store ALL text)")
        if errors:
            raise ToolError("INVALID_L1", "L1 proposal rejected: " + "; ".join(errors[:12]),
                            n_lines=n, errors=errors[:20])

        starts = page_starts(lines)
        folder = entry["current_path"].split("/")[1]
        frags, l1_sections = [], []
        for k, s in enumerate(norm, 1):
            sid = f"{doc_id}#s{k:02d}"
            ids = []
            for a, b in cut_fragments(lines, s["start_line"], s["end_line"]):
                fid = f"{doc_id}#f{len(frags) + 1:03d}"
                text = "\n".join(lines[a - 1:b])
                frags.append({"fragment_id": fid, "document_id": doc_id, "section_id": sid,
                              "section_title": s["title"], "ordinal": len(frags) + 1, "start_line": a,
                              "end_line": b, "page_start": page_at(starts, a), "page_end": page_at(starts, b),
                              "text": text, "tokens": approx_tokens(text), "path": entry["current_path"],
                              "folder": folder, "title": title, "content_hash": h})
                ids.append(fid)
            l1_sections.append({"section_id": sid, "title": s["title"], "start_line": s["start_line"],
                                "end_line": s["end_line"], "page_start": page_at(starts, s["start_line"]),
                                "page_end": page_at(starts, s["end_line"]), "summary": s["summary"],
                                "fragment_ids": ids})
        for i, f in enumerate(frags):
            f["prev_id"] = frags[i - 1]["fragment_id"] if i else None
            f["next_id"] = frags[i + 1]["fragment_id"] if i + 1 < len(frags) else None
        hints = detect_structure(lines)
        l1 = {"document_id": doc_id, "path": entry["current_path"], "folder": folder, "title": title,
              "description": description, "summary": summary,
              "keywords": [str(k)[:40] for k in (keywords or [])][:20], "content_hash": h, "n_lines": n,
              "pages": len(starts), "sections": l1_sections, "n_fragments": len(frags),
              "structure": {"source": "agent", "detected_headings": len(hints["headings"]),
                            "sections_chosen": len(l1_sections)},
              "built_at": now_iso(), "built_by_task": task_id, "version": (old or {}).get("version", 0) + 1}
        self._atomic(self.l2_path(doc_id), "".join(json.dumps(f, ensure_ascii=False) + "\n" for f in frags))
        self._atomic(self.l1_path(doc_id), json.dumps(l1, indent=2, ensure_ascii=False) + "\n")
        self.write_l0()
        return l1, frags, ("rebuilt" if old else "created")

    # L0
    def l0_records(self) -> list[dict]:
        out = []
        for d in sorted(self.catalog.documents(), key=lambda d: d["current_path"]):
            if not d["current_path"].startswith("data/"):
                continue
            l1 = self.load_l1(d["document_id"])
            status = ("empty" if d.get("size_bytes", 1) == 0 else
                      "not_built" if not l1 else
                      "stale" if l1["content_hash"] != d["content_hash"] else "built")
            out.append({"document_id": d["document_id"], "path": d["current_path"],
                        "folder": d["current_path"].split("/")[1], "title": (l1 or {}).get("title") or d["title"],
                        "description": (l1 or {}).get("description", ""), "content_hash": d["content_hash"],
                        "l1_status": status, "l1_ref": f"levels/l1/{d['document_id']}.json" if l1 else None,
                        "n_sections": len((l1 or {}).get("sections", [])),
                        "n_fragments": (l1 or {}).get("n_fragments", 0), "pages": (l1 or {}).get("pages", 0),
                        "n_lines": d.get("line_count", 0),
                        "kind": "report" if d["current_path"].split("/")[1] == self.REPORTS_FOLDER else "document"})
        return out

    def write_l0(self) -> dict:
        recs = self.l0_records()
        folders: dict[str, int] = {}
        for r in recs:
            folders[r["folder"]] = folders.get(r["folder"], 0) + 1
        l0 = {"schema": "lab4-l0/1", "updated_at": now_iso(), "documents": len(recs),
              "fragments": sum(r["n_fragments"] for r in recs), "folders": folders, "records": recs,
              # Lab 4: topic reports are L0 documents; history + latest pointer live here
              "reports": self.reports_index()}
        self._atomic(self.dir / "l0.json", json.dumps(l0, indent=2, ensure_ascii=False) + "\n")
        return l0

    REPORTS_FOLDER = "_reports"

    def reports_index(self) -> dict:
        p = self.dir / "reports.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"latest": None, "history": []}

    def write_reports_index(self, idx: dict):
        self._atomic(self.dir / "reports.json", json.dumps(idx, indent=2, ensure_ascii=False) + "\n")

    def scope_docs(self, folder: str | None = None, document_ids: list[str] | None = None,
                   built_only: bool = True) -> list[dict]:
        """Deterministic, complete L0 selection (sorted by path). folder may be 'storage' or 'data/storage'."""
        recs = self.l0_records()
        if folder:
            f = folder.strip().strip("/").removeprefix("data/")
            recs = [r for r in recs if r["folder"] == f]
        if document_ids:
            want = set(document_ids)
            recs = [r for r in recs if r["document_id"] in want or r["path"] in want]
        if built_only:
            recs = [r for r in recs if r["l1_status"] == "built"]
        return recs

    def render_l1_lines(self, l1: dict) -> list[tuple[str, str]]:
        """L1 as (location, text) lines - the text grep and full-text search on L1 operate on."""
        out = [("title", l1["title"]), ("description", l1.get("description", "")),
               ("summary", l1.get("summary", "")), ("keywords", ", ".join(l1.get("keywords", [])))]
        for s in l1["sections"]:
            rng = f"L{s['start_line']}-{s['end_line']}" + (f" p{s['page_start']}-{s['page_end']}" if s.get("page_start") else "")
            out.append((f"section {s['section_id']} title [{rng}]", s["title"]))
            if s.get("summary"):
                out.append((f"section {s['section_id']} summary", s["summary"]))
        return [(loc, t) for loc, t in out if t]

    def structure_text(self, l1: dict) -> str:
        return "\n".join(f"{s['title']}: {s.get('summary', '')}".strip(": ") for s in l1["sections"])
