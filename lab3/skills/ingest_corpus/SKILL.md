---
name: ingest_corpus
description: Ingest a folder of documents into the navigational corpus - organize each file into data/<topic>/ (organize_files), derive its L1 (title, description, summary, sections with line ranges) from the content, build L2 fragments with write_l1 and index L0/L1/L2 in Elasticsearch with the MCP tool index_levels. Use for "ingest", "index the new folder", "build the corpus".
---

# ingest_corpus

## 0. Plan
1. `ingest_status` - files waiting in the source folder and batch documents not yet built/indexed.
2. `ls data` - reuse existing topic folders. Load `organize_files` too (it is required by `move`).
3. Work in BATCHES of 3-5 documents, each batch end to end: read -> move -> write_l1 ->
   index_levels, then the next batch. Do NOT read the whole folder first: tool results are
   summarized away at compaction and you would have to read everything again.

## 1. Organize (per file, content first)
- `inspect_document(path)` gives size, lines, pages, heading hints and a preview. Read more with
  `cat`/`head` for small files; for large files (many pages) use `doc_outline` and `read_pages`
  (never cat a large file).
- `move(source, "data/<topic>/<name>")` - topic from the content (e.g. storage, checkpointing, search,
  distributed, ml, projects, meetings, instructions). Empty files go to `data/unsorted/` (no L1 needed).
  Name conflicts: retry with a descriptive name. The catalog assigns the stable document_id.

## 2. Derive L1 (content-dependent - this is your judgment, not a fixed import)
- `title`: a clean, specific title. `description`: one sentence (kind of document, audience).
- `summary`: 2-5 sentences in your own words: what it covers, key systems/codes/claims.
- `keywords`: 3-10 exact terms worth finding (system names, error codes, config keys).
- `sections`: ordered `{title, start_line, end_line, summary}` covering every non-blank line:
  - markdown with good headings: one section per heading (merge headings with 1-2 lines into the
    neighbour; the title line can belong to the first section);
  - plain text without headings, or "Label:" lines: create logical sections yourself;
  - long manuals with chapters/pages: one section per chapter or per subsection, with ranges
    from `doc_outline`; section summaries help navigation.
- `write_l1(...)`. On `INVALID_L1` read the listed errors (uncovered lines, overlaps), fix the
  ranges and call it again. `outcome: unchanged` means it was already built - do not redo it.

## 3. Index
- `index_levels(document_id)` (MCP) right after a successful `write_l1`; check `ok` and the L2
  count. On failure retry once, then report it.

## 4. Finish
- `ingest_status` must show no files left and no todo documents.
- `finish_ingestion(report)`: folders created, ambiguous classifications and 2-3 examples of
  structure decisions you made (e.g. "sectioned the un-headed tuning guide into 8 parts").
