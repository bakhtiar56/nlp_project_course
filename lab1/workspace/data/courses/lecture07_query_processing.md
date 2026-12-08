# NLP & IR Course - Lecture 7: Query processing

## Query parsing
User queries are tokenized and normalized with the same analyzer as the index,
otherwise terms will not match the dictionary.

## Query expansion
- Synonym lists ("index" -> "catalog", "inverted file")
- Pseudo-relevance feedback: add top terms from the first k results

## Spelling correction
Edit distance against the dictionary; prefer corrections with high document frequency.

## Phrase and proximity queries
Use positional postings; a slop parameter allows small gaps between terms.
