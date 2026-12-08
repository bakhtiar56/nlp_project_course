---
name: index_excerpts
description: Select useful excerpts from organized documents, attach metadata, write them to Elasticsearch through the MCP tools (upsert_excerpts), verify with search_excerpts, record status in the catalog, and keep Elasticsearch paths in sync after moves. Use for "save/put in Elastic", "index", "find in Elastic", and after moving an indexed file.
---

# index_excerpts

Elasticsearch is reached only through the MCP tools: `upsert_excerpts`, `search_excerpts`,
`update_document_path`, `count_excerpts`, `index_status`.

## 1. Select documents
- Index only what was requested: named files, a folder (`catalog_list(folder=...)`) or the
  whole collection. Documents must already be in `data/` and in the catalog
  (organize first if not).
- Skip empty documents (`skipped_empty`); never index blank excerpts.

## 2. Select excerpts
1. `document_info(path)` -> document_id, current_path, title, category, content_hash.
2. `head`/`cat` the file; line numbers are 1-based.
3. Choose 2-4 excerpts per document that carry real information relevant to the request
   (definitions, decisions, steps, key facts). Each excerpt is one contiguous section of
   3-12 lines (the server rejects more than 15), usually a heading plus its body. Do not
   cover the whole document with one excerpt unless the file has 10 lines or fewer.
   Skip boilerplate (attendee lists, blank lines).
4. For each excerpt add a one-sentence `summary` and 2-5 `tags`. Do not paraphrase in place
   of the excerpt: the server stores the exact source lines.

## 3. Write through MCP
- Call `upsert_excerpts(document_id, current_path, title, category, content_hash,
  excerpts=[{start_line, end_line, summary, tags}])` once per document.
- On `ok: true` -> `catalog_record_indexing(document_id, "indexed",
  excerpt_count=<excerpt_count_for_document>)`.
- On `ok: false` (e.g. `ES_UNAVAILABLE`, `HASH_MISMATCH`) or a tool error ->
  `catalog_record_indexing(document_id, "error", error=<message>)` and tell the user.
  **Never report indexing as successful unless upsert returned ok.**
- Re-indexing unchanged ranges is safe: ids are stable, the result shows `updated`, not
  `created`, and `count_excerpts` does not grow.

## 4. Verify
- Run `search_excerpts` with a query matching what you indexed and confirm hits come back
  with `current_path` and line ranges.

## 5. Search requests ("what do we have about X in Elastic")
- `search_excerpts(query)`; report title, current_path, lines and a short quote.
- To "open the source", `cat` (or `head`) the hit's `current_path`; cite the line range.

## 6. After a move (path synchronization)
- When `move` returns `es_sync: "pending"`: call `update_document_path(document_id,
  new_path)` (the category is derived from the folder). If ok -> `catalog_mark_synced(document_id, ok=true)`; otherwise
  `catalog_mark_synced(document_id, ok=false, error=...)` and tell the user it will be
  retried.
- On any later request, check `catalog_list` → `needs_attention` (or `catalog_list(es_sync="pending")`)
  and retry: pending path syncs with `update_document_path`, indexing errors with `upsert_excerpts`.
