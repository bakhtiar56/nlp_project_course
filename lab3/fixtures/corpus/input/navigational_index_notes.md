# Notes on navigational indexes

Study notes on notes on navigational indexes.

## Motivation
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Query expansion adds related terms, which can improve recall but may hurt precision. Phrase queries need positional postings so that adjacent terms can be verified.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. An inverted index maps each term to the documents that contain it.
Evaluation uses judged queries; precision at k only looks at the first k results. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.

## Indexing
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Evaluation uses judged queries; precision at k only looks at the first k results. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
A navigational index stores document summaries and tables of contents next to the passages. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Phrase queries need positional postings so that adjacent terms can be verified.

## Query processing
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Highlighting returns the matching fragment so the reader can verify why a result was returned. Chunking long documents into passages improves vector search but loses some document-level context.
Query expansion adds related terms, which can improve recall but may hurt precision. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Phrase queries need positional postings so that adjacent terms can be verified. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. Evaluation uses judged queries; precision at k only looks at the first k results.

## Scoring
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Phrase queries need positional postings so that adjacent terms can be verified.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
An inverted index maps each term to the documents that contain it. Chunking long documents into passages improves vector search but loses some document-level context.

## Vector retrieval
Chunking long documents into passages improves vector search but loses some document-level context. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
A navigational index stores document summaries and tables of contents next to the passages. Evaluation uses judged queries; precision at k only looks at the first k results.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
An inverted index maps each term to the documents that contain it. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Phrase queries need positional postings so that adjacent terms can be verified. Highlighting returns the matching fragment so the reader can verify why a result was returned.

## Evaluation
Query expansion adds related terms, which can improve recall but may hurt precision. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Phrase queries need positional postings so that adjacent terms can be verified. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.

## Practical advice
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
A navigational index stores document summaries and tables of contents next to the passages. Phrase queries need positional postings so that adjacent terms can be verified.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Evaluation uses judged queries; precision at k only looks at the first k results. An inverted index maps each term to the documents that contain it.
