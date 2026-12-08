---
name: analyze_large_documents
description: Analyze large (500+ page) documents and folders selectively - outline, search, read page/line ranges, record verified evidence, build the overview incrementally and keep progress resumable. Use for "study/analyze the documents in data/...".
---

# analyze_large_documents

## 1. Orient (cheap)
- `ls` / `catalog_list(folder=...)` to list the documents in scope.
- `doc_outline(path)` per document: page_count, line_count, headings with page/line.
  Never `cat` a large file (it is refused) and never page through a whole document.

## 2. Plan
- `update_progress(plan=[...])` with concrete steps, e.g. one step per document/theme:
  approaches, limitations, disputed claims, key facts, overview.

## 3. Locate, then read selectively
- `search_document(query, path)` for each theme (e.g. "limitation", "however", "disputed",
  "KEY FACT", the approach names from the outline). Use `offset` to page through hits.
- `read_pages(path, start_page, end_page)` (max 3 pages) or `read_lines(path, a, b)` only around
  hits that matter. Prefer several small reads over one big read.
- Cover the beginning, middle and end of long documents (outline headings tell you where).

## 4. Record evidence immediately
- Record evidence after EVERY 1-3 reads (the harness warns after 10 reads without evidence and
  pauses the task at 40; read text is lost at the next compaction).
- `record_evidence(claim, source_path, start_line, end_line, quote, kind, pinned)` right after
  reading. `quote` must be copied exactly from those lines.
- kinds: approach, limitation, disputed (record BOTH sides as separate records), key_fact, fact,
  constraint. Pin key facts and user constraints.

## 5. Write incrementally
- After each theme: `write_section(section_id, title, markdown)` citing evidence ids and
  `path p.N Lx-y`. Re-writing a section with new content creates a new version.
- `update_progress(notes=...)` with what is done and what is next.

## 6. Finish
- `task_status` to check coverage and budget. When criteria are met, `complete_task(final_note)`.
  If budget is nearly exhausted, write the sections you have first: partial work is saved.
- Optionally index key excerpts in Elasticsearch with the `index_excerpts` skill.
