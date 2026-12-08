claude auth login# NLP & IR Course - Lecture 3: The Inverted Index

## Why an index?
Scanning every document for every query is linear in the size of the collection.
An inverted index maps each term to the list of documents that contain it, so a
query only touches the postings lists of its own terms.

## Building the index
1. Tokenize each document into terms (split on whitespace and punctuation).
2. Normalize terms: lowercase, strip accents, optionally stem ("indexes" -> "index").
3. Emit (term, doc_id) pairs and sort them by term, then by doc_id.
4. Group pairs into a dictionary of terms with postings lists.

## Postings lists
- A postings list stores doc ids in increasing order, which enables a linear-time merge.
- Positional postings also store token positions, needed for phrase queries.
- Skip pointers speed up intersection of long lists.

## Boolean retrieval
AND queries intersect postings lists; start with the shortest list first.
OR queries take the union; NOT subtracts a list.

## Key takeaway
The dictionary usually fits in memory; postings live on disk and are compressed
with gap encoding and variable-byte codes.
