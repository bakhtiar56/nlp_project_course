# Lecture 5: BM25 deep dive

Study notes on bm25 deep dive.

## Motivation
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Highlighting returns the matching fragment so the reader can verify why a result was returned. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
A navigational index stores document summaries and tables of contents next to the passages. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Chunking long documents into passages improves vector search but loses some document-level context.
An inverted index maps each term to the documents that contain it. Phrase queries need positional postings so that adjacent terms can be verified.

## Indexing
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. An inverted index maps each term to the documents that contain it.
A navigational index stores document summaries and tables of contents next to the passages. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Chunking long documents into passages improves vector search but loses some document-level context.

## Query processing
Chunking long documents into passages improves vector search but loses some document-level context. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.
Query expansion adds related terms, which can improve recall but may hurt precision. Phrase queries need positional postings so that adjacent terms can be verified.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.

## Scoring
Chunking long documents into passages improves vector search but loses some document-level context. Highlighting returns the matching fragment so the reader can verify why a result was returned.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Phrase queries need positional postings so that adjacent terms can be verified.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
An inverted index maps each term to the documents that contain it. Evaluation uses judged queries; precision at k only looks at the first k results.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Query expansion adds related terms, which can improve recall but may hurt precision. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.

## Vector retrieval
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. A navigational index stores document summaries and tables of contents next to the passages.
Phrase queries need positional postings so that adjacent terms can be verified. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Query expansion adds related terms, which can improve recall but may hurt precision.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. Highlighting returns the matching fragment so the reader can verify why a result was returned.

## Evaluation
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Highlighting returns the matching fragment so the reader can verify why a result was returned. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Phrase queries need positional postings so that adjacent terms can be verified.

## Practical advice
Highlighting returns the matching fragment so the reader can verify why a result was returned. Phrase queries need positional postings so that adjacent terms can be verified.
An inverted index maps each term to the documents that contain it. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
