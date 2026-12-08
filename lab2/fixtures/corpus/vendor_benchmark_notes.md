# Vendor Benchmark Notes: managed vector search offerings

<!-- page: 1 -->

## Notes 1: Approximate nearest neighbour search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-2001-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2001-63 measured memory footprint on Tundra-Legal. The baseline reached 0.303 and the variant using product quantization of vectors reached 0.334 (+0.031), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2001-40 measured p99 latency on Tundra-Legal. The baseline reached 0.377 and the variant using DiskANN-style graphs on SSD reached 0.473 (+0.096), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2001-70 measured p99 latency on Tundra-Legal. The baseline reached 0.699 and the variant using DiskANN-style graphs on SSD reached 0.814 (+0.115), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-193 and the mitigation adopted was to add a regression test.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-2001: whether the observed effect on p99 latency holds for multilingual collections remains untested.

_Notes page 1 of 24._

<!-- page: 2 -->

## Notes 2: Hybrid retrieval

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-2002-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2002-80 measured added latency on Tundra-Legal. The baseline reached 0.893 and the variant using linear interpolation of normalized scores reached 0.873 (-0.02), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2002-37 measured nDCG@10 on Tundra-Legal. The baseline reached 0.415 and the variant using linear interpolation of normalized scores reached 0.511 (+0.096), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2002-55 measured nDCG@10 on Tundra-Legal. The baseline reached 0.849 and the variant using cascades that run dense retrieval only on hard queries reached 0.969 (+0.12), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-517 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-2002: whether the observed effect on win rate holds for enterprise collections remains untested.

_Notes page 2 of 24._

<!-- page: 3 -->

## Notes 3: Operations and cost

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Kestrel deployment the team documented the approach in design note DN-2003-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2003-26 measured utilization on Harbor-Code. The baseline reached 0.414 and the variant using snapshot and restore drills reached 0.516 (+0.102), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2003-21 measured cost per thousand queries on Harbor-Code. The baseline reached 0.324 and the variant using capacity planning from query growth reached 0.273 (-0.051), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2003-72 measured cost per thousand queries on Harbor-Code. The baseline reached 0.87 and the variant using snapshot and restore drills reached 0.984 (+0.114), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-983 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Harbor-Code was small.

Open question Q-2003: whether the observed effect on utilization holds for code-search collections remains untested.

_Notes page 3 of 24._

<!-- page: 4 -->

## Notes 4: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Kestrel deployment the team documented the approach in design note DN-2004-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2004-52 measured memory footprint on Tundra-Legal. The baseline reached 0.821 and the variant using IVF partitioning with probe counts reached 0.807 (-0.014), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2004-38 measured recall@10 on Tundra-Legal. The baseline reached 0.839 and the variant using IVF partitioning with probe counts reached 0.761 (-0.078), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-164 and the mitigation adopted was to cap the configuration.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-2004: whether the observed effect on memory footprint holds for code-search collections remains untested.

_Notes page 4 of 24._

<!-- page: 5 -->

## Notes 5: Hybrid retrieval

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Osprey deployment the team documented the approach in design note DN-2005-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2005-25 measured win rate on Basalt-Web. The baseline reached 0.578 and the variant using cascades that run dense retrieval only on hard queries reached 0.508 (-0.07), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2005-11 measured win rate on Basalt-Web. The baseline reached 0.749 and the variant using linear interpolation of normalized scores reached 0.866 (+0.117), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-976 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Quill-Support was limited to long queries.

Vendor claim V-3: p99 query latency is 12 ms at 10 million vectors. Our own load test on the same tier measured a p99 of 31 ms, so the vendor figure is disputed.

_Notes page 5 of 24._

<!-- page: 6 -->

## Notes 6: Operations and cost

This section examines how the operations runbook handles capacity planning from query growth. In the Kestrel deployment the team documented the approach in design note DN-2006-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2006-98 measured utilization on Orchid-QA. The baseline reached 0.803 and the variant using capacity planning from query growth reached 0.854 (+0.051), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2006-37 measured utilization on Orchid-QA. The baseline reached 0.658 and the variant using autoscaling of stateless query nodes reached 0.681 (+0.023), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-591 and the mitigation adopted was to monitor utilization.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Lumen-40M was small.

Open question Q-2006: whether the observed effect on restore time holds for code-search collections remains untested.

_Notes page 6 of 24._

<!-- page: 7 -->

## Notes 7: Approximate nearest neighbour search

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Heron deployment the team documented the approach in design note DN-2007-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2007-55 measured memory footprint on Quill-Support. The baseline reached 0.6 and the variant using IVF partitioning with probe counts reached 0.542 (-0.058), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2007-70 measured memory footprint on Quill-Support. The baseline reached 0.342 and the variant using IVF partitioning with probe counts reached 0.451 (+0.109), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2007-91 measured p99 latency on Quill-Support. The baseline reached 0.565 and the variant using product quantization of vectors reached 0.662 (+0.097), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-352 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Saffron-News was limited to long queries.

_Notes page 7 of 24._

<!-- page: 8 -->

## Notes 8: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-2008-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2008-84 measured nDCG@10 on Basalt-Web. The baseline reached 0.522 and the variant using learned fusion weights per query class reached 0.535 (+0.013), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2008-62 measured nDCG@10 on Basalt-Web. The baseline reached 0.427 and the variant using linear interpolation of normalized scores reached 0.369 (-0.058), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2008-97 measured win rate on Basalt-Web. The baseline reached 0.56 and the variant using linear interpolation of normalized scores reached 0.588 (+0.028), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-967 and the mitigation adopted was to add a regression test.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-2008: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Notes page 8 of 24._

<!-- page: 9 -->

## Notes 9: Operations and cost

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Heron deployment the team documented the approach in design note DN-2009-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2009-81 measured cost per thousand queries on Harbor-Code. The baseline reached 0.652 and the variant using capacity planning from query growth reached 0.72 (+0.068), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2009-37 measured cost per thousand queries on Harbor-Code. The baseline reached 0.541 and the variant using cost attribution per tenant reached 0.642 (+0.101), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-323 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Quill-Support was small.

_Notes page 9 of 24._

<!-- page: 10 -->

## Notes 10: Approximate nearest neighbour search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-2010-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2010-81 measured recall@10 on Quill-Support. The baseline reached 0.404 and the variant using IVF partitioning with probe counts reached 0.393 (-0.011), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2010-52 measured memory footprint on Quill-Support. The baseline reached 0.906 and the variant using DiskANN-style graphs on SSD reached 0.902 (-0.004), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2010-13 measured memory footprint on Quill-Support. The baseline reached 0.436 and the variant using IVF partitioning with probe counts reached 0.362 (-0.074), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-240 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Lumen-40M was inconsistent.

_Notes page 10 of 24._

<!-- page: 11 -->

## Notes 11: Hybrid retrieval

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Marten deployment the team documented the approach in design note DN-2011-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2011-35 measured win rate on Tundra-Legal. The baseline reached 0.348 and the variant using learned fusion weights per query class reached 0.362 (+0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2011-51 measured nDCG@10 on Tundra-Legal. The baseline reached 0.656 and the variant using learned fusion weights per query class reached 0.687 (+0.031), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-467 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Harbor-Code was small.

Open question Q-2011: whether the observed effect on added latency holds for low-traffic collections remains untested.

_Notes page 11 of 24._

<!-- page: 12 -->

## Notes 12: Operations and cost

This section examines how the operations runbook handles capacity planning from query growth. In the Heron deployment the team documented the approach in design note DN-2012-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2012-64 measured utilization on Lumen-40M. The baseline reached 0.825 and the variant using autoscaling of stateless query nodes reached 0.858 (+0.033), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2012-27 measured cost per thousand queries on Lumen-40M. The baseline reached 0.932 and the variant using cost attribution per tenant reached 0.911 (-0.021), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-899 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Notes page 12 of 24._

<!-- page: 13 -->

## Notes 13: Approximate nearest neighbour search

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Osprey deployment the team documented the approach in design note DN-2013-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2013-45 measured recall@10 on Tundra-Legal. The baseline reached 0.464 and the variant using IVF partitioning with probe counts reached 0.46 (-0.004), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2013-75 measured p99 latency on Tundra-Legal. The baseline reached 0.843 and the variant using IVF partitioning with probe counts reached 0.88 (+0.037), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2013-95 measured p99 latency on Tundra-Legal. The baseline reached 0.8 and the variant using IVF partitioning with probe counts reached 0.737 (-0.063), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-134 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Lumen-40M was small.

Open question Q-2013: whether the observed effect on memory footprint holds for code-search collections remains untested.

_Notes page 13 of 24._

<!-- page: 14 -->

## Notes 14: Hybrid retrieval

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Heron deployment the team documented the approach in design note DN-2014-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2014-58 measured added latency on Saffron-News. The baseline reached 0.93 and the variant using cascades that run dense retrieval only on hard queries reached 0.86 (-0.07), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2014-40 measured added latency on Saffron-News. The baseline reached 0.611 and the variant using cascades that run dense retrieval only on hard queries reached 0.54 (-0.071), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2014-92 measured nDCG@10 on Saffron-News. The baseline reached 0.64 and the variant using cascades that run dense retrieval only on hard queries reached 0.722 (+0.082), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-149 and the mitigation adopted was to cap the configuration.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Notes page 14 of 24._

<!-- page: 15 -->

## Notes 15: Operations and cost

This section examines how the operations runbook handles cost attribution per tenant. In the Marten deployment the team documented the approach in design note DN-2015-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2015-99 measured utilization on Tundra-Legal. The baseline reached 0.924 and the variant using autoscaling of stateless query nodes reached 0.98 (+0.056), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2015-86 measured cost per thousand queries on Tundra-Legal. The baseline reached 0.699 and the variant using capacity planning from query growth reached 0.771 (+0.072), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-746 and the mitigation adopted was to add a regression test.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Notes page 15 of 24._

<!-- page: 16 -->

## Notes 16: Approximate nearest neighbour search

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Osprey deployment the team documented the approach in design note DN-2016-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2016-84 measured recall@10 on Basalt-Web. The baseline reached 0.746 and the variant using HNSW graphs with tunable M and ef_search reached 0.743 (-0.003), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2016-78 measured recall@10 on Basalt-Web. The baseline reached 0.328 and the variant using DiskANN-style graphs on SSD reached 0.274 (-0.054), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-659 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Quill-Support was small.

Open question Q-2016: whether the observed effect on memory footprint holds for low-traffic collections remains untested.

_Notes page 16 of 24._

<!-- page: 17 -->

## Notes 17: Hybrid retrieval

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-2017-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2017-88 measured win rate on Basalt-Web. The baseline reached 0.91 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.885 (-0.025), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-2017-17 measured nDCG@10 on Basalt-Web. The baseline reached 0.496 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.599 (+0.103), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2017-65 measured nDCG@10 on Basalt-Web. The baseline reached 0.571 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.536 (-0.035), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-344 and the mitigation adopted was to cap the configuration.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-2017: whether the observed effect on win rate holds for enterprise collections remains untested.

_Notes page 17 of 24._

<!-- page: 18 -->

## Notes 18: Operations and cost

This section examines how the operations runbook handles capacity planning from query growth. In the Heron deployment the team documented the approach in design note DN-2018-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2018-34 measured restore time on Tundra-Legal. The baseline reached 0.727 and the variant using autoscaling of stateless query nodes reached 0.772 (+0.045), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2018-32 measured restore time on Tundra-Legal. The baseline reached 0.891 and the variant using capacity planning from query growth reached 0.978 (+0.087), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2018-23 measured restore time on Tundra-Legal. The baseline reached 0.609 and the variant using autoscaling of stateless query nodes reached 0.547 (-0.062), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-147 and the mitigation adopted was to add a regression test.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Basalt-Web was small.

Open question Q-2018: whether the observed effect on restore time holds for low-traffic collections remains untested.

> KEY FACT K8: The vendor quote is valid until 30 June 2027 and licensing is per 1 million stored documents.

_Notes page 18 of 24._

<!-- page: 19 -->

## Notes 19: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Osprey deployment the team documented the approach in design note DN-2019-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2019-72 measured memory footprint on Orchid-QA. The baseline reached 0.568 and the variant using DiskANN-style graphs on SSD reached 0.505 (-0.063), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2019-34 measured p99 latency on Orchid-QA. The baseline reached 0.887 and the variant using HNSW graphs with tunable M and ef_search reached 0.878 (-0.009), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-574 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Quill-Support was limited to long queries.

_Notes page 19 of 24._

<!-- page: 20 -->

## Notes 20: Hybrid retrieval

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Kestrel deployment the team documented the approach in design note DN-2020-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2020-98 measured added latency on Harbor-Code. The baseline reached 0.466 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.386 (-0.08), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2020-40 measured win rate on Harbor-Code. The baseline reached 0.739 and the variant using learned fusion weights per query class reached 0.838 (+0.099), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-666 and the mitigation adopted was to cap the configuration.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-2020: whether the observed effect on win rate holds for code-search collections remains untested.

_Notes page 20 of 24._

<!-- page: 21 -->

## Notes 21: Operations and cost

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Heron deployment the team documented the approach in design note DN-2021-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2021-11 measured cost per thousand queries on Lumen-40M. The baseline reached 0.872 and the variant using cost attribution per tenant reached 0.83 (-0.042), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2021-67 measured utilization on Lumen-40M. The baseline reached 0.384 and the variant using capacity planning from query growth reached 0.422 (+0.038), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-151 and the mitigation adopted was to cap the configuration.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Notes page 21 of 24._

<!-- page: 22 -->

## Notes 22: Approximate nearest neighbour search

This section examines how the ANN index handles product quantization of vectors. In the Kestrel deployment the team documented the approach in design note DN-2022-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-2022-16 measured recall@10 on Basalt-Web. The baseline reached 0.759 and the variant using IVF partitioning with probe counts reached 0.802 (+0.043), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2022-58 measured recall@10 on Basalt-Web. The baseline reached 0.438 and the variant using product quantization of vectors reached 0.4 (-0.038), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2022-10 measured memory footprint on Basalt-Web. The baseline reached 0.662 and the variant using DiskANN-style graphs on SSD reached 0.602 (-0.06), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-278 and the mitigation adopted was to monitor memory footprint.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Quill-Support was limited to long queries.

_Notes page 22 of 24._

<!-- page: 23 -->

## Notes 23: Hybrid retrieval

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-2023-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-2023-80 measured nDCG@10 on Orchid-QA. The baseline reached 0.823 and the variant using linear interpolation of normalized scores reached 0.909 (+0.086), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2023-80 measured win rate on Orchid-QA. The baseline reached 0.575 and the variant using linear interpolation of normalized scores reached 0.649 (+0.074), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-589 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Notes page 23 of 24._

<!-- page: 24 -->

## Notes 24: Operations and cost

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Heron deployment the team documented the approach in design note DN-2024-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-2024-18 measured cost per thousand queries on Lumen-40M. The baseline reached 0.677 and the variant using cost attribution per tenant reached 0.758 (+0.081), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2024-79 measured cost per thousand queries on Lumen-40M. The baseline reached 0.917 and the variant using cost attribution per tenant reached 0.869 (-0.048), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-919 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Saffron-News was small.

_Notes page 24 of 24._
