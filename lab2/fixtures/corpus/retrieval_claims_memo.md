# Retrieval Claims Replication Memo

<!-- page: 1 -->

## Memo section 1: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Osprey deployment the team documented the approach in design note DN-1001-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1001-69 measured win rate on Saffron-News. The baseline reached 0.603 and the variant using learned fusion weights per query class reached 0.669 (+0.066), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1001-88 measured nDCG@10 on Saffron-News. The baseline reached 0.353 and the variant using cascades that run dense retrieval only on hard queries reached 0.293 (-0.06), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1001-59 measured added latency on Saffron-News. The baseline reached 0.904 and the variant using learned fusion weights per query class reached 0.985 (+0.081), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-631 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Memo page 1 of 48._

<!-- page: 2 -->

## Memo section 2: Learned sparse retrieval

This section examines how the learned sparse model handles document expansion with predicted terms. In the Osprey deployment the team documented the approach in design note DN-1002-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1002-36 measured index size on Tundra-Legal. The baseline reached 0.598 and the variant using pruning of low-weight expansion terms reached 0.639 (+0.041), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1002-76 measured encoding throughput on Tundra-Legal. The baseline reached 0.854 and the variant using pruning of low-weight expansion terms reached 0.905 (+0.051), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1002-93 measured nDCG@10 on Tundra-Legal. The baseline reached 0.833 and the variant using pruning of low-weight expansion terms reached 0.869 (+0.036), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-285 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Tundra-Legal was limited to long queries.

> KEY FACT K7: The replication used 7 test collections and 1,850 judged queries in total.

_Memo page 2 of 48._

<!-- page: 3 -->

## Memo section 3: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Osprey deployment the team documented the approach in design note DN-1003-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1003-74 measured p99 latency on Orchid-QA. The baseline reached 0.311 and the variant using HNSW graphs with tunable M and ef_search reached 0.269 (-0.042), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1003-75 measured recall@10 on Orchid-QA. The baseline reached 0.679 and the variant using product quantization of vectors reached 0.742 (+0.063), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1003-39 measured memory footprint on Orchid-QA. The baseline reached 0.799 and the variant using HNSW graphs with tunable M and ef_search reached 0.806 (+0.007), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-635 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-1003: whether the observed effect on p99 latency holds for enterprise collections remains untested.

_Memo page 3 of 48._

<!-- page: 4 -->

## Memo section 4: Caching

This section examines how the result cache handles time-to-live tied to index refresh. In the Kestrel deployment the team documented the approach in design note DN-1004-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1004-12 measured staleness window on Quill-Support. The baseline reached 0.717 and the variant using posting-list caches for frequent terms reached 0.786 (+0.069), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1004-90 measured memory per entry on Quill-Support. The baseline reached 0.64 and the variant using posting-list caches for frequent terms reached 0.606 (-0.034), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1004-46 measured memory per entry on Quill-Support. The baseline reached 0.432 and the variant using semantic caches keyed by embedding similarity reached 0.501 (+0.069), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-160 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-1004: whether the observed effect on hit rate holds for enterprise collections remains untested.

_Memo page 4 of 48._

<!-- page: 5 -->

## Memo section 5: Hybrid retrieval

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Kestrel deployment the team documented the approach in design note DN-1005-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1005-87 measured nDCG@10 on Tundra-Legal. The baseline reached 0.352 and the variant using learned fusion weights per query class reached 0.273 (-0.079), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1005-51 measured added latency on Tundra-Legal. The baseline reached 0.452 and the variant using linear interpolation of normalized scores reached 0.394 (-0.058), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1005-13 measured added latency on Tundra-Legal. The baseline reached 0.574 and the variant using linear interpolation of normalized scores reached 0.524 (-0.05), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-851 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-1005: whether the observed effect on win rate holds for multilingual collections remains untested.

_Memo page 5 of 48._

<!-- page: 6 -->

## Memo section 6: Learned sparse retrieval

This section examines how the learned sparse model handles document expansion with predicted terms. In the Heron deployment the team documented the approach in design note DN-1006-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1006-72 measured nDCG@10 on Orchid-QA. The baseline reached 0.433 and the variant using term weights predicted by a transformer encoder reached 0.385 (-0.048), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1006-76 measured nDCG@10 on Orchid-QA. The baseline reached 0.75 and the variant using document expansion with predicted terms reached 0.775 (+0.025), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-815 and the mitigation adopted was to cap the configuration.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-1006: whether the observed effect on index size holds for enterprise collections remains untested.

_Memo page 6 of 48._

<!-- page: 7 -->

## Memo section 7: Approximate nearest neighbour search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Osprey deployment the team documented the approach in design note DN-1007-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1007-23 measured recall@10 on Saffron-News. The baseline reached 0.477 and the variant using DiskANN-style graphs on SSD reached 0.513 (+0.036), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1007-55 measured p99 latency on Saffron-News. The baseline reached 0.811 and the variant using product quantization of vectors reached 0.79 (-0.021), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1007-84 measured recall@10 on Saffron-News. The baseline reached 0.356 and the variant using HNSW graphs with tunable M and ef_search reached 0.434 (+0.078), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-481 and the mitigation adopted was to monitor memory footprint.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Basalt-Web was inconsistent.

_Memo page 7 of 48._

<!-- page: 8 -->

## Memo section 8: Caching

This section examines how the result cache handles time-to-live tied to index refresh. In the Kestrel deployment the team documented the approach in design note DN-1008-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1008-51 measured staleness window on Orchid-QA. The baseline reached 0.302 and the variant using time-to-live tied to index refresh reached 0.322 (+0.02), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1008-90 measured staleness window on Orchid-QA. The baseline reached 0.933 and the variant using posting-list caches for frequent terms reached 1.051 (+0.118), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1008-57 measured staleness window on Orchid-QA. The baseline reached 0.906 and the variant using semantic caches keyed by embedding similarity reached 1.003 (+0.097), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-445 and the mitigation adopted was to add a regression test.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-1008: whether the observed effect on memory per entry holds for enterprise collections remains untested.

_Memo page 8 of 48._

<!-- page: 9 -->

## Memo section 9: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-1009-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1009-26 measured win rate on Basalt-Web. The baseline reached 0.916 and the variant using cascades that run dense retrieval only on hard queries reached 0.854 (-0.062), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1009-47 measured nDCG@10 on Basalt-Web. The baseline reached 0.877 and the variant using cascades that run dense retrieval only on hard queries reached 0.8 (-0.077), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-297 and the mitigation adopted was to cap the configuration.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-1009: whether the observed effect on added latency holds for code-search collections remains untested.

Dispute of H-17: our replication found that linear interpolation (alpha = 0.3) beat reciprocal rank fusion on 3 of 7 collections, so the handbook claim that RRF wins on every collection is not supported.

_Memo page 9 of 48._

<!-- page: 10 -->

## Memo section 10: Learned sparse retrieval

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Heron deployment the team documented the approach in design note DN-1010-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1010-28 measured encoding throughput on Saffron-News. The baseline reached 0.497 and the variant using inverted-index serving of neural weights reached 0.475 (-0.022), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1010-33 measured encoding throughput on Saffron-News. The baseline reached 0.571 and the variant using inverted-index serving of neural weights reached 0.514 (-0.057), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-382 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-1010: whether the observed effect on index size holds for multilingual collections remains untested.

_Memo page 10 of 48._

<!-- page: 11 -->

## Memo section 11: Approximate nearest neighbour search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-1011-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1011-55 measured p99 latency on Orchid-QA. The baseline reached 0.455 and the variant using DiskANN-style graphs on SSD reached 0.382 (-0.073), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1011-67 measured p99 latency on Orchid-QA. The baseline reached 0.634 and the variant using HNSW graphs with tunable M and ef_search reached 0.579 (-0.055), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1011-13 measured p99 latency on Orchid-QA. The baseline reached 0.809 and the variant using product quantization of vectors reached 0.922 (+0.113), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-281 and the mitigation adopted was to add a regression test.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-1011: whether the observed effect on p99 latency holds for code-search collections remains untested.

_Memo page 11 of 48._

<!-- page: 12 -->

## Memo section 12: Caching

This section examines how the result cache handles time-to-live tied to index refresh. In the Osprey deployment the team documented the approach in design note DN-1012-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1012-13 measured hit rate on Quill-Support. The baseline reached 0.49 and the variant using semantic caches keyed by embedding similarity reached 0.451 (-0.039), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1012-83 measured memory per entry on Quill-Support. The baseline reached 0.414 and the variant using result caches keyed by normalized query reached 0.461 (+0.047), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-128 and the mitigation adopted was to cap the configuration.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Memo page 12 of 48._

<!-- page: 13 -->

## Memo section 13: Hybrid retrieval

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-1013-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1013-92 measured nDCG@10 on Saffron-News. The baseline reached 0.524 and the variant using learned fusion weights per query class reached 0.526 (+0.002), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1013-92 measured added latency on Saffron-News. The baseline reached 0.465 and the variant using learned fusion weights per query class reached 0.513 (+0.048), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-818 and the mitigation adopted was to cap the configuration.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Harbor-Code was small.

_Memo page 13 of 48._

<!-- page: 14 -->

## Memo section 14: Learned sparse retrieval

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Osprey deployment the team documented the approach in design note DN-1014-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1014-86 measured nDCG@10 on Basalt-Web. The baseline reached 0.386 and the variant using inverted-index serving of neural weights reached 0.339 (-0.047), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1014-31 measured index size on Basalt-Web. The baseline reached 0.824 and the variant using term weights predicted by a transformer encoder reached 0.822 (-0.002), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-689 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Orchid-QA was small.

Open question Q-1014: whether the observed effect on index size holds for enterprise collections remains untested.

_Memo page 14 of 48._

<!-- page: 15 -->

## Memo section 15: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Heron deployment the team documented the approach in design note DN-1015-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1015-38 measured recall@10 on Lumen-40M. The baseline reached 0.335 and the variant using product quantization of vectors reached 0.385 (+0.05), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1015-22 measured recall@10 on Lumen-40M. The baseline reached 0.742 and the variant using HNSW graphs with tunable M and ef_search reached 0.793 (+0.051), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-504 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Memo page 15 of 48._

<!-- page: 16 -->

## Memo section 16: Caching

This section examines how the result cache handles posting-list caches for frequent terms. In the Heron deployment the team documented the approach in design note DN-1016-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1016-74 measured staleness window on Basalt-Web. The baseline reached 0.749 and the variant using result caches keyed by normalized query reached 0.816 (+0.067), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1016-85 measured staleness window on Basalt-Web. The baseline reached 0.382 and the variant using time-to-live tied to index refresh reached 0.397 (+0.015), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1016-20 measured staleness window on Basalt-Web. The baseline reached 0.573 and the variant using posting-list caches for frequent terms reached 0.502 (-0.071), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-626 and the mitigation adopted was to cap the configuration.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-1016: whether the observed effect on hit rate holds for multilingual collections remains untested.

_Memo page 16 of 48._

<!-- page: 17 -->

## Memo section 17: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Kestrel deployment the team documented the approach in design note DN-1017-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1017-93 measured nDCG@10 on Quill-Support. The baseline reached 0.787 and the variant using learned fusion weights per query class reached 0.862 (+0.075), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1017-61 measured nDCG@10 on Quill-Support. The baseline reached 0.512 and the variant using linear interpolation of normalized scores reached 0.529 (+0.017), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-283 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Basalt-Web was small.

_Memo page 17 of 48._

<!-- page: 18 -->

## Memo section 18: Learned sparse retrieval

This section examines how the learned sparse model handles document expansion with predicted terms. In the Marten deployment the team documented the approach in design note DN-1018-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1018-53 measured encoding throughput on Saffron-News. The baseline reached 0.42 and the variant using pruning of low-weight expansion terms reached 0.429 (+0.009), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1018-10 measured index size on Saffron-News. The baseline reached 0.355 and the variant using term weights predicted by a transformer encoder reached 0.4 (+0.045), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1018-28 measured nDCG@10 on Saffron-News. The baseline reached 0.811 and the variant using pruning of low-weight expansion terms reached 0.796 (-0.015), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-675 and the mitigation adopted was to cap the configuration.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-1018: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Memo page 18 of 48._

<!-- page: 19 -->

## Memo section 19: Approximate nearest neighbour search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-1019-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1019-79 measured memory footprint on Orchid-QA. The baseline reached 0.483 and the variant using IVF partitioning with probe counts reached 0.473 (-0.01), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1019-76 measured memory footprint on Orchid-QA. The baseline reached 0.531 and the variant using DiskANN-style graphs on SSD reached 0.629 (+0.098), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-401 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-1019: whether the observed effect on memory footprint holds for low-traffic collections remains untested.

_Memo page 19 of 48._

<!-- page: 20 -->

## Memo section 20: Caching

This section examines how the result cache handles posting-list caches for frequent terms. In the Marten deployment the team documented the approach in design note DN-1020-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1020-84 measured memory per entry on Basalt-Web. The baseline reached 0.779 and the variant using semantic caches keyed by embedding similarity reached 0.854 (+0.075), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1020-13 measured memory per entry on Basalt-Web. The baseline reached 0.433 and the variant using semantic caches keyed by embedding similarity reached 0.383 (-0.05), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-686 and the mitigation adopted was to cap the configuration.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Lumen-40M was small.

_Memo page 20 of 48._

<!-- page: 21 -->

## Memo section 21: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Heron deployment the team documented the approach in design note DN-1021-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1021-46 measured win rate on Harbor-Code. The baseline reached 0.927 and the variant using cascades that run dense retrieval only on hard queries reached 1.01 (+0.083), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1021-91 measured nDCG@10 on Harbor-Code. The baseline reached 0.481 and the variant using learned fusion weights per query class reached 0.46 (-0.021), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-691 and the mitigation adopted was to monitor win rate.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Lumen-40M was small.

Dispute of H-29: on Tundra-Legal, adding query-time expansion to the learned sparse model improved nDCG@10 from 0.412 to 0.447, contradicting the claim that no query-time expansion is needed.

_Memo page 21 of 48._

<!-- page: 22 -->

## Memo section 22: Learned sparse retrieval

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Osprey deployment the team documented the approach in design note DN-1022-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1022-19 measured nDCG@10 on Quill-Support. The baseline reached 0.745 and the variant using pruning of low-weight expansion terms reached 0.72 (-0.025), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1022-35 measured encoding throughput on Quill-Support. The baseline reached 0.773 and the variant using term weights predicted by a transformer encoder reached 0.859 (+0.086), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-761 and the mitigation adopted was to cap the configuration.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-1022: whether the observed effect on encoding throughput holds for enterprise collections remains untested.

_Memo page 22 of 48._

<!-- page: 23 -->

## Memo section 23: Approximate nearest neighbour search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-1023-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1023-69 measured p99 latency on Lumen-40M. The baseline reached 0.796 and the variant using HNSW graphs with tunable M and ef_search reached 0.841 (+0.045), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1023-54 measured p99 latency on Lumen-40M. The baseline reached 0.65 and the variant using DiskANN-style graphs on SSD reached 0.673 (+0.023), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-642 and the mitigation adopted was to monitor memory footprint.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Memo page 23 of 48._

<!-- page: 24 -->

## Memo section 24: Caching

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-1024-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1024-33 measured staleness window on Quill-Support. The baseline reached 0.562 and the variant using result caches keyed by normalized query reached 0.597 (+0.035), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1024-47 measured hit rate on Quill-Support. The baseline reached 0.795 and the variant using result caches keyed by normalized query reached 0.897 (+0.102), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1024-16 measured hit rate on Quill-Support. The baseline reached 0.707 and the variant using posting-list caches for frequent terms reached 0.679 (-0.028), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-673 and the mitigation adopted was to monitor memory per entry.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-1024: whether the observed effect on memory per entry holds for code-search collections remains untested.

_Memo page 24 of 48._

<!-- page: 25 -->

## Memo section 25: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Heron deployment the team documented the approach in design note DN-1025-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1025-47 measured added latency on Quill-Support. The baseline reached 0.628 and the variant using cascades that run dense retrieval only on hard queries reached 0.558 (-0.07), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1025-63 measured win rate on Quill-Support. The baseline reached 0.447 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.492 (+0.045), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1025-44 measured win rate on Quill-Support. The baseline reached 0.672 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.705 (+0.033), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-433 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-1025: whether the observed effect on added latency holds for enterprise collections remains untested.

_Memo page 25 of 48._

<!-- page: 26 -->

## Memo section 26: Learned sparse retrieval

This section examines how the learned sparse model handles document expansion with predicted terms. In the Heron deployment the team documented the approach in design note DN-1026-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1026-26 measured encoding throughput on Orchid-QA. The baseline reached 0.427 and the variant using inverted-index serving of neural weights reached 0.372 (-0.055), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1026-31 measured index size on Orchid-QA. The baseline reached 0.638 and the variant using term weights predicted by a transformer encoder reached 0.606 (-0.032), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-347 and the mitigation adopted was to cap the configuration.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Memo page 26 of 48._

<!-- page: 27 -->

## Memo section 27: Approximate nearest neighbour search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Osprey deployment the team documented the approach in design note DN-1027-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1027-55 measured p99 latency on Quill-Support. The baseline reached 0.809 and the variant using DiskANN-style graphs on SSD reached 0.785 (-0.024), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1027-14 measured recall@10 on Quill-Support. The baseline reached 0.94 and the variant using product quantization of vectors reached 0.897 (-0.043), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1027-89 measured memory footprint on Quill-Support. The baseline reached 0.686 and the variant using DiskANN-style graphs on SSD reached 0.667 (-0.019), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-872 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-1027: whether the observed effect on recall@10 holds for multilingual collections remains untested.

_Memo page 27 of 48._

<!-- page: 28 -->

## Memo section 28: Caching

This section examines how the result cache handles posting-list caches for frequent terms. In the Heron deployment the team documented the approach in design note DN-1028-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1028-94 measured memory per entry on Quill-Support. The baseline reached 0.354 and the variant using semantic caches keyed by embedding similarity reached 0.309 (-0.045), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1028-28 measured hit rate on Quill-Support. The baseline reached 0.372 and the variant using semantic caches keyed by embedding similarity reached 0.306 (-0.066), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1028-48 measured hit rate on Quill-Support. The baseline reached 0.863 and the variant using result caches keyed by normalized query reached 0.961 (+0.098), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-503 and the mitigation adopted was to add a regression test.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-1028: whether the observed effect on staleness window holds for enterprise collections remains untested.

_Memo page 28 of 48._

<!-- page: 29 -->

## Memo section 29: Hybrid retrieval

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Osprey deployment the team documented the approach in design note DN-1029-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1029-78 measured win rate on Lumen-40M. The baseline reached 0.394 and the variant using linear interpolation of normalized scores reached 0.345 (-0.049), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1029-50 measured win rate on Lumen-40M. The baseline reached 0.358 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.419 (+0.061), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-563 and the mitigation adopted was to monitor win rate.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-1029: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Memo page 29 of 48._

<!-- page: 30 -->

## Memo section 30: Learned sparse retrieval

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Heron deployment the team documented the approach in design note DN-1030-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1030-53 measured nDCG@10 on Harbor-Code. The baseline reached 0.934 and the variant using document expansion with predicted terms reached 0.987 (+0.053), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1030-87 measured nDCG@10 on Harbor-Code. The baseline reached 0.777 and the variant using pruning of low-weight expansion terms reached 0.794 (+0.017), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-955 and the mitigation adopted was to cap the configuration.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-1030: whether the observed effect on index size holds for multilingual collections remains untested.

_Memo page 30 of 48._

<!-- page: 31 -->

## Memo section 31: Approximate nearest neighbour search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-1031-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1031-25 measured recall@10 on Saffron-News. The baseline reached 0.826 and the variant using product quantization of vectors reached 0.88 (+0.054), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1031-87 measured p99 latency on Saffron-News. The baseline reached 0.894 and the variant using HNSW graphs with tunable M and ef_search reached 0.892 (-0.002), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1031-90 measured recall@10 on Saffron-News. The baseline reached 0.643 and the variant using IVF partitioning with probe counts reached 0.712 (+0.069), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-772 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Memo page 31 of 48._

<!-- page: 32 -->

## Memo section 32: Caching

This section examines how the result cache handles time-to-live tied to index refresh. In the Osprey deployment the team documented the approach in design note DN-1032-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1032-32 measured staleness window on Quill-Support. The baseline reached 0.829 and the variant using result caches keyed by normalized query reached 0.809 (-0.02), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1032-27 measured hit rate on Quill-Support. The baseline reached 0.649 and the variant using semantic caches keyed by embedding similarity reached 0.702 (+0.053), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-429 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Memo page 32 of 48._

<!-- page: 33 -->

## Memo section 33: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Heron deployment the team documented the approach in design note DN-1033-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1033-91 measured added latency on Tundra-Legal. The baseline reached 0.789 and the variant using learned fusion weights per query class reached 0.837 (+0.048), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1033-61 measured win rate on Tundra-Legal. The baseline reached 0.481 and the variant using linear interpolation of normalized scores reached 0.515 (+0.034), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-495 and the mitigation adopted was to monitor win rate.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-1033: whether the observed effect on win rate holds for enterprise collections remains untested.

Dispute of H-41: doubling M from 16 to 32 increased measured index memory by 38 percent, not 100 percent; neighbour lists are only part of the footprint.

_Memo page 33 of 48._

<!-- page: 34 -->

## Memo section 34: Learned sparse retrieval

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Marten deployment the team documented the approach in design note DN-1034-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1034-68 measured nDCG@10 on Tundra-Legal. The baseline reached 0.574 and the variant using pruning of low-weight expansion terms reached 0.597 (+0.023), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1034-65 measured nDCG@10 on Tundra-Legal. The baseline reached 0.702 and the variant using term weights predicted by a transformer encoder reached 0.705 (+0.003), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1034-32 measured encoding throughput on Tundra-Legal. The baseline reached 0.761 and the variant using document expansion with predicted terms reached 0.849 (+0.088), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-884 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Quill-Support was small.

_Memo page 34 of 48._

<!-- page: 35 -->

## Memo section 35: Approximate nearest neighbour search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-1035-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1035-75 measured memory footprint on Saffron-News. The baseline reached 0.455 and the variant using IVF partitioning with probe counts reached 0.535 (+0.08), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1035-45 measured p99 latency on Saffron-News. The baseline reached 0.416 and the variant using DiskANN-style graphs on SSD reached 0.434 (+0.018), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-406 and the mitigation adopted was to cap the configuration.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Orchid-QA was small.

Open question Q-1035: whether the observed effect on p99 latency holds for code-search collections remains untested.

_Memo page 35 of 48._

<!-- page: 36 -->

## Memo section 36: Caching

This section examines how the result cache handles posting-list caches for frequent terms. In the Marten deployment the team documented the approach in design note DN-1036-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1036-83 measured staleness window on Lumen-40M. The baseline reached 0.322 and the variant using result caches keyed by normalized query reached 0.361 (+0.039), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1036-40 measured hit rate on Lumen-40M. The baseline reached 0.91 and the variant using result caches keyed by normalized query reached 0.851 (-0.059), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1036-59 measured memory per entry on Lumen-40M. The baseline reached 0.94 and the variant using result caches keyed by normalized query reached 0.937 (-0.003), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-813 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-1036: whether the observed effect on hit rate holds for code-search collections remains untested.

_Memo page 36 of 48._

<!-- page: 37 -->

## Memo section 37: Hybrid retrieval

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Osprey deployment the team documented the approach in design note DN-1037-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1037-87 measured win rate on Harbor-Code. The baseline reached 0.315 and the variant using learned fusion weights per query class reached 0.282 (-0.033), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1037-47 measured nDCG@10 on Harbor-Code. The baseline reached 0.338 and the variant using cascades that run dense retrieval only on hard queries reached 0.348 (+0.01), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-477 and the mitigation adopted was to add a regression test.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Saffron-News was small.

Open question Q-1037: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Memo page 37 of 48._

<!-- page: 38 -->

## Memo section 38: Learned sparse retrieval

This section examines how the learned sparse model handles document expansion with predicted terms. In the Marten deployment the team documented the approach in design note DN-1038-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1038-41 measured nDCG@10 on Orchid-QA. The baseline reached 0.439 and the variant using pruning of low-weight expansion terms reached 0.552 (+0.113), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1038-60 measured encoding throughput on Orchid-QA. The baseline reached 0.593 and the variant using pruning of low-weight expansion terms reached 0.63 (+0.037), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-356 and the mitigation adopted was to cap the configuration.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Memo page 38 of 48._

<!-- page: 39 -->

## Memo section 39: Approximate nearest neighbour search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-1039-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1039-60 measured p99 latency on Orchid-QA. The baseline reached 0.639 and the variant using IVF partitioning with probe counts reached 0.626 (-0.013), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1039-96 measured recall@10 on Orchid-QA. The baseline reached 0.461 and the variant using DiskANN-style graphs on SSD reached 0.539 (+0.078), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-441 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-1039: whether the observed effect on memory footprint holds for low-traffic collections remains untested.

_Memo page 39 of 48._

<!-- page: 40 -->

## Memo section 40: Caching

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-1040-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1040-60 measured hit rate on Lumen-40M. The baseline reached 0.761 and the variant using semantic caches keyed by embedding similarity reached 0.717 (-0.044), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1040-89 measured memory per entry on Lumen-40M. The baseline reached 0.507 and the variant using semantic caches keyed by embedding similarity reached 0.474 (-0.033), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1040-96 measured hit rate on Lumen-40M. The baseline reached 0.678 and the variant using posting-list caches for frequent terms reached 0.708 (+0.03), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-386 and the mitigation adopted was to add a regression test.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Saffron-News was small.

Open question Q-1040: whether the observed effect on hit rate holds for low-traffic collections remains untested.

Dispute of H-52: with a 0.92 similarity threshold the semantic cache returned an answer to a different question in 2.1 percent of sampled hits.

_Memo page 40 of 48._

<!-- page: 41 -->

## Memo section 41: Hybrid retrieval

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Marten deployment the team documented the approach in design note DN-1041-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1041-79 measured win rate on Quill-Support. The baseline reached 0.674 and the variant using cascades that run dense retrieval only on hard queries reached 0.731 (+0.057), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1041-91 measured nDCG@10 on Quill-Support. The baseline reached 0.448 and the variant using learned fusion weights per query class reached 0.391 (-0.057), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1041-89 measured added latency on Quill-Support. The baseline reached 0.927 and the variant using linear interpolation of normalized scores reached 0.855 (-0.072), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-292 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-1041: whether the observed effect on win rate holds for code-search collections remains untested.

_Memo page 41 of 48._

<!-- page: 42 -->

## Memo section 42: Learned sparse retrieval

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Osprey deployment the team documented the approach in design note DN-1042-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1042-12 measured nDCG@10 on Tundra-Legal. The baseline reached 0.897 and the variant using inverted-index serving of neural weights reached 0.922 (+0.025), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1042-79 measured nDCG@10 on Tundra-Legal. The baseline reached 0.355 and the variant using pruning of low-weight expansion terms reached 0.371 (+0.016), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-121 and the mitigation adopted was to add a regression test.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-1042: whether the observed effect on index size holds for low-traffic collections remains untested.

_Memo page 42 of 48._

<!-- page: 43 -->

## Memo section 43: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Osprey deployment the team documented the approach in design note DN-1043-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1043-79 measured memory footprint on Basalt-Web. The baseline reached 0.444 and the variant using IVF partitioning with probe counts reached 0.5 (+0.056), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1043-85 measured recall@10 on Basalt-Web. The baseline reached 0.768 and the variant using IVF partitioning with probe counts reached 0.866 (+0.098), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1043-18 measured p99 latency on Basalt-Web. The baseline reached 0.538 and the variant using HNSW graphs with tunable M and ef_search reached 0.618 (+0.08), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-551 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Saffron-News was limited to long queries.

_Memo page 43 of 48._

<!-- page: 44 -->

## Memo section 44: Caching

This section examines how the result cache handles posting-list caches for frequent terms. In the Kestrel deployment the team documented the approach in design note DN-1044-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1044-91 measured memory per entry on Tundra-Legal. The baseline reached 0.809 and the variant using result caches keyed by normalized query reached 0.925 (+0.116), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1044-50 measured staleness window on Tundra-Legal. The baseline reached 0.481 and the variant using posting-list caches for frequent terms reached 0.502 (+0.021), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1044-72 measured staleness window on Tundra-Legal. The baseline reached 0.38 and the variant using semantic caches keyed by embedding similarity reached 0.406 (+0.026), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-814 and the mitigation adopted was to add a regression test.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Saffron-News was inconsistent.

_Memo page 44 of 48._

<!-- page: 45 -->

## Memo section 45: Hybrid retrieval

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Kestrel deployment the team documented the approach in design note DN-1045-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-1045-11 measured win rate on Orchid-QA. The baseline reached 0.597 and the variant using linear interpolation of normalized scores reached 0.56 (-0.037), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1045-57 measured win rate on Orchid-QA. The baseline reached 0.636 and the variant using learned fusion weights per query class reached 0.665 (+0.029), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-749 and the mitigation adopted was to add a regression test.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-1045: whether the observed effect on nDCG@10 holds for multilingual collections remains untested.

_Memo page 45 of 48._

<!-- page: 46 -->

## Memo section 46: Learned sparse retrieval

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Marten deployment the team documented the approach in design note DN-1046-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-1046-62 measured encoding throughput on Tundra-Legal. The baseline reached 0.796 and the variant using inverted-index serving of neural weights reached 0.761 (-0.035), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1046-11 measured nDCG@10 on Tundra-Legal. The baseline reached 0.43 and the variant using term weights predicted by a transformer encoder reached 0.404 (-0.026), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1046-79 measured index size on Tundra-Legal. The baseline reached 0.566 and the variant using inverted-index serving of neural weights reached 0.6 (+0.034), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-475 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Saffron-News was inconsistent.

_Memo page 46 of 48._

<!-- page: 47 -->

## Memo section 47: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Kestrel deployment the team documented the approach in design note DN-1047-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-1047-32 measured memory footprint on Tundra-Legal. The baseline reached 0.837 and the variant using HNSW graphs with tunable M and ef_search reached 0.782 (-0.055), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1047-83 measured recall@10 on Tundra-Legal. The baseline reached 0.659 and the variant using product quantization of vectors reached 0.586 (-0.073), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1047-34 measured p99 latency on Tundra-Legal. The baseline reached 0.551 and the variant using product quantization of vectors reached 0.566 (+0.015), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-402 and the mitigation adopted was to add a regression test.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Saffron-News was small.

_Memo page 47 of 48._

<!-- page: 48 -->

## Memo section 48: Caching

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Kestrel deployment the team documented the approach in design note DN-1048-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-1048-65 measured memory per entry on Saffron-News. The baseline reached 0.459 and the variant using posting-list caches for frequent terms reached 0.495 (+0.036), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1048-40 measured memory per entry on Saffron-News. The baseline reached 0.774 and the variant using posting-list caches for frequent terms reached 0.887 (+0.113), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1048-46 measured hit rate on Saffron-News. The baseline reached 0.647 and the variant using posting-list caches for frequent terms reached 0.606 (-0.041), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-655 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Lumen-40M was inconsistent.

_Memo page 48 of 48._
