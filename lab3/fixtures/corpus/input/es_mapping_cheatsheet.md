# Elasticsearch mapping cheat sheet

Study notes on elasticsearch mapping cheat sheet.

## Motivation
An inverted index maps each term to the documents that contain it. Query expansion adds related terms, which can improve recall but may hurt precision.
Highlighting returns the matching fragment so the reader can verify why a result was returned. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Evaluation uses judged queries; precision at k only looks at the first k results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Chunking long documents into passages improves vector search but loses some document-level context.

## Indexing
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Phrase queries need positional postings so that adjacent terms can be verified. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Highlighting returns the matching fragment so the reader can verify why a result was returned. Chunking long documents into passages improves vector search but loses some document-level context.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. A navigational index stores document summaries and tables of contents next to the passages.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. An inverted index maps each term to the documents that contain it.

## Query processing
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. An inverted index maps each term to the documents that contain it.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Chunking long documents into passages improves vector search but loses some document-level context.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
A navigational index stores document summaries and tables of contents next to the passages. Query expansion adds related terms, which can improve recall but may hurt precision.

## Scoring
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. Chunking long documents into passages improves vector search but loses some document-level context.
Highlighting returns the matching fragment so the reader can verify why a result was returned. An inverted index maps each term to the documents that contain it.
Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings. Phrase queries need positional postings so that adjacent terms can be verified.
Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion. A navigational index stores document summaries and tables of contents next to the passages.
BM25 scores a document by term frequency, inverse document frequency and a length normalization factor. Evaluation uses judged queries; precision at k only looks at the first k results.

## Vector retrieval
Chunking long documents into passages improves vector search but loses some document-level context. Phrase queries need positional postings so that adjacent terms can be verified.
Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency. Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.
Analyzers lowercase, tokenize and optionally stem terms before they are written to the index. BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. An inverted index maps each term to the documents that contain it.
Evaluation uses judged queries; precision at k only looks at the first k results. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Query expansion adds related terms, which can improve recall but may hurt precision. Highlighting returns the matching fragment so the reader can verify why a result was returned.

## Evaluation
An inverted index maps each term to the documents that contain it. Highlighting returns the matching fragment so the reader can verify why a result was returned.
Evaluation uses judged queries; precision at k only looks at the first k results. Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.
Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
Phrase queries need positional postings so that adjacent terms can be verified. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Chunking long documents into passages improves vector search but loses some document-level context. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.

## Practical advice
An inverted index maps each term to the documents that contain it. Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.
Pagination with a stable sort and a search-after cursor avoids skipping or repeating results. Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.
A navigational index stores document summaries and tables of contents next to the passages. Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.
Use a keyword sub-field for identifiers such as error codes; analysed text fields split them into tokens.
