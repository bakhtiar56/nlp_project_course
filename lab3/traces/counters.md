### Corpus levels

| level | records | where |
|---|---|---|
| L0 documents | 48 (folders: {'checkpointing': 6, 'distributed': 5, 'instructions': 1, 'meetings': 5, 'ml': 5, 'projects': 5, 'search': 13, 'storage': 7, 'unsorted': 1}) | levels/l0.json, ES `lab3-l0` = 48 |
| L1 records | 47 (317 sections) | levels/l1/*.json, ES lab3-l1 = 47 |
| L2 fragments | 341 | levels/l2/*.jsonl, ES lab3-l2 = 341 |

### Tasks

| task | kind | parent | status | runs | model calls | tool calls | tokens (in+out) | compactions | search rounds | evidence | embed calls |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ingest-initial | ingest | - | completed | 4 | 75 | 266 | 1,639,635 | 7 | 0 | 0 | 0 |
| ingest-new-files | ingest | - | completed | 1 | 11 | 30 | 146,961 | 0 | 0 | 0 | 0 |
| main | main | - | idle | 18 | 182 | 457 | 3,102,011 | 10 | 36 | 0 | 7 |
| main-deep01 | deep | main | completed | 2 | 30 | 140 | 568,693 | 4 | 2 | 46 | 1 |
| main-deep02 | deep | main | completed | 1 | 11 | 49 | 187,144 | 1 | 3 | 16 | 0 |
| main-exha03 | exhaustive | main | completed | 2 | 28 | 88 | 475,834 | 3 | 0 | 57 | 0 |
| main-exha04 | exhaustive | main | completed | 1 | 18 | 33 | 268,797 | 2 | 0 | 17 | 0 |

### Search method x level (from traces)

| agent | method | level | mode | calls |
|---|---|---|---|---|
| deep | fulltext | L1 | ranked | 1 |
| deep | fulltext | L2 | ranked | 2 |
| deep | grep | L2 | all-in-order | 1 |
| deep | vector | L1 | top-20 nearest (cosine) | 1 |
| main | fulltext | L1 | ranked | 1 |
| main | fulltext | L2 | ranked | 16 |
| main | grep | L1 | all-in-order | 2 |
| main | grep | L2 | all-in-order | 10 |
| main | vector | L1 | top-8 nearest (cosine) | 1 |
| main | vector | L2 | top-10 nearest (cosine) | 1 |
| main | vector | L2 | top-8 nearest (cosine) | 5 |

### Exhaustive coverage

| task | status | fragments visited/total | documents complete | findings | traversals (pages) |
|---|---|---|---|---|---|
| main-exha03 | completed | 87/87 | 7/7 | 57 | - |
| main-exha04 | completed | 87/87 | 7/7 | 17 | - |
