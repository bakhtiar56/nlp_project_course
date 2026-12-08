# Lecture 6: dense retrieval

Study notes on dense retrieval.

## Motivation
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. A navigational index stores document summaries and tables of contents next to the passages.
An inverted index maps each term to the documents that contain it. Query expansion adds related terms, which can improve recall but may hurt precision.

## Indexing
An inverted index maps each term to the documents that contain it. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
A navigational index stores document summaries and tables of contents next to the passages. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Query expansion adds related terms, which can improve recall but may hurt precision. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.

## Query processing
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. A navigational index stores document summaries and tables of contents next to the passages.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Query expansion adds related terms, which can improve recall but may hurt precision. Phrase queries need positional postings so that adjacent terms can be verified.
Highlighting returns the matching fragment so the reader can verify why a result was returned. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.

## Scoring
A navigational index stores document summaries and tables of contents next to the passages. Chunking long documents into passages improves vector search but loses some document-level context.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Query expansion adds related terms, which can improve recall but may hurt precision. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. An inverted index maps each term to the documents that contain it.

## Vector retrieval
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Phrase queries need positional postings so that adjacent terms can be verified.
Query expansion adds related terms, which can improve recall but may hurt precision. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Chunking long documents into passages improves vector search but loses some document-level context. A navigational index stores document summaries and tables of contents next to the passages.

## Evaluation
Query expansion adds related terms, which can improve recall but may hurt precision. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. A navigational index stores document summaries and tables of contents next to the passages.
Phrase queries need positional postings so that adjacent terms can be verified. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Highlighting returns the matching fragment so the reader can verify why a result was returned.

## Practical advice
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Evaluation uses judged queries; precision at k only looks at the first k results.
An inverted index maps each term to the documents that contain it. Chunking long documents into passages improves vector search but loses some document-level context.
Query expansion adds related terms, which can improve recall but may hurt precision. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
