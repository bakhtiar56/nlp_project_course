---
name: organize_files
description: Inspect files in workspace/input (or data), choose a topic folder structure, resolve ambiguity and name conflicts, move documents into workspace/data and keep the catalog accurate. Use for "organize", "sort", "what is in ...", "move X to Y" and "I added new files".
---

# organize_files

## 1. Inspect (never classify from file names alone)
1. `ls input` (and each subfolder) to get the current list. Always re-run `ls` on a new
   request: files may have been added during the session.
2. `catalog_list` to see what is already organized. A file still in `input/` is new;
   never re-copy or re-move an already-catalogued document.
3. For every candidate file, read its content with `head` (n=25) or `cat`. Note the size:
   a 0-byte file is *empty*.

## 2. Choose the structure
- If the user named folders, use exactly those.
- Otherwise derive 3-6 topic folders from the content, short lowercase names such as
  `courses`, `projects`, `meetings`, `instructions`. Reuse existing `data/` folders
  (`ls data`) before inventing new ones.
- Classify by the main purpose of the document:
  - course/lecture/study notes -> courses
  - project proposals, specs, plans -> projects
  - meeting minutes, agendas, retros -> meetings
  - how-to guides, setup steps -> instructions
- **Ambiguous documents** (mixes topics or unclear purpose): pick the best fit, and explain
  the choice in the final report and with `catalog_update(notes=...)`; if no fit is
  reasonable, put it in `data/unsorted/` and ask the user.
- **Empty files**: move to `data/unsorted/`; the catalog records them as `skipped_empty`.
  Mention them in the report. Never delete files.

## 3. Move
- Use `move(source, destination)` with a full target path `data/<folder>/<name>`.
  `move` creates folders and updates the catalog (document_id, original/current path, hash).
- **Name conflict** (`CONFLICT` error, e.g. two `notes.md` from different subfolders): nothing
  was moved. Retry with a descriptive name derived from the origin or content, e.g.
  `data/meetings/team_alpha_notes.md`, or use `suggested_destination`. Never overwrite.
- If the user asks to move a document between data folders, `move` it the same way. If the
  move result says `es_sync: "pending"`, follow the index_excerpts skill section
  "After a move" (call `update_document_path`, then `catalog_mark_synced`).
- Optionally `write` a short `data/<folder>/README.md` describing a new folder (mode create).

## 4. Verify and report
1. `ls` the affected `data/` folders and confirm `input/` holds no remaining documents
   you intended to move.
2. Use `catalog_update` to set a clean title/category if the automatic title is poor.
3. Reply with a table or list: `old path -> new path (category)`, plus any empty,
   ambiguous or renamed files and why.
