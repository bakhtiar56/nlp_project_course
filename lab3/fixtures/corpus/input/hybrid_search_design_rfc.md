# RFC-0042: hybrid search for the course portal

Study notes on hybrid search for the course portal.

## Motivation
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
An inverted index maps each term to the documents that contain it. Phrase queries need positional postings so that adjacent terms can be verified.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Evaluation uses judged queries; precision at k only looks at the first k results. A navigational index stores document summaries and tables of contents next to the passages.
RFC-0042 proposes running keyword and vector retrieval side by side and merging them with reciprocal rank fusion (k = 60).

## Indexing
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. An inverted index maps each term to the documents that contain it.
Evaluation uses judged queries; precision at k only looks at the first k results. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Query expansion adds related terms, which can improve recall but may hurt precision.

## Query processing
Phrase queries need positional postings so that adjacent terms can be verified. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Query expansion adds related terms, which can improve recall but may hurt precision.
Chunking long documents into passages improves vector search but loses some document-level context. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.

## Scoring
Phrase queries need positional postings so that adjacent terms can be verified. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Highlighting returns the matching fragment so the reader can verify why a result was returned. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.

## Vector retrieval
Highlighting returns the matching fragment so the reader can verify why a result was returned. A navigational index stores document summaries and tables of contents next to the passages.
Phrase queries need positional postings so that adjacent terms can be verified. Chunking long documents into passages improves vector search but loses some document-level context.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Query expansion adds related terms, which can improve recall but may hurt precision. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Evaluation uses judged queries; precision at k only looks at the first k results. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. An inverted index maps each term to the documents that contain it.

## Evaluation
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Query expansion adds related terms, which can improve recall but may hurt precision.
Evaluation uses judged queries; precision at k only looks at the first k results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. An inverted index maps each term to the documents that contain it.

## Practical advice
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
A navigational index stores document summaries and tables of contents next to the passages. Phrase queries need positional postings so that adjacent terms can be verified.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.
Highlighting returns the matching fragment so the reader can verify why a result was returned. An inverted index maps each term to the documents that contain it.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Query expansion adds related terms, which can improve recall but may hurt precision.
