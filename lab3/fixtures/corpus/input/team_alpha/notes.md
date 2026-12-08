# Team Alpha - weekly sync notes (2026-10-23)

Attendees: Sara, Omar
- Ingestion now assigns a UUID per document instead of using the path.
- Moving a file must keep its id; only current_path changes.
- Decision: store the catalog as JSON in the workspace root.
Action: Omar to add a test that moves an indexed file and checks Elasticsearch paths.
