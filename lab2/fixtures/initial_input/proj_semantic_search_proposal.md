# Project proposal: Semantic search for course materials

## Goal
Build a search service that answers student questions over lecture notes, slides
and assignments, returning the exact passage and its source file.

## Scope
- Phase 1: lexical search with Elasticsearch (BM25) over curated excerpts.
- Phase 2: dense embeddings and hybrid ranking.
- Phase 3: navigational search - jump from a hit to the folder and neighbouring lines.

## Deliverables
1. Ingestion pipeline with a document catalog (stable document ids).
2. Search API and a CLI client.
3. Evaluation set of 50 queries with relevance judgments.

## Team and timeline
Four students, eight weeks. Milestone demo in week 4.

## Risks
Notes are inconsistent in format; some files are empty or duplicated.
