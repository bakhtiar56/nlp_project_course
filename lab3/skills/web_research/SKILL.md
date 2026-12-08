---
name: web_research
description: Independent topic-based web research - formulate queries, build and curate a de-duplicated URL queue, fetch and read full pages, record evidence with URLs and lines, compare sources and write an evidence-backed overview within the web budget. Use for "research X online".
---

# web_research

The user gives a topic and constraints, never URLs. You discover sources yourself.

## 1. Queries
- Write 3-6 distinct queries covering different angles of the topic (synonyms, sub-topics,
  "limitations of ...", "comparison ..."). `web_search(query)`; use `page=2` only for promising
  queries. Repeating a query is free (cache) but adds nothing.
- Refine queries based on what you learned (new terms found in pages).

## 2. Curate the queue
- `queue_status()` shows every discovered URL (duplicates are merged automatically).
- `select_sources(url_ids, reason)` for relevant, diverse, authoritative pages;
  `reject_sources(url_ids, reason)` for off-topic / duplicate / low-value ones. Reasons are
  reported in the final report.

## 3. Read full pages
- `web_fetch(url_id)` for selected sources. Snippets are not evidence.
- The page text is saved in `data/web/...md`; use `read_lines` / `search_document(query,
  path=<document_path>)` to read beyond the excerpt. Fetch errors (404, 503, timeout, too large)
  are recorded; do not retry them blindly.
- Follow a link from a fetched page with `web_fetch(<url>)` only when it clearly adds evidence.

## 4. Evidence and overview
- `record_evidence` with `source_path` = the data/web/... document_path and an exact quote.
- `write_section` incrementally: approaches, comparison of limitations, open/unverified points.
  Cite evidence ids and URLs. State explicitly what remains unverified.

## 5. Stop rules
- Stop when you have enough evidence for every part of the request, when new queries/pages add
  nothing new, or when `task_status` shows the web or token budget nearly used. Reading the
  whole queue is not required: unread URLs are reported as omissions with reasons.
- Then `complete_task(final_note)`.
