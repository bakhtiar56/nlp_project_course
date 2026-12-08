# Lecture 8: vector search in practice

Study notes on vector search in practice.

## Motivation
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. A navigational index stores document summaries and tables of contents next to the passages.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Chunking long documents into passages improves vector search but loses some document-level context. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Phrase queries need positional postings so that adjacent terms can be verified. Evaluation uses judged queries; precision at k only looks at the first k results.

## Indexing
Query expansion adds related terms, which can improve recall but may hurt precision. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. An inverted index maps each term to the documents that contain it.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.

## Query processing
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Highlighting returns the matching fragment so the reader can verify why a result was returned.
A navigational index stores document summaries and tables of contents next to the passages. Chunking long documents into passages improves vector search but loses some document-level context.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
An inverted index maps each term to the documents that contain it. Phrase queries need positional postings so that adjacent terms can be verified.

## Scoring
Phrase queries need positional postings so that adjacent terms can be verified. Query expansion adds related terms, which can improve recall but may hurt precision.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Evaluation uses judged queries; precision at k only looks at the first k results.
A navigational index stores document summaries and tables of contents next to the passages. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. An inverted index maps each term to the documents that contain it.
Chunking long documents into passages improves vector search but loses some document-level context. Highlighting returns the matching fragment so the reader can verify why a result was returned.

## Vector retrieval
Query expansion adds related terms, which can improve recall but may hurt precision. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Phrase queries need positional postings so that adjacent terms can be verified. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. A navigational index stores document summaries and tables of contents next to the passages.
HNSW parameter m controls graph degree; ef_search controls the size of the candidate list at query time.

## Evaluation
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. A navigational index stores document summaries and tables of contents next to the passages.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.
Chunking long documents into passages improves vector search but loses some document-level context. Query expansion adds related terms, which can improve recall but may hurt precision.
Evaluation uses judged queries; precision at k only looks at the first k results. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.

## Practical advice
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Evaluation uses judged queries; precision at k only looks at the first k results.
An inverted index maps each term to the documents that contain it. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
A navigational index stores document summaries and tables of contents next to the passages. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Chunking long documents into passages improves vector search but loses some document-level context. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Query expansion adds related terms, which can improve recall but may hurt precision. Phrase queries need positional postings so that adjacent terms can be verified.
