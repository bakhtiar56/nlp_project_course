# Search Systems Engineering Handbook (synthetic teaching edition)

<!-- page: 1 -->

## Chapter 1: Inverted indexes

### 1.1 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles skip pointers for fast conjunctive intersection. In the Kestrel deployment the team documented the approach in design note DN-001-1, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-1-72 measured merge throughput on Basalt-Web. The baseline reached 0.656 and the variant using tiered indexes that keep high-impact postings in memory reached 0.722 (+0.066), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-1-22 measured merge throughput on Basalt-Web. The baseline reached 0.352 and the variant using tiered indexes that keep high-impact postings in memory reached 0.329 (-0.023), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-1-54 measured merge throughput on Basalt-Web. The baseline reached 0.504 and the variant using block-max indexes that bound per-block scores reached 0.503 (-0.001), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-448 and the mitigation adopted was to monitor merge throughput.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 1 of 540._

<!-- page: 2 -->
### 1.2 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-002-2, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-2-80 measured query latency on Lumen-40M. The baseline reached 0.359 and the variant using tiered indexes that keep high-impact postings in memory reached 0.457 (+0.098), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2-72 measured merge throughput on Lumen-40M. The baseline reached 0.822 and the variant using tiered indexes that keep high-impact postings in memory reached 0.915 (+0.093), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-2-75 measured query latency on Lumen-40M. The baseline reached 0.667 and the variant using posting lists with delta and variable-byte encoding reached 0.783 (+0.116), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-937 and the mitigation adopted was to monitor merge throughput.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-2: whether the observed effect on compression ratio holds for multilingual collections remains untested.

_Handbook page 2 of 540._

<!-- page: 3 -->
### 1.3 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Heron deployment the team documented the approach in design note DN-003-3, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-3-92 measured merge throughput on Harbor-Code. The baseline reached 0.949 and the variant using tiered indexes that keep high-impact postings in memory reached 0.979 (+0.03), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-3-14 measured compression ratio on Harbor-Code. The baseline reached 0.491 and the variant using skip pointers for fast conjunctive intersection reached 0.465 (-0.026), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-3-35 measured merge throughput on Harbor-Code. The baseline reached 0.903 and the variant using block-max indexes that bound per-block scores reached 0.895 (-0.008), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-623 and the mitigation adopted was to cap the configuration.

Approach in practice: tiered indexes that keep high-impact postings in memory is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-3: whether the observed effect on compression ratio holds for code-search collections remains untested.

_Handbook page 3 of 540._

<!-- page: 4 -->
### 1.4 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Marten deployment the team documented the approach in design note DN-004-4, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-4-57 measured compression ratio on Tundra-Legal. The baseline reached 0.722 and the variant using posting lists with delta and variable-byte encoding reached 0.823 (+0.101), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-4-10 measured compression ratio on Tundra-Legal. The baseline reached 0.592 and the variant using tiered indexes that keep high-impact postings in memory reached 0.515 (-0.077), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-4-89 measured merge throughput on Tundra-Legal. The baseline reached 0.816 and the variant using posting lists with delta and variable-byte encoding reached 0.786 (-0.03), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-875 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Basalt-Web was offset by higher latency.

> KEY FACT K1: The reference deployment 'Kestrel' runs 7 primary shards with 2 replicas each, i.e. 21 shard copies.

_Handbook page 4 of 540._

<!-- page: 5 -->
### 1.5 Inverted indexes — skip pointers for fast conjunctive intersection

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Marten deployment the team documented the approach in design note DN-005-5, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-5-20 measured merge throughput on Quill-Support. The baseline reached 0.869 and the variant using tiered indexes that keep high-impact postings in memory reached 0.89 (+0.021), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-5-49 measured compression ratio on Quill-Support. The baseline reached 0.809 and the variant using tiered indexes that keep high-impact postings in memory reached 0.912 (+0.103), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-926 and the mitigation adopted was to add a regression test.

Approach in practice: tiered indexes that keep high-impact postings in memory is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 5 of 540._

<!-- page: 6 -->
### 1.6 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-006-6, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-6-48 measured compression ratio on Saffron-News. The baseline reached 0.632 and the variant using tiered indexes that keep high-impact postings in memory reached 0.618 (-0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-6-31 measured query latency on Saffron-News. The baseline reached 0.917 and the variant using skip pointers for fast conjunctive intersection reached 0.951 (+0.034), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-738 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: tiered indexes that keep high-impact postings in memory is enabled by default for new indexes, while skip pointers for fast conjunctive intersection remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 6 of 540._

<!-- page: 7 -->
### 1.7 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Marten deployment the team documented the approach in design note DN-007-7, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-7-71 measured query latency on Orchid-QA. The baseline reached 0.864 and the variant using posting lists with delta and variable-byte encoding reached 0.912 (+0.048), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-7-94 measured merge throughput on Orchid-QA. The baseline reached 0.882 and the variant using skip pointers for fast conjunctive intersection reached 0.83 (-0.052), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-645 and the mitigation adopted was to cap the configuration.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-7: whether the observed effect on query latency holds for code-search collections remains untested.

_Handbook page 7 of 540._

<!-- page: 8 -->
### 1.8 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Heron deployment the team documented the approach in design note DN-008-8, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-8-25 measured compression ratio on Saffron-News. The baseline reached 0.512 and the variant using block-max indexes that bound per-block scores reached 0.528 (+0.016), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-8-68 measured compression ratio on Saffron-News. The baseline reached 0.303 and the variant using block-max indexes that bound per-block scores reached 0.242 (-0.061), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-8-81 measured compression ratio on Saffron-News. The baseline reached 0.529 and the variant using skip pointers for fast conjunctive intersection reached 0.48 (-0.049), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-869 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 8 of 540._

<!-- page: 9 -->
### 1.9 Inverted indexes — skip pointers for fast conjunctive intersection

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Osprey deployment the team documented the approach in design note DN-009-9, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-9-55 measured compression ratio on Lumen-40M. The baseline reached 0.369 and the variant using skip pointers for fast conjunctive intersection reached 0.301 (-0.068), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-9-18 measured merge throughput on Lumen-40M. The baseline reached 0.504 and the variant using block-max indexes that bound per-block scores reached 0.542 (+0.038), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-9-42 measured query latency on Lumen-40M. The baseline reached 0.466 and the variant using tiered indexes that keep high-impact postings in memory reached 0.389 (-0.077), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-340 and the mitigation adopted was to monitor merge throughput.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-9: whether the observed effect on query latency holds for multilingual collections remains untested.

_Handbook page 9 of 540._

<!-- page: 10 -->
### 1.10 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Marten deployment the team documented the approach in design note DN-010-10, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-10-74 measured merge throughput on Basalt-Web. The baseline reached 0.871 and the variant using block-max indexes that bound per-block scores reached 0.928 (+0.057), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-10-13 measured query latency on Basalt-Web. The baseline reached 0.337 and the variant using block-max indexes that bound per-block scores reached 0.4 (+0.063), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-10-25 measured query latency on Basalt-Web. The baseline reached 0.773 and the variant using block-max indexes that bound per-block scores reached 0.847 (+0.074), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-120 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while skip pointers for fast conjunctive intersection remains opt-in because its benefit on Quill-Support was small.

_Handbook page 10 of 540._

<!-- page: 11 -->
### 1.11 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Kestrel deployment the team documented the approach in design note DN-011-11, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-11-93 measured compression ratio on Orchid-QA. The baseline reached 0.64 and the variant using block-max indexes that bound per-block scores reached 0.679 (+0.039), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-11-58 measured merge throughput on Orchid-QA. The baseline reached 0.382 and the variant using skip pointers for fast conjunctive intersection reached 0.385 (+0.003), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-287 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-11: whether the observed effect on compression ratio holds for enterprise collections remains untested.

_Handbook page 11 of 540._

<!-- page: 12 -->
### 1.12 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-012-12, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-12-80 measured merge throughput on Tundra-Legal. The baseline reached 0.686 and the variant using posting lists with delta and variable-byte encoding reached 0.774 (+0.088), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-12-50 measured query latency on Tundra-Legal. The baseline reached 0.711 and the variant using posting lists with delta and variable-byte encoding reached 0.782 (+0.071), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-348 and the mitigation adopted was to cap the configuration.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while skip pointers for fast conjunctive intersection remains opt-in because its benefit on Harbor-Code was inconsistent.

> KEY FACT K2: Raw query logs are retained for exactly 45 days before anonymized aggregation.

_Handbook page 12 of 540._

<!-- page: 13 -->
### 1.13 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles skip pointers for fast conjunctive intersection. In the Osprey deployment the team documented the approach in design note DN-013-13, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-13-68 measured query latency on Harbor-Code. The baseline reached 0.86 and the variant using tiered indexes that keep high-impact postings in memory reached 0.855 (-0.005), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-13-90 measured merge throughput on Harbor-Code. The baseline reached 0.677 and the variant using tiered indexes that keep high-impact postings in memory reached 0.635 (-0.042), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-13-76 measured compression ratio on Harbor-Code. The baseline reached 0.918 and the variant using tiered indexes that keep high-impact postings in memory reached 1.001 (+0.083), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-406 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while skip pointers for fast conjunctive intersection remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 13 of 540._

<!-- page: 14 -->
### 1.14 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Marten deployment the team documented the approach in design note DN-014-14, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-14-76 measured query latency on Quill-Support. The baseline reached 0.547 and the variant using skip pointers for fast conjunctive intersection reached 0.66 (+0.113), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-14-80 measured compression ratio on Quill-Support. The baseline reached 0.392 and the variant using block-max indexes that bound per-block scores reached 0.39 (-0.002), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-706 and the mitigation adopted was to add a regression test.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-14: whether the observed effect on query latency holds for low-traffic collections remains untested.

_Handbook page 14 of 540._

<!-- page: 15 -->
### 1.15 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Heron deployment the team documented the approach in design note DN-015-15, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-15-32 measured merge throughput on Saffron-News. The baseline reached 0.411 and the variant using block-max indexes that bound per-block scores reached 0.434 (+0.023), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-15-95 measured compression ratio on Saffron-News. The baseline reached 0.318 and the variant using posting lists with delta and variable-byte encoding reached 0.261 (-0.057), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-15-86 measured query latency on Saffron-News. The baseline reached 0.497 and the variant using skip pointers for fast conjunctive intersection reached 0.523 (+0.026), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-596 and the mitigation adopted was to monitor merge throughput.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 15 of 540._

<!-- page: 16 -->
### 1.16 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Heron deployment the team documented the approach in design note DN-016-16, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-16-84 measured query latency on Tundra-Legal. The baseline reached 0.744 and the variant using block-max indexes that bound per-block scores reached 0.755 (+0.011), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-16-43 measured compression ratio on Tundra-Legal. The baseline reached 0.825 and the variant using skip pointers for fast conjunctive intersection reached 0.901 (+0.076), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-618 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-16: whether the observed effect on compression ratio holds for low-traffic collections remains untested.

_Handbook page 16 of 540._

<!-- page: 17 -->
### 1.17 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-017-17, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-17-82 measured merge throughput on Orchid-QA. The baseline reached 0.548 and the variant using skip pointers for fast conjunctive intersection reached 0.499 (-0.049), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-17-66 measured query latency on Orchid-QA. The baseline reached 0.843 and the variant using block-max indexes that bound per-block scores reached 0.827 (-0.016), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-17-25 measured compression ratio on Orchid-QA. The baseline reached 0.516 and the variant using block-max indexes that bound per-block scores reached 0.465 (-0.051), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-510 and the mitigation adopted was to cap the configuration.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-17: whether the observed effect on merge throughput holds for code-search collections remains untested.

_Handbook page 17 of 540._

<!-- page: 18 -->
### 1.18 Inverted indexes — skip pointers for fast conjunctive intersection

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-018-18, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-18-81 measured query latency on Tundra-Legal. The baseline reached 0.771 and the variant using block-max indexes that bound per-block scores reached 0.693 (-0.078), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-18-70 measured merge throughput on Tundra-Legal. The baseline reached 0.719 and the variant using tiered indexes that keep high-impact postings in memory reached 0.722 (+0.003), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-875 and the mitigation adopted was to add a regression test.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 18 of 540._

<!-- page: 19 -->
### 1.19 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-019-19, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-19-11 measured merge throughput on Quill-Support. The baseline reached 0.75 and the variant using posting lists with delta and variable-byte encoding reached 0.778 (+0.028), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-19-96 measured compression ratio on Quill-Support. The baseline reached 0.913 and the variant using skip pointers for fast conjunctive intersection reached 0.874 (-0.039), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-681 and the mitigation adopted was to cap the configuration.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 19 of 540._

<!-- page: 20 -->
### 1.20 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Marten deployment the team documented the approach in design note DN-020-20, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-20-42 measured query latency on Orchid-QA. The baseline reached 0.526 and the variant using tiered indexes that keep high-impact postings in memory reached 0.567 (+0.041), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-20-71 measured compression ratio on Orchid-QA. The baseline reached 0.718 and the variant using block-max indexes that bound per-block scores reached 0.665 (-0.053), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-20-61 measured compression ratio on Orchid-QA. The baseline reached 0.539 and the variant using block-max indexes that bound per-block scores reached 0.561 (+0.022), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-983 and the mitigation adopted was to monitor merge throughput.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Quill-Support was small.

_Handbook page 20 of 540._

<!-- page: 21 -->
### 1.21 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-021-21, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-21-32 measured compression ratio on Tundra-Legal. The baseline reached 0.351 and the variant using block-max indexes that bound per-block scores reached 0.383 (+0.032), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-21-37 measured merge throughput on Tundra-Legal. The baseline reached 0.369 and the variant using posting lists with delta and variable-byte encoding reached 0.411 (+0.042), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-21-26 measured compression ratio on Tundra-Legal. The baseline reached 0.579 and the variant using skip pointers for fast conjunctive intersection reached 0.67 (+0.091), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-672 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-21: whether the observed effect on merge throughput holds for low-traffic collections remains untested.

_Handbook page 21 of 540._

<!-- page: 22 -->
### 1.22 Inverted indexes — skip pointers for fast conjunctive intersection

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Kestrel deployment the team documented the approach in design note DN-022-22, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-22-44 measured query latency on Orchid-QA. The baseline reached 0.912 and the variant using block-max indexes that bound per-block scores reached 0.868 (-0.044), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-22-33 measured compression ratio on Orchid-QA. The baseline reached 0.421 and the variant using skip pointers for fast conjunctive intersection reached 0.352 (-0.069), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-22-75 measured merge throughput on Orchid-QA. The baseline reached 0.922 and the variant using block-max indexes that bound per-block scores reached 0.902 (-0.02), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-796 and the mitigation adopted was to cap the configuration.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Orchid-QA was small.

Open question Q-22: whether the observed effect on compression ratio holds for multilingual collections remains untested.

_Handbook page 22 of 540._

<!-- page: 23 -->
### 1.23 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Osprey deployment the team documented the approach in design note DN-023-23, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-23-21 measured compression ratio on Quill-Support. The baseline reached 0.627 and the variant using tiered indexes that keep high-impact postings in memory reached 0.721 (+0.094), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-23-38 measured compression ratio on Quill-Support. The baseline reached 0.842 and the variant using tiered indexes that keep high-impact postings in memory reached 0.796 (-0.046), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Posting lists for frequent terms dominate disk reads. Operators reported this in incident review IR-648 and the mitigation adopted was to cap the configuration.

Approach in practice: tiered indexes that keep high-impact postings in memory is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Saffron-News was limited to long queries.

_Handbook page 23 of 540._

<!-- page: 24 -->
### 1.24 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Heron deployment the team documented the approach in design note DN-024-24, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-24-20 measured compression ratio on Harbor-Code. The baseline reached 0.78 and the variant using block-max indexes that bound per-block scores reached 0.723 (-0.057), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-24-34 measured compression ratio on Harbor-Code. The baseline reached 0.412 and the variant using tiered indexes that keep high-impact postings in memory reached 0.46 (+0.048), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-749 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-24: whether the observed effect on query latency holds for enterprise collections remains untested.

_Handbook page 24 of 540._

<!-- page: 25 -->
### 1.25 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Marten deployment the team documented the approach in design note DN-025-25, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-25-58 measured merge throughput on Tundra-Legal. The baseline reached 0.445 and the variant using posting lists with delta and variable-byte encoding reached 0.437 (-0.008), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-25-69 measured query latency on Tundra-Legal. The baseline reached 0.929 and the variant using block-max indexes that bound per-block scores reached 0.865 (-0.064), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Updates require segment merges that cause write amplification. Operators reported this in incident review IR-403 and the mitigation adopted was to monitor merge throughput.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 25 of 540._

<!-- page: 26 -->
### 1.26 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Heron deployment the team documented the approach in design note DN-026-26, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-26-23 measured compression ratio on Saffron-News. The baseline reached 0.884 and the variant using tiered indexes that keep high-impact postings in memory reached 0.831 (-0.053), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-26-15 measured merge throughput on Saffron-News. The baseline reached 0.859 and the variant using posting lists with delta and variable-byte encoding reached 0.783 (-0.076), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-977 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while block-max indexes that bound per-block scores remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-26: whether the observed effect on query latency holds for low-traffic collections remains untested.

_Handbook page 26 of 540._

<!-- page: 27 -->
### 1.27 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Osprey deployment the team documented the approach in design note DN-027-27, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-27-34 measured query latency on Orchid-QA. The baseline reached 0.462 and the variant using posting lists with delta and variable-byte encoding reached 0.419 (-0.043), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-27-73 measured merge throughput on Orchid-QA. The baseline reached 0.548 and the variant using skip pointers for fast conjunctive intersection reached 0.574 (+0.026), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-576 and the mitigation adopted was to add a regression test.

Approach in practice: block-max indexes that bound per-block scores is enabled by default for new indexes, while skip pointers for fast conjunctive intersection remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-27: whether the observed effect on query latency holds for multilingual collections remains untested.

_Handbook page 27 of 540._

<!-- page: 28 -->
### 1.28 Inverted indexes — block-max indexes that bound per-block scores

This section examines how the inverted index handles posting lists with delta and variable-byte encoding. In the Marten deployment the team documented the approach in design note DN-028-28, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-28-68 measured compression ratio on Quill-Support. The baseline reached 0.681 and the variant using tiered indexes that keep high-impact postings in memory reached 0.712 (+0.031), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-28-35 measured query latency on Quill-Support. The baseline reached 0.561 and the variant using posting lists with delta and variable-byte encoding reached 0.482 (-0.079), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-28-42 measured merge throughput on Quill-Support. The baseline reached 0.473 and the variant using skip pointers for fast conjunctive intersection reached 0.468 (-0.005), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-962 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Quill-Support was small.

Open question Q-28: whether the observed effect on merge throughput holds for code-search collections remains untested.

_Handbook page 28 of 540._

<!-- page: 29 -->
### 1.29 Inverted indexes — posting lists with delta and variable-byte encoding

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Marten deployment the team documented the approach in design note DN-029-29, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-29-45 measured query latency on Saffron-News. The baseline reached 0.359 and the variant using skip pointers for fast conjunctive intersection reached 0.409 (+0.05), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-29-43 measured merge throughput on Saffron-News. The baseline reached 0.72 and the variant using posting lists with delta and variable-byte encoding reached 0.734 (+0.014), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-750 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: skip pointers for fast conjunctive intersection is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Saffron-News was small.

_Handbook page 29 of 540._

<!-- page: 30 -->
### 1.30 Inverted indexes — skip pointers for fast conjunctive intersection

This section examines how the inverted index handles tiered indexes that keep high-impact postings in memory. In the Heron deployment the team documented the approach in design note DN-030-30, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-30-81 measured compression ratio on Quill-Support. The baseline reached 0.32 and the variant using posting lists with delta and variable-byte encoding reached 0.323 (+0.003), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-30-74 measured compression ratio on Quill-Support. The baseline reached 0.454 and the variant using block-max indexes that bound per-block scores reached 0.486 (+0.032), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-771 and the mitigation adopted was to add a regression test.

Approach in practice: tiered indexes that keep high-impact postings in memory is enabled by default for new indexes, while posting lists with delta and variable-byte encoding remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-30: whether the observed effect on compression ratio holds for low-traffic collections remains untested.

_Handbook page 30 of 540._

<!-- page: 31 -->
### 1.31 Inverted indexes — tiered indexes that keep high-impact postings in memory

This section examines how the inverted index handles block-max indexes that bound per-block scores. In the Marten deployment the team documented the approach in design note DN-031-31, which describes the trade-off between compression ratio and query latency and records the decision taken after review.

Experiment E-31-58 measured query latency on Saffron-News. The baseline reached 0.658 and the variant using posting lists with delta and variable-byte encoding reached 0.606 (-0.052), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-31-75 measured merge throughput on Saffron-News. The baseline reached 0.572 and the variant using block-max indexes that bound per-block scores reached 0.605 (+0.033), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Phrase queries need positional data that triples index size. Operators reported this in incident review IR-358 and the mitigation adopted was to add a regression test.

Approach in practice: posting lists with delta and variable-byte encoding is enabled by default for new indexes, while tiered indexes that keep high-impact postings in memory remains opt-in because its benefit on Orchid-QA was limited to long queries.

_Handbook page 31 of 540._

<!-- page: 32 -->

## Chapter 2: Tokenization and analysis

### 2.1 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles Unicode normalization before tokenization. In the Kestrel deployment the team documented the approach in design note DN-032-1, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-32-22 measured false conflation rate on Basalt-Web. The baseline reached 0.414 and the variant using language-specific stemming with exception lists reached 0.426 (+0.012), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-32-94 measured vocabulary size on Basalt-Web. The baseline reached 0.695 and the variant using synonym graphs applied at query time reached 0.716 (+0.021), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-32-28 measured vocabulary size on Basalt-Web. The baseline reached 0.303 and the variant using synonym graphs applied at query time reached 0.328 (+0.025), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-723 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Harbor-Code was small.

Open question Q-32: whether the observed effect on vocabulary size holds for multilingual collections remains untested.

_Handbook page 32 of 540._

<!-- page: 33 -->
### 2.2 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-033-2, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-33-66 measured match rate on Saffron-News. The baseline reached 0.92 and the variant using n-gram subfields for partial matching reached 0.928 (+0.008), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-33-50 measured false conflation rate on Saffron-News. The baseline reached 0.704 and the variant using language-specific stemming with exception lists reached 0.718 (+0.014), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-318 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-33: whether the observed effect on vocabulary size holds for low-traffic collections remains untested.

_Handbook page 33 of 540._

<!-- page: 34 -->
### 2.3 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-034-3, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-34-78 measured false conflation rate on Orchid-QA. The baseline reached 0.657 and the variant using synonym graphs applied at query time reached 0.759 (+0.102), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-34-32 measured match rate on Orchid-QA. The baseline reached 0.863 and the variant using n-gram subfields for partial matching reached 0.873 (+0.01), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-273 and the mitigation adopted was to cap the configuration.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 34 of 540._

<!-- page: 35 -->
### 2.4 Tokenization and analysis — n-gram subfields for partial matching

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Kestrel deployment the team documented the approach in design note DN-035-4, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-35-78 measured match rate on Harbor-Code. The baseline reached 0.447 and the variant using n-gram subfields for partial matching reached 0.505 (+0.058), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-35-11 measured match rate on Harbor-Code. The baseline reached 0.788 and the variant using synonym graphs applied at query time reached 0.813 (+0.025), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-35-41 measured match rate on Harbor-Code. The baseline reached 0.705 and the variant using synonym graphs applied at query time reached 0.807 (+0.102), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-341 and the mitigation adopted was to add a regression test.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Quill-Support was offset by higher latency.

Open question Q-35: whether the observed effect on vocabulary size holds for code-search collections remains untested.

_Handbook page 35 of 540._

<!-- page: 36 -->
### 2.5 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles Unicode normalization before tokenization. In the Kestrel deployment the team documented the approach in design note DN-036-5, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-36-86 measured vocabulary size on Basalt-Web. The baseline reached 0.441 and the variant using n-gram subfields for partial matching reached 0.386 (-0.055), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-36-10 measured match rate on Basalt-Web. The baseline reached 0.453 and the variant using Unicode normalization before tokenization reached 0.435 (-0.018), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-254 and the mitigation adopted was to cap the configuration.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 36 of 540._

<!-- page: 37 -->
### 2.6 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Heron deployment the team documented the approach in design note DN-037-6, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-37-66 measured vocabulary size on Saffron-News. The baseline reached 0.356 and the variant using synonym graphs applied at query time reached 0.323 (-0.033), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-37-64 measured vocabulary size on Saffron-News. The baseline reached 0.359 and the variant using Unicode normalization before tokenization reached 0.416 (+0.057), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-559 and the mitigation adopted was to cap the configuration.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-37: whether the observed effect on false conflation rate holds for multilingual collections remains untested.

_Handbook page 37 of 540._

<!-- page: 38 -->
### 2.7 Tokenization and analysis — n-gram subfields for partial matching

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Marten deployment the team documented the approach in design note DN-038-7, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-38-28 measured match rate on Harbor-Code. The baseline reached 0.918 and the variant using n-gram subfields for partial matching reached 0.84 (-0.078), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-38-19 measured vocabulary size on Harbor-Code. The baseline reached 0.752 and the variant using synonym graphs applied at query time reached 0.745 (-0.007), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-886 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-38: whether the observed effect on false conflation rate holds for low-traffic collections remains untested.

_Handbook page 38 of 540._

<!-- page: 39 -->
### 2.8 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Kestrel deployment the team documented the approach in design note DN-039-8, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-39-43 measured match rate on Basalt-Web. The baseline reached 0.569 and the variant using language-specific stemming with exception lists reached 0.659 (+0.09), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-39-43 measured vocabulary size on Basalt-Web. The baseline reached 0.533 and the variant using n-gram subfields for partial matching reached 0.556 (+0.023), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-39-53 measured vocabulary size on Basalt-Web. The baseline reached 0.896 and the variant using n-gram subfields for partial matching reached 0.936 (+0.04), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-444 and the mitigation adopted was to cap the configuration.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 39 of 540._

<!-- page: 40 -->
### 2.9 Tokenization and analysis — n-gram subfields for partial matching

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Heron deployment the team documented the approach in design note DN-040-9, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-40-55 measured false conflation rate on Saffron-News. The baseline reached 0.545 and the variant using synonym graphs applied at query time reached 0.468 (-0.077), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-40-62 measured match rate on Saffron-News. The baseline reached 0.809 and the variant using synonym graphs applied at query time reached 0.731 (-0.078), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-40-16 measured false conflation rate on Saffron-News. The baseline reached 0.491 and the variant using Unicode normalization before tokenization reached 0.606 (+0.115), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-493 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-40: whether the observed effect on vocabulary size holds for low-traffic collections remains untested.

_Handbook page 40 of 540._

<!-- page: 41 -->
### 2.10 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-041-10, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-41-89 measured false conflation rate on Harbor-Code. The baseline reached 0.698 and the variant using Unicode normalization before tokenization reached 0.721 (+0.023), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-41-98 measured vocabulary size on Harbor-Code. The baseline reached 0.868 and the variant using Unicode normalization before tokenization reached 0.834 (-0.034), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-995 and the mitigation adopted was to cap the configuration.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 41 of 540._

<!-- page: 42 -->
### 2.11 Tokenization and analysis — n-gram subfields for partial matching

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-042-11, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-42-91 measured vocabulary size on Tundra-Legal. The baseline reached 0.57 and the variant using language-specific stemming with exception lists reached 0.52 (-0.05), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-42-83 measured false conflation rate on Tundra-Legal. The baseline reached 0.332 and the variant using synonym graphs applied at query time reached 0.343 (+0.011), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-751 and the mitigation adopted was to add a regression test.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Saffron-News was small.

_Handbook page 42 of 540._

<!-- page: 43 -->
### 2.12 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-043-12, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-43-98 measured vocabulary size on Orchid-QA. The baseline reached 0.509 and the variant using n-gram subfields for partial matching reached 0.582 (+0.073), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-43-60 measured vocabulary size on Orchid-QA. The baseline reached 0.603 and the variant using Unicode normalization before tokenization reached 0.538 (-0.065), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-786 and the mitigation adopted was to monitor false conflation rate.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-43: whether the observed effect on match rate holds for multilingual collections remains untested.

_Handbook page 43 of 540._

<!-- page: 44 -->
### 2.13 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Marten deployment the team documented the approach in design note DN-044-13, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-44-42 measured vocabulary size on Harbor-Code. The baseline reached 0.411 and the variant using Unicode normalization before tokenization reached 0.37 (-0.041), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-44-34 measured false conflation rate on Harbor-Code. The baseline reached 0.72 and the variant using language-specific stemming with exception lists reached 0.713 (-0.007), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-44-89 measured vocabulary size on Harbor-Code. The baseline reached 0.891 and the variant using n-gram subfields for partial matching reached 0.93 (+0.039), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-453 and the mitigation adopted was to add a regression test.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 44 of 540._

<!-- page: 45 -->
### 2.14 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Heron deployment the team documented the approach in design note DN-045-14, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-45-96 measured vocabulary size on Basalt-Web. The baseline reached 0.5 and the variant using synonym graphs applied at query time reached 0.472 (-0.028), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-45-99 measured match rate on Basalt-Web. The baseline reached 0.485 and the variant using Unicode normalization before tokenization reached 0.431 (-0.054), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-192 and the mitigation adopted was to add a regression test.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-45: whether the observed effect on false conflation rate holds for enterprise collections remains untested.

_Handbook page 45 of 540._

<!-- page: 46 -->
### 2.15 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Heron deployment the team documented the approach in design note DN-046-15, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-46-55 measured false conflation rate on Basalt-Web. The baseline reached 0.785 and the variant using synonym graphs applied at query time reached 0.749 (-0.036), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-46-53 measured false conflation rate on Basalt-Web. The baseline reached 0.579 and the variant using n-gram subfields for partial matching reached 0.624 (+0.045), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-46-61 measured false conflation rate on Basalt-Web. The baseline reached 0.712 and the variant using Unicode normalization before tokenization reached 0.701 (-0.011), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-576 and the mitigation adopted was to monitor false conflation rate.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-46: whether the observed effect on false conflation rate holds for enterprise collections remains untested.

_Handbook page 46 of 540._

<!-- page: 47 -->
### 2.16 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Kestrel deployment the team documented the approach in design note DN-047-16, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-47-37 measured vocabulary size on Basalt-Web. The baseline reached 0.719 and the variant using synonym graphs applied at query time reached 0.695 (-0.024), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-47-70 measured vocabulary size on Basalt-Web. The baseline reached 0.325 and the variant using n-gram subfields for partial matching reached 0.439 (+0.114), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-47-87 measured false conflation rate on Basalt-Web. The baseline reached 0.386 and the variant using n-gram subfields for partial matching reached 0.346 (-0.04), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-393 and the mitigation adopted was to cap the configuration.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Orchid-QA was small.

Open question Q-47: whether the observed effect on match rate holds for low-traffic collections remains untested.

_Handbook page 47 of 540._

<!-- page: 48 -->
### 2.17 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Osprey deployment the team documented the approach in design note DN-048-17, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-48-44 measured false conflation rate on Basalt-Web. The baseline reached 0.358 and the variant using language-specific stemming with exception lists reached 0.317 (-0.041), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-48-49 measured vocabulary size on Basalt-Web. The baseline reached 0.443 and the variant using synonym graphs applied at query time reached 0.518 (+0.075), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-48-47 measured vocabulary size on Basalt-Web. The baseline reached 0.915 and the variant using Unicode normalization before tokenization reached 1.006 (+0.091), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-953 and the mitigation adopted was to cap the configuration.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 48 of 540._

<!-- page: 49 -->
### 2.18 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-049-18, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-49-17 measured vocabulary size on Harbor-Code. The baseline reached 0.754 and the variant using language-specific stemming with exception lists reached 0.73 (-0.024), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-49-43 measured false conflation rate on Harbor-Code. The baseline reached 0.894 and the variant using n-gram subfields for partial matching reached 1.004 (+0.11), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-679 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 49 of 540._

<!-- page: 50 -->
### 2.19 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Osprey deployment the team documented the approach in design note DN-050-19, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-50-57 measured vocabulary size on Basalt-Web. The baseline reached 0.554 and the variant using synonym graphs applied at query time reached 0.493 (-0.061), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-50-12 measured false conflation rate on Basalt-Web. The baseline reached 0.663 and the variant using Unicode normalization before tokenization reached 0.597 (-0.066), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-234 and the mitigation adopted was to monitor false conflation rate.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 50 of 540._

<!-- page: 51 -->
### 2.20 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Kestrel deployment the team documented the approach in design note DN-051-20, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-51-57 measured match rate on Tundra-Legal. The baseline reached 0.431 and the variant using synonym graphs applied at query time reached 0.395 (-0.036), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-51-71 measured vocabulary size on Tundra-Legal. The baseline reached 0.503 and the variant using synonym graphs applied at query time reached 0.62 (+0.117), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-827 and the mitigation adopted was to cap the configuration.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-51: whether the observed effect on vocabulary size holds for multilingual collections remains untested.

_Handbook page 51 of 540._

<!-- page: 52 -->
### 2.21 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Kestrel deployment the team documented the approach in design note DN-052-21, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-52-90 measured vocabulary size on Orchid-QA. The baseline reached 0.332 and the variant using language-specific stemming with exception lists reached 0.313 (-0.019), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-52-66 measured match rate on Orchid-QA. The baseline reached 0.408 and the variant using Unicode normalization before tokenization reached 0.367 (-0.041), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-445 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 52 of 540._

<!-- page: 53 -->
### 2.22 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles Unicode normalization before tokenization. In the Heron deployment the team documented the approach in design note DN-053-22, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-53-67 measured vocabulary size on Tundra-Legal. The baseline reached 0.804 and the variant using synonym graphs applied at query time reached 0.896 (+0.092), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-53-89 measured match rate on Tundra-Legal. The baseline reached 0.692 and the variant using language-specific stemming with exception lists reached 0.647 (-0.045), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-998 and the mitigation adopted was to add a regression test.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while synonym graphs applied at query time remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 53 of 540._

<!-- page: 54 -->
### 2.23 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles Unicode normalization before tokenization. In the Heron deployment the team documented the approach in design note DN-054-23, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-54-84 measured false conflation rate on Quill-Support. The baseline reached 0.868 and the variant using Unicode normalization before tokenization reached 0.815 (-0.053), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-54-53 measured vocabulary size on Quill-Support. The baseline reached 0.732 and the variant using n-gram subfields for partial matching reached 0.746 (+0.014), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-54-39 measured vocabulary size on Quill-Support. The baseline reached 0.575 and the variant using n-gram subfields for partial matching reached 0.689 (+0.114), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-524 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Quill-Support was offset by higher latency.

Open question Q-54: whether the observed effect on false conflation rate holds for multilingual collections remains untested.

_Handbook page 54 of 540._

<!-- page: 55 -->
### 2.24 Tokenization and analysis — language-specific stemming with exception lists

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Kestrel deployment the team documented the approach in design note DN-055-24, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-55-62 measured match rate on Basalt-Web. The baseline reached 0.473 and the variant using synonym graphs applied at query time reached 0.556 (+0.083), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-55-88 measured false conflation rate on Basalt-Web. The baseline reached 0.316 and the variant using language-specific stemming with exception lists reached 0.368 (+0.052), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-838 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-55: whether the observed effect on vocabulary size holds for low-traffic collections remains untested.

_Handbook page 55 of 540._

<!-- page: 56 -->
### 2.25 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Kestrel deployment the team documented the approach in design note DN-056-25, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-56-25 measured match rate on Harbor-Code. The baseline reached 0.339 and the variant using synonym graphs applied at query time reached 0.459 (+0.12), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-56-78 measured vocabulary size on Harbor-Code. The baseline reached 0.503 and the variant using Unicode normalization before tokenization reached 0.516 (+0.013), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-867 and the mitigation adopted was to add a regression test.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 56 of 540._

<!-- page: 57 -->
### 2.26 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles synonym graphs applied at query time. In the Marten deployment the team documented the approach in design note DN-057-26, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-57-75 measured match rate on Harbor-Code. The baseline reached 0.557 and the variant using language-specific stemming with exception lists reached 0.484 (-0.073), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-57-77 measured false conflation rate on Harbor-Code. The baseline reached 0.371 and the variant using n-gram subfields for partial matching reached 0.31 (-0.061), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-142 and the mitigation adopted was to monitor false conflation rate.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 57 of 540._

<!-- page: 58 -->
### 2.27 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Osprey deployment the team documented the approach in design note DN-058-27, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-58-60 measured vocabulary size on Quill-Support. The baseline reached 0.382 and the variant using n-gram subfields for partial matching reached 0.361 (-0.021), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-58-56 measured vocabulary size on Quill-Support. The baseline reached 0.431 and the variant using Unicode normalization before tokenization reached 0.54 (+0.109), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-58-72 measured match rate on Quill-Support. The baseline reached 0.426 and the variant using Unicode normalization before tokenization reached 0.522 (+0.096), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-760 and the mitigation adopted was to monitor false conflation rate.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 58 of 540._

<!-- page: 59 -->
### 2.28 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Osprey deployment the team documented the approach in design note DN-059-28, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-59-79 measured false conflation rate on Tundra-Legal. The baseline reached 0.862 and the variant using Unicode normalization before tokenization reached 0.913 (+0.051), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-59-15 measured match rate on Tundra-Legal. The baseline reached 0.442 and the variant using language-specific stemming with exception lists reached 0.439 (-0.003), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Aggressive stemming conflates unrelated words. Operators reported this in incident review IR-281 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: Unicode normalization before tokenization is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 59 of 540._

<!-- page: 60 -->
### 2.29 Tokenization and analysis — Unicode normalization before tokenization

This section examines how the analyzer chain handles Unicode normalization before tokenization. In the Kestrel deployment the team documented the approach in design note DN-060-29, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-60-42 measured false conflation rate on Basalt-Web. The baseline reached 0.883 and the variant using Unicode normalization before tokenization reached 0.923 (+0.04), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-60-77 measured match rate on Basalt-Web. The baseline reached 0.375 and the variant using language-specific stemming with exception lists reached 0.299 (-0.076), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-60-57 measured false conflation rate on Basalt-Web. The baseline reached 0.714 and the variant using language-specific stemming with exception lists reached 0.799 (+0.085), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-233 and the mitigation adopted was to add a regression test.

Approach in practice: language-specific stemming with exception lists is enabled by default for new indexes, while language-specific stemming with exception lists remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-60: whether the observed effect on false conflation rate holds for code-search collections remains untested.

_Handbook page 60 of 540._

<!-- page: 61 -->
### 2.30 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles n-gram subfields for partial matching. In the Kestrel deployment the team documented the approach in design note DN-061-30, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-61-59 measured match rate on Tundra-Legal. The baseline reached 0.498 and the variant using n-gram subfields for partial matching reached 0.452 (-0.046), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-61-44 measured match rate on Tundra-Legal. The baseline reached 0.391 and the variant using Unicode normalization before tokenization reached 0.4 (+0.009), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: CJK text needs dictionary segmentation that misses new terms. Operators reported this in incident review IR-928 and the mitigation adopted was to cap the configuration.

Approach in practice: n-gram subfields for partial matching is enabled by default for new indexes, while n-gram subfields for partial matching remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-61: whether the observed effect on vocabulary size holds for enterprise collections remains untested.

_Handbook page 61 of 540._

<!-- page: 62 -->
### 2.31 Tokenization and analysis — synonym graphs applied at query time

This section examines how the analyzer chain handles language-specific stemming with exception lists. In the Marten deployment the team documented the approach in design note DN-062-31, which describes the trade-off between vocabulary size and match rate and records the decision taken after review.

Experiment E-62-12 measured false conflation rate on Lumen-40M. The baseline reached 0.333 and the variant using n-gram subfields for partial matching reached 0.325 (-0.008), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-62-62 measured match rate on Lumen-40M. The baseline reached 0.917 and the variant using Unicode normalization before tokenization reached 0.839 (-0.078), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-62-75 measured match rate on Lumen-40M. The baseline reached 0.752 and the variant using synonym graphs applied at query time reached 0.718 (-0.034), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Synonym expansion at index time requires full reindexing. Operators reported this in incident review IR-656 and the mitigation adopted was to cap the configuration.

Approach in practice: synonym graphs applied at query time is enabled by default for new indexes, while Unicode normalization before tokenization remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-62: whether the observed effect on match rate holds for code-search collections remains untested.

_Handbook page 62 of 540._

<!-- page: 63 -->

## Chapter 3: BM25 ranking

### 3.1 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles length normalization controlled by b. In the Kestrel deployment the team documented the approach in design note DN-063-1, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-63-41 measured nDCG@10 on Saffron-News. The baseline reached 0.317 and the variant using length normalization controlled by b reached 0.32 (+0.003), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-63-59 measured recall@100 on Saffron-News. The baseline reached 0.897 and the variant using per-field tuning on judged queries reached 0.912 (+0.015), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-63-73 measured MRR on Saffron-News. The baseline reached 0.772 and the variant using length normalization controlled by b reached 0.801 (+0.029), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-541 and the mitigation adopted was to add a regression test.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Quill-Support was offset by higher latency.

Open question Q-63: whether the observed effect on MRR holds for low-traffic collections remains untested.

_Handbook page 63 of 540._

<!-- page: 64 -->
### 3.2 BM25 ranking — per-field tuning on judged queries

This section examines how the BM25 scorer handles saturation of term frequency with parameter k1. In the Kestrel deployment the team documented the approach in design note DN-064-2, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-64-62 measured recall@100 on Lumen-40M. The baseline reached 0.636 and the variant using saturation of term frequency with parameter k1 reached 0.713 (+0.077), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-64-11 measured recall@100 on Lumen-40M. The baseline reached 0.828 and the variant using per-field tuning on judged queries reached 0.781 (-0.047), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-922 and the mitigation adopted was to cap the configuration.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 64 of 540._

<!-- page: 65 -->
### 3.3 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles length normalization controlled by b. In the Heron deployment the team documented the approach in design note DN-065-3, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-65-66 measured MRR on Lumen-40M. The baseline reached 0.441 and the variant using field-weighted BM25F for structured documents reached 0.531 (+0.09), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-65-24 measured MRR on Lumen-40M. The baseline reached 0.437 and the variant using per-field tuning on judged queries reached 0.483 (+0.046), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-65-46 measured MRR on Lumen-40M. The baseline reached 0.591 and the variant using saturation of term frequency with parameter k1 reached 0.543 (-0.048), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-979 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-65: whether the observed effect on recall@100 holds for enterprise collections remains untested.

_Handbook page 65 of 540._

<!-- page: 66 -->
### 3.4 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles length normalization controlled by b. In the Kestrel deployment the team documented the approach in design note DN-066-4, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-66-60 measured nDCG@10 on Lumen-40M. The baseline reached 0.347 and the variant using per-field tuning on judged queries reached 0.413 (+0.066), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-66-77 measured nDCG@10 on Lumen-40M. The baseline reached 0.603 and the variant using length normalization controlled by b reached 0.541 (-0.062), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-379 and the mitigation adopted was to cap the configuration.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 66 of 540._

<!-- page: 67 -->
### 3.5 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles length normalization controlled by b. In the Osprey deployment the team documented the approach in design note DN-067-5, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-67-59 measured nDCG@10 on Harbor-Code. The baseline reached 0.619 and the variant using field-weighted BM25F for structured documents reached 0.573 (-0.046), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-67-37 measured MRR on Harbor-Code. The baseline reached 0.363 and the variant using field-weighted BM25F for structured documents reached 0.422 (+0.059), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-980 and the mitigation adopted was to monitor recall@100.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 67 of 540._

<!-- page: 68 -->
### 3.6 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Osprey deployment the team documented the approach in design note DN-068-6, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-68-65 measured MRR on Lumen-40M. The baseline reached 0.321 and the variant using field-weighted BM25F for structured documents reached 0.422 (+0.101), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-68-13 measured MRR on Lumen-40M. The baseline reached 0.781 and the variant using per-field tuning on judged queries reached 0.885 (+0.104), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-68-46 measured recall@100 on Lumen-40M. The baseline reached 0.639 and the variant using saturation of term frequency with parameter k1 reached 0.582 (-0.057), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-921 and the mitigation adopted was to add a regression test.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-68: whether the observed effect on recall@100 holds for multilingual collections remains untested.

_Handbook page 68 of 540._

<!-- page: 69 -->
### 3.7 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Kestrel deployment the team documented the approach in design note DN-069-7, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-69-17 measured nDCG@10 on Tundra-Legal. The baseline reached 0.897 and the variant using saturation of term frequency with parameter k1 reached 0.82 (-0.077), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-69-43 measured recall@100 on Tundra-Legal. The baseline reached 0.887 and the variant using field-weighted BM25F for structured documents reached 0.864 (-0.023), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-69-72 measured MRR on Tundra-Legal. The baseline reached 0.366 and the variant using field-weighted BM25F for structured documents reached 0.357 (-0.009), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-747 and the mitigation adopted was to add a regression test.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-69: whether the observed effect on recall@100 holds for multilingual collections remains untested.

_Handbook page 69 of 540._

<!-- page: 70 -->
### 3.8 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles saturation of term frequency with parameter k1. In the Kestrel deployment the team documented the approach in design note DN-070-8, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-70-19 measured recall@100 on Harbor-Code. The baseline reached 0.692 and the variant using field-weighted BM25F for structured documents reached 0.662 (-0.03), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-70-58 measured MRR on Harbor-Code. The baseline reached 0.707 and the variant using per-field tuning on judged queries reached 0.67 (-0.037), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-70-46 measured nDCG@10 on Harbor-Code. The baseline reached 0.571 and the variant using length normalization controlled by b reached 0.556 (-0.015), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-371 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 70 of 540._

<!-- page: 71 -->
### 3.9 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Heron deployment the team documented the approach in design note DN-071-9, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-71-27 measured recall@100 on Harbor-Code. The baseline reached 0.853 and the variant using field-weighted BM25F for structured documents reached 0.956 (+0.103), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-71-76 measured MRR on Harbor-Code. The baseline reached 0.938 and the variant using per-field tuning on judged queries reached 0.945 (+0.007), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-71-20 measured MRR on Harbor-Code. The baseline reached 0.319 and the variant using length normalization controlled by b reached 0.308 (-0.011), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-123 and the mitigation adopted was to cap the configuration.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while length normalization controlled by b remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 71 of 540._

<!-- page: 72 -->
### 3.10 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles length normalization controlled by b. In the Osprey deployment the team documented the approach in design note DN-072-10, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-72-20 measured nDCG@10 on Harbor-Code. The baseline reached 0.603 and the variant using field-weighted BM25F for structured documents reached 0.713 (+0.11), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-72-59 measured MRR on Harbor-Code. The baseline reached 0.478 and the variant using length normalization controlled by b reached 0.488 (+0.01), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-680 and the mitigation adopted was to monitor recall@100.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-72: whether the observed effect on MRR holds for multilingual collections remains untested.

_Handbook page 72 of 540._

<!-- page: 73 -->
### 3.11 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles saturation of term frequency with parameter k1. In the Osprey deployment the team documented the approach in design note DN-073-11, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-73-39 measured recall@100 on Harbor-Code. The baseline reached 0.712 and the variant using saturation of term frequency with parameter k1 reached 0.717 (+0.005), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-73-45 measured recall@100 on Harbor-Code. The baseline reached 0.746 and the variant using per-field tuning on judged queries reached 0.83 (+0.084), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-73-58 measured recall@100 on Harbor-Code. The baseline reached 0.59 and the variant using per-field tuning on judged queries reached 0.663 (+0.073), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-248 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Basalt-Web was small.

Open question Q-73: whether the observed effect on nDCG@10 holds for multilingual collections remains untested.

_Handbook page 73 of 540._

<!-- page: 74 -->
### 3.12 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Osprey deployment the team documented the approach in design note DN-074-12, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-74-12 measured recall@100 on Quill-Support. The baseline reached 0.94 and the variant using length normalization controlled by b reached 1.024 (+0.084), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-74-96 measured recall@100 on Quill-Support. The baseline reached 0.603 and the variant using per-field tuning on judged queries reached 0.646 (+0.043), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-487 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 74 of 540._

<!-- page: 75 -->
### 3.13 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Heron deployment the team documented the approach in design note DN-075-13, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-75-57 measured MRR on Tundra-Legal. The baseline reached 0.52 and the variant using field-weighted BM25F for structured documents reached 0.526 (+0.006), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-75-99 measured recall@100 on Tundra-Legal. The baseline reached 0.878 and the variant using per-field tuning on judged queries reached 0.938 (+0.06), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-75-53 measured recall@100 on Tundra-Legal. The baseline reached 0.655 and the variant using length normalization controlled by b reached 0.674 (+0.019), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-367 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-75: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Handbook page 75 of 540._

<!-- page: 76 -->
### 3.14 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles length normalization controlled by b. In the Marten deployment the team documented the approach in design note DN-076-14, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-76-27 measured nDCG@10 on Lumen-40M. The baseline reached 0.668 and the variant using saturation of term frequency with parameter k1 reached 0.677 (+0.009), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-76-15 measured MRR on Lumen-40M. The baseline reached 0.521 and the variant using per-field tuning on judged queries reached 0.504 (-0.017), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-917 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-76: whether the observed effect on MRR holds for low-traffic collections remains untested.

_Handbook page 76 of 540._

<!-- page: 77 -->
### 3.15 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles length normalization controlled by b. In the Marten deployment the team documented the approach in design note DN-077-15, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-77-45 measured nDCG@10 on Harbor-Code. The baseline reached 0.92 and the variant using field-weighted BM25F for structured documents reached 1.014 (+0.094), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-77-51 measured nDCG@10 on Harbor-Code. The baseline reached 0.508 and the variant using length normalization controlled by b reached 0.452 (-0.056), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-77-99 measured nDCG@10 on Harbor-Code. The baseline reached 0.563 and the variant using field-weighted BM25F for structured documents reached 0.579 (+0.016), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-578 and the mitigation adopted was to add a regression test.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while length normalization controlled by b remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 77 of 540._

<!-- page: 78 -->
### 3.16 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles per-field tuning on judged queries. In the Marten deployment the team documented the approach in design note DN-078-16, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-78-44 measured nDCG@10 on Basalt-Web. The baseline reached 0.447 and the variant using field-weighted BM25F for structured documents reached 0.513 (+0.066), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-78-63 measured nDCG@10 on Basalt-Web. The baseline reached 0.836 and the variant using field-weighted BM25F for structured documents reached 0.87 (+0.034), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-78-36 measured MRR on Basalt-Web. The baseline reached 0.929 and the variant using saturation of term frequency with parameter k1 reached 1.026 (+0.097), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-444 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while length normalization controlled by b remains opt-in because its benefit on Quill-Support was small.

_Handbook page 78 of 540._

<!-- page: 79 -->
### 3.17 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Heron deployment the team documented the approach in design note DN-079-17, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-79-78 measured nDCG@10 on Saffron-News. The baseline reached 0.808 and the variant using per-field tuning on judged queries reached 0.793 (-0.015), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-79-56 measured recall@100 on Saffron-News. The baseline reached 0.606 and the variant using length normalization controlled by b reached 0.721 (+0.115), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-79-18 measured recall@100 on Saffron-News. The baseline reached 0.393 and the variant using saturation of term frequency with parameter k1 reached 0.387 (-0.006), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-503 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while length normalization controlled by b remains opt-in because its benefit on Basalt-Web was small.

Open question Q-79: whether the observed effect on nDCG@10 holds for multilingual collections remains untested.

_Handbook page 79 of 540._

<!-- page: 80 -->
### 3.18 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Heron deployment the team documented the approach in design note DN-080-18, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-80-90 measured MRR on Orchid-QA. The baseline reached 0.313 and the variant using length normalization controlled by b reached 0.302 (-0.011), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-80-59 measured recall@100 on Orchid-QA. The baseline reached 0.323 and the variant using field-weighted BM25F for structured documents reached 0.257 (-0.066), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-80-36 measured MRR on Orchid-QA. The baseline reached 0.798 and the variant using field-weighted BM25F for structured documents reached 0.858 (+0.06), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-873 and the mitigation adopted was to add a regression test.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-80: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Handbook page 80 of 540._

<!-- page: 81 -->
### 3.19 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles length normalization controlled by b. In the Osprey deployment the team documented the approach in design note DN-081-19, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-81-10 measured MRR on Orchid-QA. The baseline reached 0.849 and the variant using per-field tuning on judged queries reached 0.887 (+0.038), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-81-39 measured nDCG@10 on Orchid-QA. The baseline reached 0.826 and the variant using field-weighted BM25F for structured documents reached 0.82 (-0.006), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-390 and the mitigation adopted was to cap the configuration.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-81: whether the observed effect on recall@100 holds for enterprise collections remains untested.

_Handbook page 81 of 540._

<!-- page: 82 -->
### 3.20 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles length normalization controlled by b. In the Marten deployment the team documented the approach in design note DN-082-20, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-82-62 measured MRR on Quill-Support. The baseline reached 0.33 and the variant using saturation of term frequency with parameter k1 reached 0.398 (+0.068), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-82-93 measured recall@100 on Quill-Support. The baseline reached 0.661 and the variant using length normalization controlled by b reached 0.623 (-0.038), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-981 and the mitigation adopted was to cap the configuration.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-82: whether the observed effect on recall@100 holds for multilingual collections remains untested.

_Handbook page 82 of 540._

<!-- page: 83 -->
### 3.21 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles per-field tuning on judged queries. In the Heron deployment the team documented the approach in design note DN-083-21, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-83-81 measured nDCG@10 on Saffron-News. The baseline reached 0.522 and the variant using length normalization controlled by b reached 0.558 (+0.036), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-83-70 measured MRR on Saffron-News. The baseline reached 0.749 and the variant using length normalization controlled by b reached 0.76 (+0.011), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-149 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while length normalization controlled by b remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-83: whether the observed effect on MRR holds for enterprise collections remains untested.

_Handbook page 83 of 540._

<!-- page: 84 -->
### 3.22 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles per-field tuning on judged queries. In the Marten deployment the team documented the approach in design note DN-084-22, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-84-11 measured nDCG@10 on Basalt-Web. The baseline reached 0.574 and the variant using field-weighted BM25F for structured documents reached 0.604 (+0.03), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-84-72 measured nDCG@10 on Basalt-Web. The baseline reached 0.488 and the variant using length normalization controlled by b reached 0.546 (+0.058), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-84-52 measured MRR on Basalt-Web. The baseline reached 0.746 and the variant using saturation of term frequency with parameter k1 reached 0.693 (-0.053), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-505 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 84 of 540._

<!-- page: 85 -->
### 3.23 BM25 ranking — length normalization controlled by b

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Kestrel deployment the team documented the approach in design note DN-085-23, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-85-79 measured recall@100 on Tundra-Legal. The baseline reached 0.908 and the variant using length normalization controlled by b reached 0.976 (+0.068), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-85-67 measured nDCG@10 on Tundra-Legal. The baseline reached 0.682 and the variant using per-field tuning on judged queries reached 0.749 (+0.067), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-188 and the mitigation adopted was to cap the configuration.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-85: whether the observed effect on MRR holds for code-search collections remains untested.

_Handbook page 85 of 540._

<!-- page: 86 -->
### 3.24 BM25 ranking — per-field tuning on judged queries

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Osprey deployment the team documented the approach in design note DN-086-24, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-86-73 measured recall@100 on Tundra-Legal. The baseline reached 0.594 and the variant using per-field tuning on judged queries reached 0.616 (+0.022), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-86-17 measured MRR on Tundra-Legal. The baseline reached 0.779 and the variant using length normalization controlled by b reached 0.841 (+0.062), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-86-83 measured nDCG@10 on Tundra-Legal. The baseline reached 0.553 and the variant using per-field tuning on judged queries reached 0.67 (+0.117), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-284 and the mitigation adopted was to cap the configuration.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 86 of 540._

<!-- page: 87 -->
### 3.25 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Osprey deployment the team documented the approach in design note DN-087-25, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-87-34 measured MRR on Lumen-40M. The baseline reached 0.733 and the variant using per-field tuning on judged queries reached 0.697 (-0.036), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-87-34 measured MRR on Lumen-40M. The baseline reached 0.92 and the variant using saturation of term frequency with parameter k1 reached 0.918 (-0.002), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-87-25 measured MRR on Lumen-40M. The baseline reached 0.362 and the variant using length normalization controlled by b reached 0.468 (+0.106), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-648 and the mitigation adopted was to add a regression test.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 87 of 540._

<!-- page: 88 -->
### 3.26 BM25 ranking — field-weighted BM25F for structured documents

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Kestrel deployment the team documented the approach in design note DN-088-26, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-88-71 measured nDCG@10 on Quill-Support. The baseline reached 0.367 and the variant using saturation of term frequency with parameter k1 reached 0.42 (+0.053), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-88-92 measured MRR on Quill-Support. The baseline reached 0.751 and the variant using saturation of term frequency with parameter k1 reached 0.803 (+0.052), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-874 and the mitigation adopted was to cap the configuration.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 88 of 540._

<!-- page: 89 -->
### 3.27 BM25 ranking — per-field tuning on judged queries

This section examines how the BM25 scorer handles field-weighted BM25F for structured documents. In the Marten deployment the team documented the approach in design note DN-089-27, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-89-64 measured recall@100 on Harbor-Code. The baseline reached 0.51 and the variant using field-weighted BM25F for structured documents reached 0.625 (+0.115), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-89-63 measured MRR on Harbor-Code. The baseline reached 0.789 and the variant using saturation of term frequency with parameter k1 reached 0.735 (-0.054), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-89-59 measured nDCG@10 on Harbor-Code. The baseline reached 0.338 and the variant using per-field tuning on judged queries reached 0.422 (+0.084), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-573 and the mitigation adopted was to add a regression test.

Approach in practice: per-field tuning on judged queries is enabled by default for new indexes, while per-field tuning on judged queries remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-89: whether the observed effect on MRR holds for code-search collections remains untested.

_Handbook page 89 of 540._

<!-- page: 90 -->
### 3.28 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles length normalization controlled by b. In the Heron deployment the team documented the approach in design note DN-090-28, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-90-22 measured MRR on Tundra-Legal. The baseline reached 0.477 and the variant using field-weighted BM25F for structured documents reached 0.511 (+0.034), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-90-98 measured recall@100 on Tundra-Legal. The baseline reached 0.907 and the variant using per-field tuning on judged queries reached 0.921 (+0.014), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-239 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: field-weighted BM25F for structured documents is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-90: whether the observed effect on recall@100 holds for enterprise collections remains untested.

_Handbook page 90 of 540._

<!-- page: 91 -->
### 3.29 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles per-field tuning on judged queries. In the Marten deployment the team documented the approach in design note DN-091-29, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-91-86 measured MRR on Tundra-Legal. The baseline reached 0.93 and the variant using per-field tuning on judged queries reached 0.911 (-0.019), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-91-22 measured nDCG@10 on Tundra-Legal. The baseline reached 0.922 and the variant using per-field tuning on judged queries reached 0.912 (-0.01), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-91-64 measured MRR on Tundra-Legal. The baseline reached 0.91 and the variant using field-weighted BM25F for structured documents reached 0.937 (+0.027), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: BM25 cannot match synonyms or paraphrases. Operators reported this in incident review IR-808 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 91 of 540._

<!-- page: 92 -->
### 3.30 BM25 ranking — per-field tuning on judged queries

This section examines how the BM25 scorer handles length normalization controlled by b. In the Kestrel deployment the team documented the approach in design note DN-092-30, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-92-86 measured MRR on Tundra-Legal. The baseline reached 0.329 and the variant using per-field tuning on judged queries reached 0.441 (+0.112), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-92-59 measured MRR on Tundra-Legal. The baseline reached 0.409 and the variant using length normalization controlled by b reached 0.461 (+0.052), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-92-13 measured nDCG@10 on Tundra-Legal. The baseline reached 0.73 and the variant using per-field tuning on judged queries reached 0.807 (+0.077), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Length normalization penalizes long but relevant documents. Operators reported this in incident review IR-446 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: length normalization controlled by b is enabled by default for new indexes, while field-weighted BM25F for structured documents remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-92: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 92 of 540._

<!-- page: 93 -->
### 3.31 BM25 ranking — saturation of term frequency with parameter k1

This section examines how the BM25 scorer handles length normalization controlled by b. In the Osprey deployment the team documented the approach in design note DN-093-31, which describes the trade-off between nDCG@10 and MRR and records the decision taken after review.

Experiment E-93-64 measured nDCG@10 on Harbor-Code. The baseline reached 0.893 and the variant using saturation of term frequency with parameter k1 reached 0.928 (+0.035), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-93-66 measured MRR on Harbor-Code. The baseline reached 0.435 and the variant using length normalization controlled by b reached 0.373 (-0.062), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-93-53 measured recall@100 on Harbor-Code. The baseline reached 0.425 and the variant using per-field tuning on judged queries reached 0.47 (+0.045), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Parameters tuned on one collection transfer poorly. Operators reported this in incident review IR-545 and the mitigation adopted was to add a regression test.

Approach in practice: saturation of term frequency with parameter k1 is enabled by default for new indexes, while saturation of term frequency with parameter k1 remains opt-in because its benefit on Basalt-Web was small.

Open question Q-93: whether the observed effect on MRR holds for low-traffic collections remains untested.

_Handbook page 93 of 540._

<!-- page: 94 -->

## Chapter 4: Learned sparse retrieval

### 4.1 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Heron deployment the team documented the approach in design note DN-094-1, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-94-99 measured index size on Tundra-Legal. The baseline reached 0.321 and the variant using inverted-index serving of neural weights reached 0.25 (-0.071), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-94-71 measured nDCG@10 on Tundra-Legal. The baseline reached 0.593 and the variant using term weights predicted by a transformer encoder reached 0.614 (+0.021), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-616 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-94: whether the observed effect on encoding throughput holds for low-traffic collections remains untested.

_Handbook page 94 of 540._

<!-- page: 95 -->
### 4.2 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Osprey deployment the team documented the approach in design note DN-095-2, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-95-73 measured nDCG@10 on Tundra-Legal. The baseline reached 0.353 and the variant using inverted-index serving of neural weights reached 0.451 (+0.098), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-95-98 measured encoding throughput on Tundra-Legal. The baseline reached 0.902 and the variant using pruning of low-weight expansion terms reached 0.856 (-0.046), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-95-24 measured index size on Tundra-Legal. The baseline reached 0.909 and the variant using term weights predicted by a transformer encoder reached 0.842 (-0.067), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-293 and the mitigation adopted was to cap the configuration.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 95 of 540._

<!-- page: 96 -->
### 4.3 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Kestrel deployment the team documented the approach in design note DN-096-3, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-96-92 measured nDCG@10 on Orchid-QA. The baseline reached 0.375 and the variant using pruning of low-weight expansion terms reached 0.462 (+0.087), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-96-12 measured encoding throughput on Orchid-QA. The baseline reached 0.399 and the variant using inverted-index serving of neural weights reached 0.345 (-0.054), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-96-63 measured index size on Orchid-QA. The baseline reached 0.463 and the variant using term weights predicted by a transformer encoder reached 0.456 (-0.007), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-816 and the mitigation adopted was to add a regression test.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Orchid-QA was small.

Open question Q-96: whether the observed effect on encoding throughput holds for code-search collections remains untested.

_Handbook page 96 of 540._

<!-- page: 97 -->
### 4.4 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles document expansion with predicted terms. In the Marten deployment the team documented the approach in design note DN-097-4, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-97-41 measured encoding throughput on Lumen-40M. The baseline reached 0.931 and the variant using document expansion with predicted terms reached 1.002 (+0.071), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-97-34 measured nDCG@10 on Lumen-40M. The baseline reached 0.942 and the variant using document expansion with predicted terms reached 1.011 (+0.069), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-97-16 measured encoding throughput on Lumen-40M. The baseline reached 0.514 and the variant using document expansion with predicted terms reached 0.441 (-0.073), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-724 and the mitigation adopted was to add a regression test.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 97 of 540._

<!-- page: 98 -->
### 4.5 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Marten deployment the team documented the approach in design note DN-098-5, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-98-80 measured encoding throughput on Lumen-40M. The baseline reached 0.607 and the variant using document expansion with predicted terms reached 0.548 (-0.059), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-98-83 measured nDCG@10 on Lumen-40M. The baseline reached 0.782 and the variant using inverted-index serving of neural weights reached 0.815 (+0.033), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-98-56 measured index size on Lumen-40M. The baseline reached 0.334 and the variant using document expansion with predicted terms reached 0.426 (+0.092), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-897 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 98 of 540._

<!-- page: 99 -->
### 4.6 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Kestrel deployment the team documented the approach in design note DN-099-6, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-99-64 measured nDCG@10 on Basalt-Web. The baseline reached 0.6 and the variant using term weights predicted by a transformer encoder reached 0.541 (-0.059), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-99-24 measured encoding throughput on Basalt-Web. The baseline reached 0.366 and the variant using inverted-index serving of neural weights reached 0.442 (+0.076), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-99-99 measured nDCG@10 on Basalt-Web. The baseline reached 0.528 and the variant using pruning of low-weight expansion terms reached 0.559 (+0.031), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-438 and the mitigation adopted was to cap the configuration.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 99 of 540._

<!-- page: 100 -->
### 4.7 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles document expansion with predicted terms. In the Osprey deployment the team documented the approach in design note DN-100-7, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-100-23 measured encoding throughput on Harbor-Code. The baseline reached 0.342 and the variant using term weights predicted by a transformer encoder reached 0.388 (+0.046), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-100-43 measured index size on Harbor-Code. The baseline reached 0.833 and the variant using document expansion with predicted terms reached 0.849 (+0.016), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-100-85 measured index size on Harbor-Code. The baseline reached 0.798 and the variant using term weights predicted by a transformer encoder reached 0.775 (-0.023), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-791 and the mitigation adopted was to add a regression test.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 100 of 540._

<!-- page: 101 -->
### 4.8 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Marten deployment the team documented the approach in design note DN-101-8, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-101-45 measured index size on Basalt-Web. The baseline reached 0.717 and the variant using document expansion with predicted terms reached 0.717 (+-0.0), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-101-46 measured nDCG@10 on Basalt-Web. The baseline reached 0.321 and the variant using term weights predicted by a transformer encoder reached 0.333 (+0.012), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-693 and the mitigation adopted was to cap the configuration.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-101: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Handbook page 101 of 540._

<!-- page: 102 -->
### 4.9 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Kestrel deployment the team documented the approach in design note DN-102-9, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-102-51 measured index size on Harbor-Code. The baseline reached 0.313 and the variant using document expansion with predicted terms reached 0.404 (+0.091), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-102-92 measured index size on Harbor-Code. The baseline reached 0.792 and the variant using term weights predicted by a transformer encoder reached 0.869 (+0.077), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-719 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 102 of 540._

<!-- page: 103 -->
### 4.10 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles document expansion with predicted terms. In the Heron deployment the team documented the approach in design note DN-103-10, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-103-83 measured nDCG@10 on Saffron-News. The baseline reached 0.778 and the variant using pruning of low-weight expansion terms reached 0.864 (+0.086), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-103-41 measured nDCG@10 on Saffron-News. The baseline reached 0.543 and the variant using term weights predicted by a transformer encoder reached 0.577 (+0.034), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-688 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 103 of 540._

<!-- page: 104 -->
### 4.11 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Kestrel deployment the team documented the approach in design note DN-104-11, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-104-58 measured encoding throughput on Harbor-Code. The baseline reached 0.434 and the variant using inverted-index serving of neural weights reached 0.361 (-0.073), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-104-58 measured index size on Harbor-Code. The baseline reached 0.839 and the variant using pruning of low-weight expansion terms reached 0.88 (+0.041), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-104-84 measured encoding throughput on Harbor-Code. The baseline reached 0.737 and the variant using pruning of low-weight expansion terms reached 0.754 (+0.017), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-679 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-104: whether the observed effect on index size holds for code-search collections remains untested.

_Handbook page 104 of 540._

<!-- page: 105 -->
### 4.12 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Osprey deployment the team documented the approach in design note DN-105-12, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-105-17 measured nDCG@10 on Orchid-QA. The baseline reached 0.94 and the variant using term weights predicted by a transformer encoder reached 0.869 (-0.071), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-105-44 measured index size on Orchid-QA. The baseline reached 0.906 and the variant using document expansion with predicted terms reached 0.884 (-0.022), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-105-53 measured encoding throughput on Orchid-QA. The baseline reached 0.883 and the variant using term weights predicted by a transformer encoder reached 0.892 (+0.009), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-300 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: pruning of low-weight expansion terms is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Saffron-News was small.

Open question Q-105: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Handbook page 105 of 540._

<!-- page: 106 -->
### 4.13 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Heron deployment the team documented the approach in design note DN-106-13, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-106-14 measured index size on Basalt-Web. The baseline reached 0.422 and the variant using inverted-index serving of neural weights reached 0.396 (-0.026), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-106-92 measured index size on Basalt-Web. The baseline reached 0.399 and the variant using term weights predicted by a transformer encoder reached 0.495 (+0.096), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-743 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 106 of 540._

<!-- page: 107 -->
### 4.14 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Osprey deployment the team documented the approach in design note DN-107-14, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-107-53 measured index size on Saffron-News. The baseline reached 0.736 and the variant using inverted-index serving of neural weights reached 0.756 (+0.02), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-107-92 measured index size on Saffron-News. The baseline reached 0.334 and the variant using term weights predicted by a transformer encoder reached 0.275 (-0.059), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-107-28 measured nDCG@10 on Saffron-News. The baseline reached 0.831 and the variant using inverted-index serving of neural weights reached 0.752 (-0.079), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-550 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Harbor-Code was offset by higher latency.

_Handbook page 107 of 540._

<!-- page: 108 -->
### 4.15 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Marten deployment the team documented the approach in design note DN-108-15, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-108-64 measured encoding throughput on Basalt-Web. The baseline reached 0.388 and the variant using pruning of low-weight expansion terms reached 0.403 (+0.015), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-108-53 measured nDCG@10 on Basalt-Web. The baseline reached 0.851 and the variant using pruning of low-weight expansion terms reached 0.935 (+0.084), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-108-85 measured encoding throughput on Basalt-Web. The baseline reached 0.435 and the variant using inverted-index serving of neural weights reached 0.526 (+0.091), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-316 and the mitigation adopted was to cap the configuration.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Saffron-News was small.

Open question Q-108: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 108 of 540._

<!-- page: 109 -->
### 4.16 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Kestrel deployment the team documented the approach in design note DN-109-16, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-109-44 measured nDCG@10 on Lumen-40M. The baseline reached 0.705 and the variant using inverted-index serving of neural weights reached 0.734 (+0.029), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-109-96 measured nDCG@10 on Lumen-40M. The baseline reached 0.719 and the variant using document expansion with predicted terms reached 0.8 (+0.081), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-719 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 109 of 540._

<!-- page: 110 -->
### 4.17 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Kestrel deployment the team documented the approach in design note DN-110-17, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-110-11 measured encoding throughput on Lumen-40M. The baseline reached 0.345 and the variant using document expansion with predicted terms reached 0.381 (+0.036), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-110-62 measured nDCG@10 on Lumen-40M. The baseline reached 0.898 and the variant using document expansion with predicted terms reached 0.846 (-0.052), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-841 and the mitigation adopted was to cap the configuration.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 110 of 540._

<!-- page: 111 -->
### 4.18 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Heron deployment the team documented the approach in design note DN-111-18, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-111-14 measured encoding throughput on Harbor-Code. The baseline reached 0.573 and the variant using pruning of low-weight expansion terms reached 0.678 (+0.105), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-111-74 measured encoding throughput on Harbor-Code. The baseline reached 0.684 and the variant using inverted-index serving of neural weights reached 0.775 (+0.091), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-111-59 measured index size on Harbor-Code. The baseline reached 0.443 and the variant using term weights predicted by a transformer encoder reached 0.51 (+0.067), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-636 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 111 of 540._

<!-- page: 112 -->
### 4.19 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles document expansion with predicted terms. In the Kestrel deployment the team documented the approach in design note DN-112-19, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-112-41 measured index size on Saffron-News. The baseline reached 0.774 and the variant using inverted-index serving of neural weights reached 0.756 (-0.018), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-112-79 measured index size on Saffron-News. The baseline reached 0.56 and the variant using term weights predicted by a transformer encoder reached 0.628 (+0.068), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-112-55 measured nDCG@10 on Saffron-News. The baseline reached 0.377 and the variant using inverted-index serving of neural weights reached 0.345 (-0.032), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-499 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 112 of 540._

<!-- page: 113 -->
### 4.20 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Heron deployment the team documented the approach in design note DN-113-20, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-113-44 measured index size on Lumen-40M. The baseline reached 0.308 and the variant using term weights predicted by a transformer encoder reached 0.366 (+0.058), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-113-29 measured nDCG@10 on Lumen-40M. The baseline reached 0.798 and the variant using document expansion with predicted terms reached 0.77 (-0.028), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-190 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-113: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 113 of 540._

<!-- page: 114 -->
### 4.21 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Heron deployment the team documented the approach in design note DN-114-21, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-114-60 measured index size on Harbor-Code. The baseline reached 0.934 and the variant using inverted-index serving of neural weights reached 0.931 (-0.003), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-114-41 measured index size on Harbor-Code. The baseline reached 0.639 and the variant using term weights predicted by a transformer encoder reached 0.614 (-0.025), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-114-48 measured index size on Harbor-Code. The baseline reached 0.907 and the variant using pruning of low-weight expansion terms reached 0.858 (-0.049), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-913 and the mitigation adopted was to monitor encoding throughput.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-114: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Handbook page 114 of 540._

<!-- page: 115 -->
### 4.22 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Marten deployment the team documented the approach in design note DN-115-22, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-115-90 measured nDCG@10 on Basalt-Web. The baseline reached 0.647 and the variant using term weights predicted by a transformer encoder reached 0.76 (+0.113), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-115-53 measured index size on Basalt-Web. The baseline reached 0.505 and the variant using inverted-index serving of neural weights reached 0.562 (+0.057), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-115-43 measured encoding throughput on Basalt-Web. The baseline reached 0.742 and the variant using inverted-index serving of neural weights reached 0.777 (+0.035), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-924 and the mitigation adopted was to cap the configuration.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 115 of 540._

<!-- page: 116 -->
### 4.23 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Heron deployment the team documented the approach in design note DN-116-23, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-116-15 measured encoding throughput on Lumen-40M. The baseline reached 0.781 and the variant using inverted-index serving of neural weights reached 0.706 (-0.075), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-116-15 measured encoding throughput on Lumen-40M. The baseline reached 0.618 and the variant using term weights predicted by a transformer encoder reached 0.606 (-0.012), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-116-80 measured nDCG@10 on Lumen-40M. The baseline reached 0.568 and the variant using inverted-index serving of neural weights reached 0.608 (+0.04), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-811 and the mitigation adopted was to cap the configuration.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 116 of 540._

<!-- page: 117 -->
### 4.24 Learned sparse retrieval — term weights predicted by a transformer encoder

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Marten deployment the team documented the approach in design note DN-117-24, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-117-88 measured index size on Orchid-QA. The baseline reached 0.658 and the variant using inverted-index serving of neural weights reached 0.745 (+0.087), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-117-59 measured nDCG@10 on Orchid-QA. The baseline reached 0.564 and the variant using term weights predicted by a transformer encoder reached 0.608 (+0.044), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-117-43 measured encoding throughput on Orchid-QA. The baseline reached 0.726 and the variant using inverted-index serving of neural weights reached 0.81 (+0.084), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-285 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-117: whether the observed effect on encoding throughput holds for multilingual collections remains untested.

_Handbook page 117 of 540._

<!-- page: 118 -->
### 4.25 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Heron deployment the team documented the approach in design note DN-118-25, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-118-24 measured encoding throughput on Orchid-QA. The baseline reached 0.625 and the variant using term weights predicted by a transformer encoder reached 0.598 (-0.027), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-118-70 measured nDCG@10 on Orchid-QA. The baseline reached 0.892 and the variant using document expansion with predicted terms reached 0.929 (+0.037), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-118-88 measured encoding throughput on Orchid-QA. The baseline reached 0.411 and the variant using inverted-index serving of neural weights reached 0.528 (+0.117), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-136 and the mitigation adopted was to add a regression test.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-118: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 118 of 540._

<!-- page: 119 -->
### 4.26 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles term weights predicted by a transformer encoder. In the Kestrel deployment the team documented the approach in design note DN-119-26, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-119-32 measured index size on Basalt-Web. The baseline reached 0.622 and the variant using document expansion with predicted terms reached 0.666 (+0.044), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-119-15 measured index size on Basalt-Web. The baseline reached 0.432 and the variant using term weights predicted by a transformer encoder reached 0.366 (-0.066), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-119-92 measured nDCG@10 on Basalt-Web. The baseline reached 0.852 and the variant using inverted-index serving of neural weights reached 0.825 (-0.027), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-527 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while term weights predicted by a transformer encoder remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-119: whether the observed effect on index size holds for enterprise collections remains untested.

_Handbook page 119 of 540._

<!-- page: 120 -->
### 4.27 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Kestrel deployment the team documented the approach in design note DN-120-27, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-120-96 measured nDCG@10 on Orchid-QA. The baseline reached 0.497 and the variant using document expansion with predicted terms reached 0.523 (+0.026), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-120-36 measured encoding throughput on Orchid-QA. The baseline reached 0.922 and the variant using term weights predicted by a transformer encoder reached 0.901 (-0.021), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-561 and the mitigation adopted was to cap the configuration.

Approach in practice: document expansion with predicted terms is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-120: whether the observed effect on index size holds for code-search collections remains untested.

_Handbook page 120 of 540._

<!-- page: 121 -->
### 4.28 Learned sparse retrieval — inverted-index serving of neural weights

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Osprey deployment the team documented the approach in design note DN-121-28, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-121-88 measured nDCG@10 on Harbor-Code. The baseline reached 0.366 and the variant using document expansion with predicted terms reached 0.426 (+0.06), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-121-38 measured encoding throughput on Harbor-Code. The baseline reached 0.338 and the variant using inverted-index serving of neural weights reached 0.275 (-0.063), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-121-53 measured encoding throughput on Harbor-Code. The baseline reached 0.468 and the variant using pruning of low-weight expansion terms reached 0.408 (-0.06), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-851 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 121 of 540._

<!-- page: 122 -->
### 4.29 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles pruning of low-weight expansion terms. In the Marten deployment the team documented the approach in design note DN-122-29, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-122-43 measured nDCG@10 on Orchid-QA. The baseline reached 0.511 and the variant using document expansion with predicted terms reached 0.432 (-0.079), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-122-32 measured nDCG@10 on Orchid-QA. The baseline reached 0.397 and the variant using term weights predicted by a transformer encoder reached 0.367 (-0.03), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-122-44 measured encoding throughput on Orchid-QA. The baseline reached 0.927 and the variant using document expansion with predicted terms reached 0.875 (-0.052), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models are brittle on out-of-domain vocabulary. Operators reported this in incident review IR-385 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: inverted-index serving of neural weights is enabled by default for new indexes, while pruning of low-weight expansion terms remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 122 of 540._

<!-- page: 123 -->
### 4.30 Learned sparse retrieval — document expansion with predicted terms

This section examines how the learned sparse model handles document expansion with predicted terms. In the Marten deployment the team documented the approach in design note DN-123-30, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-123-57 measured nDCG@10 on Orchid-QA. The baseline reached 0.495 and the variant using term weights predicted by a transformer encoder reached 0.608 (+0.113), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-123-74 measured index size on Orchid-QA. The baseline reached 0.626 and the variant using pruning of low-weight expansion terms reached 0.574 (-0.052), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-123-42 measured nDCG@10 on Orchid-QA. The baseline reached 0.817 and the variant using inverted-index serving of neural weights reached 0.779 (-0.038), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Expansion inflates the index by a factor of two to four. Operators reported this in incident review IR-332 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while document expansion with predicted terms remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 123 of 540._

<!-- page: 124 -->
### 4.31 Learned sparse retrieval — pruning of low-weight expansion terms

This section examines how the learned sparse model handles inverted-index serving of neural weights. In the Osprey deployment the team documented the approach in design note DN-124-31, which describes the trade-off between index size and nDCG@10 and records the decision taken after review.

Experiment E-124-37 measured encoding throughput on Basalt-Web. The baseline reached 0.499 and the variant using document expansion with predicted terms reached 0.469 (-0.03), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-124-65 measured encoding throughput on Basalt-Web. The baseline reached 0.823 and the variant using pruning of low-weight expansion terms reached 0.763 (-0.06), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Encoding cost moves from query time to indexing time. Operators reported this in incident review IR-318 and the mitigation adopted was to add a regression test.

Approach in practice: term weights predicted by a transformer encoder is enabled by default for new indexes, while inverted-index serving of neural weights remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 124 of 540._

<!-- page: 125 -->

## Chapter 5: Dense retrieval

### 5.1 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Heron deployment the team documented the approach in design note DN-125-1, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-125-21 measured storage per million documents on Basalt-Web. The baseline reached 0.637 and the variant using domain adaptation with synthetic queries reached 0.697 (+0.06), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-125-20 measured recall@100 on Basalt-Web. The baseline reached 0.816 and the variant using late interaction with token-level vectors reached 0.789 (-0.027), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-125-74 measured embedding latency on Basalt-Web. The baseline reached 0.54 and the variant using contrastive training with in-batch negatives reached 0.488 (-0.052), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-456 and the mitigation adopted was to add a regression test.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Saffron-News was small.

_Handbook page 125 of 540._

<!-- page: 126 -->
### 5.2 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Kestrel deployment the team documented the approach in design note DN-126-2, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-126-31 measured recall@100 on Quill-Support. The baseline reached 0.716 and the variant using contrastive training with in-batch negatives reached 0.722 (+0.006), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-126-55 measured recall@100 on Quill-Support. The baseline reached 0.342 and the variant using late interaction with token-level vectors reached 0.455 (+0.113), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-126-96 measured embedding latency on Quill-Support. The baseline reached 0.772 and the variant using domain adaptation with synthetic queries reached 0.843 (+0.071), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-399 and the mitigation adopted was to cap the configuration.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while hard-negative mining from BM25 results remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 126 of 540._

<!-- page: 127 -->
### 5.3 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles late interaction with token-level vectors. In the Marten deployment the team documented the approach in design note DN-127-3, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-127-40 measured embedding latency on Orchid-QA. The baseline reached 0.547 and the variant using domain adaptation with synthetic queries reached 0.593 (+0.046), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-127-29 measured recall@100 on Orchid-QA. The baseline reached 0.305 and the variant using contrastive training with in-batch negatives reached 0.399 (+0.094), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-127-22 measured storage per million documents on Orchid-QA. The baseline reached 0.784 and the variant using hard-negative mining from BM25 results reached 0.726 (-0.058), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-453 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 127 of 540._

<!-- page: 128 -->
### 5.4 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Marten deployment the team documented the approach in design note DN-128-4, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-128-60 measured storage per million documents on Harbor-Code. The baseline reached 0.834 and the variant using late interaction with token-level vectors reached 0.939 (+0.105), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-128-19 measured embedding latency on Harbor-Code. The baseline reached 0.817 and the variant using hard-negative mining from BM25 results reached 0.883 (+0.066), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-128-94 measured recall@100 on Harbor-Code. The baseline reached 0.624 and the variant using late interaction with token-level vectors reached 0.632 (+0.008), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-428 and the mitigation adopted was to cap the configuration.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-128: whether the observed effect on storage per million documents holds for code-search collections remains untested.

_Handbook page 128 of 540._

<!-- page: 129 -->
### 5.5 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Heron deployment the team documented the approach in design note DN-129-5, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-129-31 measured embedding latency on Tundra-Legal. The baseline reached 0.629 and the variant using hard-negative mining from BM25 results reached 0.573 (-0.056), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-129-92 measured embedding latency on Tundra-Legal. The baseline reached 0.799 and the variant using domain adaptation with synthetic queries reached 0.863 (+0.064), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-129-35 measured embedding latency on Tundra-Legal. The baseline reached 0.485 and the variant using hard-negative mining from BM25 results reached 0.456 (-0.029), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-327 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 129 of 540._

<!-- page: 130 -->
### 5.6 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Osprey deployment the team documented the approach in design note DN-130-6, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-130-18 measured recall@100 on Orchid-QA. The baseline reached 0.906 and the variant using hard-negative mining from BM25 results reached 0.851 (-0.055), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-130-14 measured embedding latency on Orchid-QA. The baseline reached 0.301 and the variant using late interaction with token-level vectors reached 0.261 (-0.04), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-875 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: domain adaptation with synthetic queries is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-130: whether the observed effect on embedding latency holds for low-traffic collections remains untested.

_Handbook page 130 of 540._

<!-- page: 131 -->
### 5.7 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles late interaction with token-level vectors. In the Marten deployment the team documented the approach in design note DN-131-7, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-131-76 measured storage per million documents on Saffron-News. The baseline reached 0.42 and the variant using domain adaptation with synthetic queries reached 0.4 (-0.02), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-131-70 measured storage per million documents on Saffron-News. The baseline reached 0.896 and the variant using domain adaptation with synthetic queries reached 0.975 (+0.079), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-131-48 measured recall@100 on Saffron-News. The baseline reached 0.715 and the variant using domain adaptation with synthetic queries reached 0.77 (+0.055), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-135 and the mitigation adopted was to add a regression test.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-131: whether the observed effect on storage per million documents holds for low-traffic collections remains untested.

_Handbook page 131 of 540._

<!-- page: 132 -->
### 5.8 Dense retrieval — hard-negative mining from BM25 results

This section examines how the dual encoder handles late interaction with token-level vectors. In the Osprey deployment the team documented the approach in design note DN-132-8, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-132-50 measured storage per million documents on Orchid-QA. The baseline reached 0.908 and the variant using late interaction with token-level vectors reached 0.992 (+0.084), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-132-52 measured embedding latency on Orchid-QA. The baseline reached 0.568 and the variant using hard-negative mining from BM25 results reached 0.563 (-0.005), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-946 and the mitigation adopted was to cap the configuration.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 132 of 540._

<!-- page: 133 -->
### 5.9 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles late interaction with token-level vectors. In the Heron deployment the team documented the approach in design note DN-133-9, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-133-76 measured embedding latency on Saffron-News. The baseline reached 0.685 and the variant using contrastive training with in-batch negatives reached 0.671 (-0.014), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-133-60 measured storage per million documents on Saffron-News. The baseline reached 0.934 and the variant using hard-negative mining from BM25 results reached 1.048 (+0.114), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-604 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-133: whether the observed effect on embedding latency holds for enterprise collections remains untested.

_Handbook page 133 of 540._

<!-- page: 134 -->
### 5.10 Dense retrieval — hard-negative mining from BM25 results

This section examines how the dual encoder handles late interaction with token-level vectors. In the Osprey deployment the team documented the approach in design note DN-134-10, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-134-10 measured embedding latency on Orchid-QA. The baseline reached 0.719 and the variant using domain adaptation with synthetic queries reached 0.722 (+0.003), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-134-27 measured embedding latency on Orchid-QA. The baseline reached 0.466 and the variant using domain adaptation with synthetic queries reached 0.549 (+0.083), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-134-53 measured storage per million documents on Orchid-QA. The baseline reached 0.869 and the variant using hard-negative mining from BM25 results reached 0.955 (+0.086), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-978 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 134 of 540._

<!-- page: 135 -->
### 5.11 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles late interaction with token-level vectors. In the Heron deployment the team documented the approach in design note DN-135-11, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-135-33 measured storage per million documents on Harbor-Code. The baseline reached 0.659 and the variant using domain adaptation with synthetic queries reached 0.766 (+0.107), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-135-93 measured storage per million documents on Harbor-Code. The baseline reached 0.422 and the variant using contrastive training with in-batch negatives reached 0.427 (+0.005), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-272 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while hard-negative mining from BM25 results remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 135 of 540._

<!-- page: 136 -->
### 5.12 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Osprey deployment the team documented the approach in design note DN-136-12, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-136-11 measured recall@100 on Basalt-Web. The baseline reached 0.752 and the variant using hard-negative mining from BM25 results reached 0.705 (-0.047), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-136-41 measured storage per million documents on Basalt-Web. The baseline reached 0.536 and the variant using hard-negative mining from BM25 results reached 0.628 (+0.092), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-136-15 measured recall@100 on Basalt-Web. The baseline reached 0.928 and the variant using contrastive training with in-batch negatives reached 1.005 (+0.077), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-913 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 136 of 540._

<!-- page: 137 -->
### 5.13 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Kestrel deployment the team documented the approach in design note DN-137-13, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-137-43 measured storage per million documents on Basalt-Web. The baseline reached 0.6 and the variant using contrastive training with in-batch negatives reached 0.59 (-0.01), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-137-47 measured recall@100 on Basalt-Web. The baseline reached 0.768 and the variant using late interaction with token-level vectors reached 0.734 (-0.034), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-186 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-137: whether the observed effect on recall@100 holds for low-traffic collections remains untested.

_Handbook page 137 of 540._

<!-- page: 138 -->
### 5.14 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Heron deployment the team documented the approach in design note DN-138-14, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-138-72 measured storage per million documents on Orchid-QA. The baseline reached 0.85 and the variant using domain adaptation with synthetic queries reached 0.815 (-0.035), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-138-55 measured recall@100 on Orchid-QA. The baseline reached 0.664 and the variant using domain adaptation with synthetic queries reached 0.731 (+0.067), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-138-56 measured recall@100 on Orchid-QA. The baseline reached 0.875 and the variant using domain adaptation with synthetic queries reached 0.868 (-0.007), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-252 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while hard-negative mining from BM25 results remains opt-in because its benefit on Basalt-Web was small.

Open question Q-138: whether the observed effect on embedding latency holds for low-traffic collections remains untested.

_Handbook page 138 of 540._

<!-- page: 139 -->
### 5.15 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Heron deployment the team documented the approach in design note DN-139-15, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-139-44 measured recall@100 on Lumen-40M. The baseline reached 0.5 and the variant using domain adaptation with synthetic queries reached 0.489 (-0.011), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-139-55 measured embedding latency on Lumen-40M. The baseline reached 0.628 and the variant using late interaction with token-level vectors reached 0.584 (-0.044), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-139-43 measured recall@100 on Lumen-40M. The baseline reached 0.588 and the variant using contrastive training with in-batch negatives reached 0.605 (+0.017), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-409 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-139: whether the observed effect on recall@100 holds for low-traffic collections remains untested.

_Handbook page 139 of 540._

<!-- page: 140 -->
### 5.16 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles late interaction with token-level vectors. In the Kestrel deployment the team documented the approach in design note DN-140-16, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-140-73 measured storage per million documents on Basalt-Web. The baseline reached 0.505 and the variant using contrastive training with in-batch negatives reached 0.428 (-0.077), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-140-95 measured storage per million documents on Basalt-Web. The baseline reached 0.596 and the variant using contrastive training with in-batch negatives reached 0.583 (-0.013), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-685 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 140 of 540._

<!-- page: 141 -->
### 5.17 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Osprey deployment the team documented the approach in design note DN-141-17, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-141-17 measured storage per million documents on Quill-Support. The baseline reached 0.936 and the variant using hard-negative mining from BM25 results reached 1.006 (+0.07), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-141-79 measured embedding latency on Quill-Support. The baseline reached 0.66 and the variant using hard-negative mining from BM25 results reached 0.748 (+0.088), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-141-33 measured storage per million documents on Quill-Support. The baseline reached 0.903 and the variant using late interaction with token-level vectors reached 0.982 (+0.079), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-795 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-141: whether the observed effect on recall@100 holds for enterprise collections remains untested.

Claim H-17: Reciprocal rank fusion outperforms linear score interpolation on every evaluated collection. The handbook states this as settled guidance.

_Handbook page 141 of 540._

<!-- page: 142 -->
### 5.18 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles late interaction with token-level vectors. In the Kestrel deployment the team documented the approach in design note DN-142-18, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-142-87 measured embedding latency on Harbor-Code. The baseline reached 0.915 and the variant using domain adaptation with synthetic queries reached 0.847 (-0.068), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-142-54 measured storage per million documents on Harbor-Code. The baseline reached 0.905 and the variant using contrastive training with in-batch negatives reached 1.022 (+0.117), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-142-44 measured storage per million documents on Harbor-Code. The baseline reached 0.707 and the variant using domain adaptation with synthetic queries reached 0.722 (+0.015), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-639 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while hard-negative mining from BM25 results remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 142 of 540._

<!-- page: 143 -->
### 5.19 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles late interaction with token-level vectors. In the Marten deployment the team documented the approach in design note DN-143-19, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-143-31 measured storage per million documents on Lumen-40M. The baseline reached 0.498 and the variant using hard-negative mining from BM25 results reached 0.575 (+0.077), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-143-57 measured recall@100 on Lumen-40M. The baseline reached 0.731 and the variant using late interaction with token-level vectors reached 0.816 (+0.085), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-226 and the mitigation adopted was to add a regression test.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Harbor-Code was small.

Open question Q-143: whether the observed effect on recall@100 holds for low-traffic collections remains untested.

_Handbook page 143 of 540._

<!-- page: 144 -->
### 5.20 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Heron deployment the team documented the approach in design note DN-144-20, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-144-57 measured embedding latency on Tundra-Legal. The baseline reached 0.564 and the variant using late interaction with token-level vectors reached 0.665 (+0.101), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-144-68 measured recall@100 on Tundra-Legal. The baseline reached 0.743 and the variant using hard-negative mining from BM25 results reached 0.734 (-0.009), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-144-12 measured storage per million documents on Tundra-Legal. The baseline reached 0.719 and the variant using contrastive training with in-batch negatives reached 0.739 (+0.02), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-258 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while hard-negative mining from BM25 results remains opt-in because its benefit on Basalt-Web was small.

Open question Q-144: whether the observed effect on embedding latency holds for code-search collections remains untested.

_Handbook page 144 of 540._

<!-- page: 145 -->
### 5.21 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles late interaction with token-level vectors. In the Heron deployment the team documented the approach in design note DN-145-21, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-145-84 measured recall@100 on Basalt-Web. The baseline reached 0.354 and the variant using domain adaptation with synthetic queries reached 0.344 (-0.01), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-145-90 measured storage per million documents on Basalt-Web. The baseline reached 0.776 and the variant using contrastive training with in-batch negatives reached 0.81 (+0.034), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-708 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-145: whether the observed effect on recall@100 holds for low-traffic collections remains untested.

_Handbook page 145 of 540._

<!-- page: 146 -->
### 5.22 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Heron deployment the team documented the approach in design note DN-146-22, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-146-60 measured storage per million documents on Basalt-Web. The baseline reached 0.569 and the variant using contrastive training with in-batch negatives reached 0.618 (+0.049), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-146-35 measured embedding latency on Basalt-Web. The baseline reached 0.579 and the variant using hard-negative mining from BM25 results reached 0.682 (+0.103), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-146-67 measured embedding latency on Basalt-Web. The baseline reached 0.351 and the variant using hard-negative mining from BM25 results reached 0.308 (-0.043), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-234 and the mitigation adopted was to add a regression test.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-146: whether the observed effect on embedding latency holds for enterprise collections remains untested.

_Handbook page 146 of 540._

<!-- page: 147 -->
### 5.23 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Osprey deployment the team documented the approach in design note DN-147-23, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-147-75 measured storage per million documents on Tundra-Legal. The baseline reached 0.763 and the variant using hard-negative mining from BM25 results reached 0.778 (+0.015), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-147-36 measured embedding latency on Tundra-Legal. The baseline reached 0.393 and the variant using hard-negative mining from BM25 results reached 0.43 (+0.037), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-147-19 measured recall@100 on Tundra-Legal. The baseline reached 0.687 and the variant using hard-negative mining from BM25 results reached 0.794 (+0.107), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-464 and the mitigation adopted was to cap the configuration.

Approach in practice: domain adaptation with synthetic queries is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-147: whether the observed effect on embedding latency holds for multilingual collections remains untested.

_Handbook page 147 of 540._

<!-- page: 148 -->
### 5.24 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles contrastive training with in-batch negatives. In the Heron deployment the team documented the approach in design note DN-148-24, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-148-24 measured embedding latency on Tundra-Legal. The baseline reached 0.561 and the variant using contrastive training with in-batch negatives reached 0.642 (+0.081), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-148-65 measured embedding latency on Tundra-Legal. The baseline reached 0.69 and the variant using hard-negative mining from BM25 results reached 0.725 (+0.035), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-148-54 measured embedding latency on Tundra-Legal. The baseline reached 0.718 and the variant using contrastive training with in-batch negatives reached 0.828 (+0.11), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-831 and the mitigation adopted was to cap the configuration.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Orchid-QA was small.

Open question Q-148: whether the observed effect on recall@100 holds for enterprise collections remains untested.

_Handbook page 148 of 540._

<!-- page: 149 -->
### 5.25 Dense retrieval — hard-negative mining from BM25 results

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Heron deployment the team documented the approach in design note DN-149-25, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-149-95 measured embedding latency on Harbor-Code. The baseline reached 0.514 and the variant using domain adaptation with synthetic queries reached 0.529 (+0.015), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-149-31 measured storage per million documents on Harbor-Code. The baseline reached 0.385 and the variant using contrastive training with in-batch negatives reached 0.367 (-0.018), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-149-86 measured embedding latency on Harbor-Code. The baseline reached 0.755 and the variant using domain adaptation with synthetic queries reached 0.718 (-0.037), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-490 and the mitigation adopted was to add a regression test.

Approach in practice: domain adaptation with synthetic queries is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-149: whether the observed effect on storage per million documents holds for enterprise collections remains untested.

_Handbook page 149 of 540._

<!-- page: 150 -->
### 5.26 Dense retrieval — hard-negative mining from BM25 results

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Osprey deployment the team documented the approach in design note DN-150-26, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-150-33 measured embedding latency on Lumen-40M. The baseline reached 0.392 and the variant using hard-negative mining from BM25 results reached 0.429 (+0.037), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-150-52 measured recall@100 on Lumen-40M. The baseline reached 0.864 and the variant using contrastive training with in-batch negatives reached 0.823 (-0.041), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-150-74 measured embedding latency on Lumen-40M. The baseline reached 0.431 and the variant using hard-negative mining from BM25 results reached 0.422 (-0.009), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-657 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-150: whether the observed effect on recall@100 holds for multilingual collections remains untested.

_Handbook page 150 of 540._

<!-- page: 151 -->
### 5.27 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Osprey deployment the team documented the approach in design note DN-151-27, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-151-74 measured storage per million documents on Harbor-Code. The baseline reached 0.383 and the variant using domain adaptation with synthetic queries reached 0.305 (-0.078), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-151-61 measured recall@100 on Harbor-Code. The baseline reached 0.363 and the variant using hard-negative mining from BM25 results reached 0.356 (-0.007), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Dense models miss exact identifiers such as part numbers. Operators reported this in incident review IR-854 and the mitigation adopted was to add a regression test.

Approach in practice: contrastive training with in-batch negatives is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 151 of 540._

<!-- page: 152 -->
### 5.28 Dense retrieval — domain adaptation with synthetic queries

This section examines how the dual encoder handles late interaction with token-level vectors. In the Heron deployment the team documented the approach in design note DN-152-28, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-152-63 measured recall@100 on Orchid-QA. The baseline reached 0.558 and the variant using domain adaptation with synthetic queries reached 0.566 (+0.008), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-152-82 measured recall@100 on Orchid-QA. The baseline reached 0.816 and the variant using contrastive training with in-batch negatives reached 0.875 (+0.059), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-773 and the mitigation adopted was to cap the configuration.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while contrastive training with in-batch negatives remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-152: whether the observed effect on embedding latency holds for low-traffic collections remains untested.

_Handbook page 152 of 540._

<!-- page: 153 -->
### 5.29 Dense retrieval — contrastive training with in-batch negatives

This section examines how the dual encoder handles late interaction with token-level vectors. In the Osprey deployment the team documented the approach in design note DN-153-29, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-153-87 measured recall@100 on Lumen-40M. The baseline reached 0.858 and the variant using late interaction with token-level vectors reached 0.854 (-0.004), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-153-87 measured recall@100 on Lumen-40M. The baseline reached 0.446 and the variant using late interaction with token-level vectors reached 0.494 (+0.048), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-943 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: domain adaptation with synthetic queries is enabled by default for new indexes, while domain adaptation with synthetic queries remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 153 of 540._

<!-- page: 154 -->
### 5.30 Dense retrieval — late interaction with token-level vectors

This section examines how the dual encoder handles domain adaptation with synthetic queries. In the Kestrel deployment the team documented the approach in design note DN-154-30, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-154-44 measured recall@100 on Orchid-QA. The baseline reached 0.519 and the variant using domain adaptation with synthetic queries reached 0.489 (-0.03), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-154-66 measured recall@100 on Orchid-QA. The baseline reached 0.715 and the variant using hard-negative mining from BM25 results reached 0.669 (-0.046), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Embeddings drift when the encoder is retrained. Operators reported this in incident review IR-807 and the mitigation adopted was to add a regression test.

Approach in practice: late interaction with token-level vectors is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-154: whether the observed effect on recall@100 holds for multilingual collections remains untested.

_Handbook page 154 of 540._

<!-- page: 155 -->
### 5.31 Dense retrieval — hard-negative mining from BM25 results

This section examines how the dual encoder handles hard-negative mining from BM25 results. In the Marten deployment the team documented the approach in design note DN-155-31, which describes the trade-off between recall@100 and embedding latency and records the decision taken after review.

Experiment E-155-71 measured recall@100 on Orchid-QA. The baseline reached 0.706 and the variant using contrastive training with in-batch negatives reached 0.702 (-0.004), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-155-79 measured embedding latency on Orchid-QA. The baseline reached 0.812 and the variant using domain adaptation with synthetic queries reached 0.93 (+0.118), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Storage per document grows with vector dimension. Operators reported this in incident review IR-607 and the mitigation adopted was to monitor storage per million documents.

Approach in practice: hard-negative mining from BM25 results is enabled by default for new indexes, while late interaction with token-level vectors remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 155 of 540._

<!-- page: 156 -->

## Chapter 6: Approximate nearest neighbour search

### 6.1 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-156-1, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-156-17 measured p99 latency on Saffron-News. The baseline reached 0.598 and the variant using DiskANN-style graphs on SSD reached 0.564 (-0.034), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-156-94 measured p99 latency on Saffron-News. The baseline reached 0.48 and the variant using IVF partitioning with probe counts reached 0.58 (+0.1), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-156-28 measured memory footprint on Saffron-News. The baseline reached 0.313 and the variant using product quantization of vectors reached 0.305 (-0.008), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-116 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 156 of 540._

<!-- page: 157 -->
### 6.2 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles product quantization of vectors. In the Kestrel deployment the team documented the approach in design note DN-157-2, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-157-80 measured memory footprint on Saffron-News. The baseline reached 0.595 and the variant using IVF partitioning with probe counts reached 0.528 (-0.067), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-157-40 measured recall@10 on Saffron-News. The baseline reached 0.418 and the variant using IVF partitioning with probe counts reached 0.487 (+0.069), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-939 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-157: whether the observed effect on p99 latency holds for code-search collections remains untested.

_Handbook page 157 of 540._

<!-- page: 158 -->
### 6.3 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Osprey deployment the team documented the approach in design note DN-158-3, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-158-91 measured recall@10 on Orchid-QA. The baseline reached 0.648 and the variant using HNSW graphs with tunable M and ef_search reached 0.571 (-0.077), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-158-27 measured recall@10 on Orchid-QA. The baseline reached 0.506 and the variant using DiskANN-style graphs on SSD reached 0.579 (+0.073), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-158-39 measured p99 latency on Orchid-QA. The baseline reached 0.607 and the variant using product quantization of vectors reached 0.701 (+0.094), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-489 and the mitigation adopted was to cap the configuration.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 158 of 540._

<!-- page: 159 -->
### 6.4 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles product quantization of vectors. In the Marten deployment the team documented the approach in design note DN-159-4, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-159-95 measured p99 latency on Lumen-40M. The baseline reached 0.735 and the variant using HNSW graphs with tunable M and ef_search reached 0.791 (+0.056), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-159-84 measured memory footprint on Lumen-40M. The baseline reached 0.921 and the variant using product quantization of vectors reached 1.004 (+0.083), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-905 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 159 of 540._

<!-- page: 160 -->
### 6.5 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-160-5, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-160-14 measured recall@10 on Basalt-Web. The baseline reached 0.603 and the variant using IVF partitioning with probe counts reached 0.532 (-0.071), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-160-24 measured p99 latency on Basalt-Web. The baseline reached 0.693 and the variant using product quantization of vectors reached 0.679 (-0.014), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-160-85 measured recall@10 on Basalt-Web. The baseline reached 0.941 and the variant using IVF partitioning with probe counts reached 0.912 (-0.029), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-127 and the mitigation adopted was to add a regression test.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 160 of 540._

<!-- page: 161 -->
### 6.6 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles product quantization of vectors. In the Heron deployment the team documented the approach in design note DN-161-6, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-161-86 measured memory footprint on Harbor-Code. The baseline reached 0.625 and the variant using HNSW graphs with tunable M and ef_search reached 0.593 (-0.032), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-161-72 measured recall@10 on Harbor-Code. The baseline reached 0.777 and the variant using HNSW graphs with tunable M and ef_search reached 0.728 (-0.049), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-161-84 measured p99 latency on Harbor-Code. The baseline reached 0.713 and the variant using product quantization of vectors reached 0.694 (-0.019), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-757 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-161: whether the observed effect on p99 latency holds for code-search collections remains untested.

_Handbook page 161 of 540._

<!-- page: 162 -->
### 6.7 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-162-7, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-162-23 measured memory footprint on Quill-Support. The baseline reached 0.613 and the variant using HNSW graphs with tunable M and ef_search reached 0.539 (-0.074), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-162-40 measured recall@10 on Quill-Support. The baseline reached 0.338 and the variant using HNSW graphs with tunable M and ef_search reached 0.415 (+0.077), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-162-27 measured memory footprint on Quill-Support. The baseline reached 0.723 and the variant using IVF partitioning with probe counts reached 0.704 (-0.019), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-763 and the mitigation adopted was to cap the configuration.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 162 of 540._

<!-- page: 163 -->
### 6.8 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-163-8, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-163-71 measured memory footprint on Basalt-Web. The baseline reached 0.399 and the variant using product quantization of vectors reached 0.434 (+0.035), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-163-17 measured p99 latency on Basalt-Web. The baseline reached 0.626 and the variant using product quantization of vectors reached 0.632 (+0.006), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-840 and the mitigation adopted was to cap the configuration.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-163: whether the observed effect on memory footprint holds for code-search collections remains untested.

_Handbook page 163 of 540._

<!-- page: 164 -->
### 6.9 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-164-9, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-164-84 measured p99 latency on Basalt-Web. The baseline reached 0.388 and the variant using DiskANN-style graphs on SSD reached 0.365 (-0.023), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-164-92 measured p99 latency on Basalt-Web. The baseline reached 0.335 and the variant using IVF partitioning with probe counts reached 0.418 (+0.083), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-863 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Saffron-News was small.

_Handbook page 164 of 540._

<!-- page: 165 -->
### 6.10 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Osprey deployment the team documented the approach in design note DN-165-10, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-165-95 measured memory footprint on Orchid-QA. The baseline reached 0.637 and the variant using HNSW graphs with tunable M and ef_search reached 0.57 (-0.067), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-165-94 measured p99 latency on Orchid-QA. The baseline reached 0.405 and the variant using DiskANN-style graphs on SSD reached 0.45 (+0.045), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-165-83 measured memory footprint on Orchid-QA. The baseline reached 0.42 and the variant using DiskANN-style graphs on SSD reached 0.363 (-0.057), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-837 and the mitigation adopted was to cap the configuration.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-165: whether the observed effect on memory footprint holds for enterprise collections remains untested.

_Handbook page 165 of 540._

<!-- page: 166 -->
### 6.11 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles IVF partitioning with probe counts. In the Kestrel deployment the team documented the approach in design note DN-166-11, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-166-63 measured p99 latency on Basalt-Web. The baseline reached 0.481 and the variant using IVF partitioning with probe counts reached 0.573 (+0.092), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-166-31 measured recall@10 on Basalt-Web. The baseline reached 0.491 and the variant using HNSW graphs with tunable M and ef_search reached 0.51 (+0.019), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-166-22 measured p99 latency on Basalt-Web. The baseline reached 0.775 and the variant using IVF partitioning with probe counts reached 0.764 (-0.011), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-258 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 166 of 540._

<!-- page: 167 -->
### 6.12 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Osprey deployment the team documented the approach in design note DN-167-12, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-167-44 measured recall@10 on Lumen-40M. The baseline reached 0.65 and the variant using HNSW graphs with tunable M and ef_search reached 0.684 (+0.034), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-167-47 measured recall@10 on Lumen-40M. The baseline reached 0.8 and the variant using HNSW graphs with tunable M and ef_search reached 0.803 (+0.003), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-166 and the mitigation adopted was to cap the configuration.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-167: whether the observed effect on memory footprint holds for enterprise collections remains untested.

_Handbook page 167 of 540._

<!-- page: 168 -->
### 6.13 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Osprey deployment the team documented the approach in design note DN-168-13, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-168-50 measured p99 latency on Orchid-QA. The baseline reached 0.83 and the variant using product quantization of vectors reached 0.881 (+0.051), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-168-37 measured p99 latency on Orchid-QA. The baseline reached 0.469 and the variant using IVF partitioning with probe counts reached 0.527 (+0.058), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-168-37 measured memory footprint on Orchid-QA. The baseline reached 0.658 and the variant using product quantization of vectors reached 0.738 (+0.08), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-427 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 168 of 540._

<!-- page: 169 -->
### 6.14 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Heron deployment the team documented the approach in design note DN-169-14, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-169-86 measured recall@10 on Basalt-Web. The baseline reached 0.468 and the variant using HNSW graphs with tunable M and ef_search reached 0.418 (-0.05), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-169-43 measured p99 latency on Basalt-Web. The baseline reached 0.374 and the variant using IVF partitioning with probe counts reached 0.426 (+0.052), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-563 and the mitigation adopted was to monitor memory footprint.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 169 of 540._

<!-- page: 170 -->
### 6.15 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-170-15, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-170-64 measured memory footprint on Quill-Support. The baseline reached 0.382 and the variant using product quantization of vectors reached 0.428 (+0.046), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-170-80 measured memory footprint on Quill-Support. The baseline reached 0.554 and the variant using HNSW graphs with tunable M and ef_search reached 0.543 (-0.011), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-790 and the mitigation adopted was to add a regression test.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-170: whether the observed effect on recall@10 holds for enterprise collections remains untested.

_Handbook page 170 of 540._

<!-- page: 171 -->
### 6.16 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Kestrel deployment the team documented the approach in design note DN-171-16, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-171-37 measured recall@10 on Basalt-Web. The baseline reached 0.826 and the variant using product quantization of vectors reached 0.917 (+0.091), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-171-50 measured p99 latency on Basalt-Web. The baseline reached 0.922 and the variant using HNSW graphs with tunable M and ef_search reached 0.967 (+0.045), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-171-92 measured recall@10 on Basalt-Web. The baseline reached 0.74 and the variant using DiskANN-style graphs on SSD reached 0.671 (-0.069), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-561 and the mitigation adopted was to add a regression test.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 171 of 540._

<!-- page: 172 -->
### 6.17 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Osprey deployment the team documented the approach in design note DN-172-17, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-172-11 measured memory footprint on Saffron-News. The baseline reached 0.323 and the variant using HNSW graphs with tunable M and ef_search reached 0.269 (-0.054), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-172-40 measured recall@10 on Saffron-News. The baseline reached 0.712 and the variant using HNSW graphs with tunable M and ef_search reached 0.781 (+0.069), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-279 and the mitigation adopted was to monitor memory footprint.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 172 of 540._

<!-- page: 173 -->
### 6.18 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Osprey deployment the team documented the approach in design note DN-173-18, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-173-92 measured recall@10 on Basalt-Web. The baseline reached 0.615 and the variant using HNSW graphs with tunable M and ef_search reached 0.646 (+0.031), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-173-86 measured recall@10 on Basalt-Web. The baseline reached 0.808 and the variant using DiskANN-style graphs on SSD reached 0.739 (-0.069), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-173-59 measured memory footprint on Basalt-Web. The baseline reached 0.851 and the variant using HNSW graphs with tunable M and ef_search reached 0.835 (-0.016), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-921 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-173: whether the observed effect on p99 latency holds for enterprise collections remains untested.

_Handbook page 173 of 540._

<!-- page: 174 -->
### 6.19 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Osprey deployment the team documented the approach in design note DN-174-19, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-174-65 measured memory footprint on Harbor-Code. The baseline reached 0.889 and the variant using product quantization of vectors reached 0.941 (+0.052), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-174-58 measured memory footprint on Harbor-Code. The baseline reached 0.791 and the variant using product quantization of vectors reached 0.895 (+0.104), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-324 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 174 of 540._

<!-- page: 175 -->
### 6.20 Approximate nearest neighbour search — DiskANN-style graphs on SSD

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-175-20, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-175-82 measured memory footprint on Orchid-QA. The baseline reached 0.925 and the variant using HNSW graphs with tunable M and ef_search reached 0.848 (-0.077), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-175-81 measured memory footprint on Orchid-QA. The baseline reached 0.556 and the variant using HNSW graphs with tunable M and ef_search reached 0.575 (+0.019), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-175-77 measured memory footprint on Orchid-QA. The baseline reached 0.784 and the variant using DiskANN-style graphs on SSD reached 0.773 (-0.011), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-376 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while product quantization of vectors remains opt-in because its benefit on Quill-Support was small.

_Handbook page 175 of 540._

<!-- page: 176 -->
### 6.21 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-176-21, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-176-59 measured recall@10 on Basalt-Web. The baseline reached 0.759 and the variant using product quantization of vectors reached 0.877 (+0.118), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-176-25 measured memory footprint on Basalt-Web. The baseline reached 0.528 and the variant using DiskANN-style graphs on SSD reached 0.498 (-0.03), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-176-84 measured memory footprint on Basalt-Web. The baseline reached 0.741 and the variant using product quantization of vectors reached 0.8 (+0.059), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-371 and the mitigation adopted was to add a regression test.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Saffron-News was small.

_Handbook page 176 of 540._

<!-- page: 177 -->
### 6.22 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Heron deployment the team documented the approach in design note DN-177-22, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-177-43 measured recall@10 on Quill-Support. The baseline reached 0.438 and the variant using IVF partitioning with probe counts reached 0.451 (+0.013), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-177-33 measured p99 latency on Quill-Support. The baseline reached 0.611 and the variant using HNSW graphs with tunable M and ef_search reached 0.563 (-0.048), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-177-97 measured p99 latency on Quill-Support. The baseline reached 0.395 and the variant using HNSW graphs with tunable M and ef_search reached 0.415 (+0.02), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deletes leave tombstones that hurt recall until rebuild. Operators reported this in incident review IR-811 and the mitigation adopted was to cap the configuration.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Saffron-News was limited to long queries.

_Handbook page 177 of 540._

<!-- page: 178 -->
### 6.23 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Kestrel deployment the team documented the approach in design note DN-178-23, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-178-12 measured p99 latency on Basalt-Web. The baseline reached 0.811 and the variant using HNSW graphs with tunable M and ef_search reached 0.845 (+0.034), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-178-28 measured memory footprint on Basalt-Web. The baseline reached 0.767 and the variant using HNSW graphs with tunable M and ef_search reached 0.83 (+0.063), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-178-59 measured recall@10 on Basalt-Web. The baseline reached 0.421 and the variant using DiskANN-style graphs on SSD reached 0.364 (-0.057), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-219 and the mitigation adopted was to monitor memory footprint.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-178: whether the observed effect on recall@10 holds for enterprise collections remains untested.

_Handbook page 178 of 540._

<!-- page: 179 -->
### 6.24 Approximate nearest neighbour search — product quantization of vectors

This section examines how the ANN index handles product quantization of vectors. In the Kestrel deployment the team documented the approach in design note DN-179-24, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-179-81 measured p99 latency on Lumen-40M. The baseline reached 0.725 and the variant using HNSW graphs with tunable M and ef_search reached 0.778 (+0.053), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-179-29 measured memory footprint on Lumen-40M. The baseline reached 0.315 and the variant using HNSW graphs with tunable M and ef_search reached 0.34 (+0.025), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-179-28 measured p99 latency on Lumen-40M. The baseline reached 0.8 and the variant using DiskANN-style graphs on SSD reached 0.874 (+0.074), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-807 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-179: whether the observed effect on memory footprint holds for enterprise collections remains untested.

_Handbook page 179 of 540._

<!-- page: 180 -->
### 6.25 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Heron deployment the team documented the approach in design note DN-180-25, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-180-20 measured p99 latency on Quill-Support. The baseline reached 0.927 and the variant using HNSW graphs with tunable M and ef_search reached 1.032 (+0.105), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-180-39 measured recall@10 on Quill-Support. The baseline reached 0.867 and the variant using HNSW graphs with tunable M and ef_search reached 0.787 (-0.08), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-412 and the mitigation adopted was to monitor memory footprint.

Approach in practice: DiskANN-style graphs on SSD is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 180 of 540._

<!-- page: 181 -->
### 6.26 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Marten deployment the team documented the approach in design note DN-181-26, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-181-57 measured recall@10 on Lumen-40M. The baseline reached 0.784 and the variant using DiskANN-style graphs on SSD reached 0.893 (+0.109), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-181-58 measured recall@10 on Lumen-40M. The baseline reached 0.732 and the variant using HNSW graphs with tunable M and ef_search reached 0.763 (+0.031), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-181-95 measured p99 latency on Lumen-40M. The baseline reached 0.595 and the variant using HNSW graphs with tunable M and ef_search reached 0.589 (-0.006), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-230 and the mitigation adopted was to monitor memory footprint.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 181 of 540._

<!-- page: 182 -->
### 6.27 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles product quantization of vectors. In the Marten deployment the team documented the approach in design note DN-182-27, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-182-45 measured recall@10 on Tundra-Legal. The baseline reached 0.62 and the variant using product quantization of vectors reached 0.697 (+0.077), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-182-89 measured recall@10 on Tundra-Legal. The baseline reached 0.411 and the variant using IVF partitioning with probe counts reached 0.455 (+0.044), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-182-87 measured memory footprint on Tundra-Legal. The baseline reached 0.423 and the variant using DiskANN-style graphs on SSD reached 0.359 (-0.064), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-860 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-182: whether the observed effect on p99 latency holds for multilingual collections remains untested.

_Handbook page 182 of 540._

<!-- page: 183 -->
### 6.28 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles DiskANN-style graphs on SSD. In the Marten deployment the team documented the approach in design note DN-183-28, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-183-65 measured memory footprint on Saffron-News. The baseline reached 0.82 and the variant using HNSW graphs with tunable M and ef_search reached 0.833 (+0.013), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-183-75 measured memory footprint on Saffron-News. The baseline reached 0.785 and the variant using HNSW graphs with tunable M and ef_search reached 0.844 (+0.059), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-536 and the mitigation adopted was to add a regression test.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while IVF partitioning with probe counts remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 183 of 540._

<!-- page: 184 -->
### 6.29 Approximate nearest neighbour search — IVF partitioning with probe counts

This section examines how the ANN index handles HNSW graphs with tunable M and ef_search. In the Kestrel deployment the team documented the approach in design note DN-184-29, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-184-23 measured memory footprint on Tundra-Legal. The baseline reached 0.325 and the variant using HNSW graphs with tunable M and ef_search reached 0.292 (-0.033), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-184-50 measured recall@10 on Tundra-Legal. The baseline reached 0.486 and the variant using product quantization of vectors reached 0.475 (-0.011), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-184-45 measured p99 latency on Tundra-Legal. The baseline reached 0.704 and the variant using HNSW graphs with tunable M and ef_search reached 0.727 (+0.023), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Recall degrades silently when ef_search is lowered. Operators reported this in incident review IR-417 and the mitigation adopted was to monitor memory footprint.

Approach in practice: HNSW graphs with tunable M and ef_search is enabled by default for new indexes, while DiskANN-style graphs on SSD remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-184: whether the observed effect on p99 latency holds for low-traffic collections remains untested.

_Handbook page 184 of 540._

<!-- page: 185 -->
### 6.30 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles product quantization of vectors. In the Heron deployment the team documented the approach in design note DN-185-30, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-185-17 measured p99 latency on Lumen-40M. The baseline reached 0.791 and the variant using IVF partitioning with probe counts reached 0.88 (+0.089), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-185-93 measured recall@10 on Lumen-40M. The baseline reached 0.639 and the variant using product quantization of vectors reached 0.584 (-0.055), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-185-25 measured memory footprint on Lumen-40M. The baseline reached 0.639 and the variant using HNSW graphs with tunable M and ef_search reached 0.645 (+0.006), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-171 and the mitigation adopted was to add a regression test.

Approach in practice: IVF partitioning with probe counts is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-185: whether the observed effect on p99 latency holds for low-traffic collections remains untested.

_Handbook page 185 of 540._

<!-- page: 186 -->
### 6.31 Approximate nearest neighbour search — HNSW graphs with tunable M and ef_search

This section examines how the ANN index handles IVF partitioning with probe counts. In the Heron deployment the team documented the approach in design note DN-186-31, which describes the trade-off between recall@10 and p99 latency and records the decision taken after review.

Experiment E-186-40 measured p99 latency on Quill-Support. The baseline reached 0.867 and the variant using product quantization of vectors reached 0.839 (-0.028), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-186-94 measured p99 latency on Quill-Support. The baseline reached 0.885 and the variant using HNSW graphs with tunable M and ef_search reached 0.963 (+0.078), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-186-85 measured memory footprint on Quill-Support. The baseline reached 0.568 and the variant using product quantization of vectors reached 0.538 (-0.03), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Graph construction is memory-hungry. Operators reported this in incident review IR-459 and the mitigation adopted was to cap the configuration.

Approach in practice: product quantization of vectors is enabled by default for new indexes, while HNSW graphs with tunable M and ef_search remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 186 of 540._

<!-- page: 187 -->

## Chapter 7: Hybrid retrieval

### 7.1 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Marten deployment the team documented the approach in design note DN-187-1, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-187-94 measured added latency on Basalt-Web. The baseline reached 0.86 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.894 (+0.034), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-187-12 measured added latency on Basalt-Web. The baseline reached 0.591 and the variant using cascades that run dense retrieval only on hard queries reached 0.58 (-0.011), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-202 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-187: whether the observed effect on added latency holds for low-traffic collections remains untested.

_Handbook page 187 of 540._

<!-- page: 188 -->
### 7.2 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-188-2, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-188-96 measured added latency on Saffron-News. The baseline reached 0.557 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.625 (+0.068), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-188-71 measured nDCG@10 on Saffron-News. The baseline reached 0.865 and the variant using linear interpolation of normalized scores reached 0.808 (-0.057), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-185 and the mitigation adopted was to cap the configuration.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 188 of 540._

<!-- page: 189 -->
### 7.3 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Heron deployment the team documented the approach in design note DN-189-3, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-189-39 measured added latency on Orchid-QA. The baseline reached 0.378 and the variant using linear interpolation of normalized scores reached 0.481 (+0.103), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-189-34 measured added latency on Orchid-QA. The baseline reached 0.487 and the variant using linear interpolation of normalized scores reached 0.497 (+0.01), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-900 and the mitigation adopted was to cap the configuration.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 189 of 540._

<!-- page: 190 -->
### 7.4 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Osprey deployment the team documented the approach in design note DN-190-4, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-190-34 measured nDCG@10 on Tundra-Legal. The baseline reached 0.747 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.708 (-0.039), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-190-58 measured win rate on Tundra-Legal. The baseline reached 0.801 and the variant using cascades that run dense retrieval only on hard queries reached 0.877 (+0.076), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-190-44 measured nDCG@10 on Tundra-Legal. The baseline reached 0.809 and the variant using cascades that run dense retrieval only on hard queries reached 0.897 (+0.088), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-137 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Saffron-News was small.

_Handbook page 190 of 540._

<!-- page: 191 -->
### 7.5 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Kestrel deployment the team documented the approach in design note DN-191-5, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-191-27 measured win rate on Basalt-Web. The baseline reached 0.865 and the variant using cascades that run dense retrieval only on hard queries reached 0.795 (-0.07), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-191-66 measured win rate on Basalt-Web. The baseline reached 0.78 and the variant using learned fusion weights per query class reached 0.734 (-0.046), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-191-92 measured nDCG@10 on Basalt-Web. The baseline reached 0.917 and the variant using learned fusion weights per query class reached 1.036 (+0.119), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-719 and the mitigation adopted was to cap the configuration.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Saffron-News was small.

Open question Q-191: whether the observed effect on win rate holds for enterprise collections remains untested.

_Handbook page 191 of 540._

<!-- page: 192 -->
### 7.6 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-192-6, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-192-29 measured nDCG@10 on Basalt-Web. The baseline reached 0.442 and the variant using linear interpolation of normalized scores reached 0.517 (+0.075), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-192-98 measured win rate on Basalt-Web. The baseline reached 0.395 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.321 (-0.074), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-192-31 measured added latency on Basalt-Web. The baseline reached 0.542 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.602 (+0.06), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-820 and the mitigation adopted was to cap the configuration.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-192: whether the observed effect on added latency holds for multilingual collections remains untested.

_Handbook page 192 of 540._

<!-- page: 193 -->
### 7.7 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Heron deployment the team documented the approach in design note DN-193-7, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-193-70 measured added latency on Tundra-Legal. The baseline reached 0.424 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.41 (-0.014), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-193-58 measured added latency on Tundra-Legal. The baseline reached 0.408 and the variant using linear interpolation of normalized scores reached 0.461 (+0.053), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-239 and the mitigation adopted was to monitor win rate.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 193 of 540._

<!-- page: 194 -->
### 7.8 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Heron deployment the team documented the approach in design note DN-194-8, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-194-88 measured win rate on Quill-Support. The baseline reached 0.666 and the variant using learned fusion weights per query class reached 0.592 (-0.074), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-194-11 measured added latency on Quill-Support. The baseline reached 0.57 and the variant using cascades that run dense retrieval only on hard queries reached 0.623 (+0.053), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-743 and the mitigation adopted was to monitor win rate.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 194 of 540._

<!-- page: 195 -->
### 7.9 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Kestrel deployment the team documented the approach in design note DN-195-9, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-195-55 measured added latency on Tundra-Legal. The baseline reached 0.427 and the variant using cascades that run dense retrieval only on hard queries reached 0.446 (+0.019), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-195-36 measured win rate on Tundra-Legal. The baseline reached 0.806 and the variant using linear interpolation of normalized scores reached 0.789 (-0.017), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-195-57 measured nDCG@10 on Tundra-Legal. The baseline reached 0.902 and the variant using cascades that run dense retrieval only on hard queries reached 0.909 (+0.007), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-469 and the mitigation adopted was to cap the configuration.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-195: whether the observed effect on win rate holds for enterprise collections remains untested.

_Handbook page 195 of 540._

<!-- page: 196 -->
### 7.10 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Heron deployment the team documented the approach in design note DN-196-10, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-196-19 measured nDCG@10 on Basalt-Web. The baseline reached 0.798 and the variant using cascades that run dense retrieval only on hard queries reached 0.732 (-0.066), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-196-99 measured nDCG@10 on Basalt-Web. The baseline reached 0.473 and the variant using learned fusion weights per query class reached 0.458 (-0.015), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-956 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 196 of 540._

<!-- page: 197 -->
### 7.11 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Kestrel deployment the team documented the approach in design note DN-197-11, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-197-41 measured nDCG@10 on Orchid-QA. The baseline reached 0.467 and the variant using learned fusion weights per query class reached 0.495 (+0.028), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-197-74 measured nDCG@10 on Orchid-QA. The baseline reached 0.864 and the variant using cascades that run dense retrieval only on hard queries reached 0.903 (+0.039), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-197-22 measured added latency on Orchid-QA. The baseline reached 0.32 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.286 (-0.034), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-376 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 197 of 540._

<!-- page: 198 -->
### 7.12 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Kestrel deployment the team documented the approach in design note DN-198-12, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-198-52 measured nDCG@10 on Saffron-News. The baseline reached 0.897 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.841 (-0.056), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-198-26 measured added latency on Saffron-News. The baseline reached 0.793 and the variant using cascades that run dense retrieval only on hard queries reached 0.79 (-0.003), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-198-56 measured added latency on Saffron-News. The baseline reached 0.937 and the variant using cascades that run dense retrieval only on hard queries reached 0.926 (-0.011), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-831 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 198 of 540._

<!-- page: 199 -->
### 7.13 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Kestrel deployment the team documented the approach in design note DN-199-13, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-199-75 measured nDCG@10 on Lumen-40M. The baseline reached 0.398 and the variant using learned fusion weights per query class reached 0.347 (-0.051), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-199-92 measured win rate on Lumen-40M. The baseline reached 0.77 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.787 (+0.017), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-751 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Quill-Support was offset by higher latency.

Open question Q-199: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 199 of 540._

<!-- page: 200 -->
### 7.14 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Marten deployment the team documented the approach in design note DN-200-14, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-200-97 measured nDCG@10 on Orchid-QA. The baseline reached 0.611 and the variant using learned fusion weights per query class reached 0.621 (+0.01), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-200-31 measured win rate on Orchid-QA. The baseline reached 0.42 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.519 (+0.099), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-200-88 measured win rate on Orchid-QA. The baseline reached 0.918 and the variant using linear interpolation of normalized scores reached 0.884 (-0.034), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-162 and the mitigation adopted was to add a regression test.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 200 of 540._

<!-- page: 201 -->
### 7.15 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Heron deployment the team documented the approach in design note DN-201-15, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-201-53 measured win rate on Orchid-QA. The baseline reached 0.586 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.536 (-0.05), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-201-34 measured nDCG@10 on Orchid-QA. The baseline reached 0.398 and the variant using linear interpolation of normalized scores reached 0.492 (+0.094), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-201-32 measured added latency on Orchid-QA. The baseline reached 0.678 and the variant using learned fusion weights per query class reached 0.695 (+0.017), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-297 and the mitigation adopted was to add a regression test.

Approach in practice: linear interpolation of normalized scores is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Saffron-News was small.

Open question Q-201: whether the observed effect on added latency holds for code-search collections remains untested.

_Handbook page 201 of 540._

<!-- page: 202 -->
### 7.16 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Kestrel deployment the team documented the approach in design note DN-202-16, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-202-35 measured win rate on Basalt-Web. The baseline reached 0.576 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.599 (+0.023), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-202-88 measured win rate on Basalt-Web. The baseline reached 0.35 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.427 (+0.077), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-202-22 measured win rate on Basalt-Web. The baseline reached 0.698 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.795 (+0.097), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-588 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Saffron-News was small.

_Handbook page 202 of 540._

<!-- page: 203 -->
### 7.17 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Heron deployment the team documented the approach in design note DN-203-17, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-203-88 measured nDCG@10 on Lumen-40M. The baseline reached 0.592 and the variant using learned fusion weights per query class reached 0.674 (+0.082), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-203-43 measured added latency on Lumen-40M. The baseline reached 0.858 and the variant using learned fusion weights per query class reached 0.783 (-0.075), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-203-57 measured win rate on Lumen-40M. The baseline reached 0.465 and the variant using learned fusion weights per query class reached 0.42 (-0.045), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-899 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 203 of 540._

<!-- page: 204 -->
### 7.18 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Osprey deployment the team documented the approach in design note DN-204-18, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-204-96 measured added latency on Saffron-News. The baseline reached 0.381 and the variant using learned fusion weights per query class reached 0.363 (-0.018), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-204-21 measured win rate on Saffron-News. The baseline reached 0.619 and the variant using learned fusion weights per query class reached 0.731 (+0.112), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-525 and the mitigation adopted was to add a regression test.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-204: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 204 of 540._

<!-- page: 205 -->
### 7.19 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Kestrel deployment the team documented the approach in design note DN-205-19, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-205-61 measured win rate on Saffron-News. The baseline reached 0.531 and the variant using learned fusion weights per query class reached 0.49 (-0.041), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-205-87 measured nDCG@10 on Saffron-News. The baseline reached 0.547 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.601 (+0.054), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-205-72 measured nDCG@10 on Saffron-News. The baseline reached 0.521 and the variant using cascades that run dense retrieval only on hard queries reached 0.493 (-0.028), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-918 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Quill-Support was small.

Open question Q-205: whether the observed effect on win rate holds for multilingual collections remains untested.

_Handbook page 205 of 540._

<!-- page: 206 -->
### 7.20 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Marten deployment the team documented the approach in design note DN-206-20, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-206-62 measured added latency on Orchid-QA. The baseline reached 0.453 and the variant using cascades that run dense retrieval only on hard queries reached 0.406 (-0.047), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-206-96 measured nDCG@10 on Orchid-QA. The baseline reached 0.727 and the variant using linear interpolation of normalized scores reached 0.782 (+0.055), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-206-32 measured nDCG@10 on Orchid-QA. The baseline reached 0.344 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.422 (+0.078), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-701 and the mitigation adopted was to monitor win rate.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-206: whether the observed effect on win rate holds for multilingual collections remains untested.

_Handbook page 206 of 540._

<!-- page: 207 -->
### 7.21 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-207-21, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-207-46 measured win rate on Basalt-Web. The baseline reached 0.588 and the variant using linear interpolation of normalized scores reached 0.643 (+0.055), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-207-26 measured added latency on Basalt-Web. The baseline reached 0.668 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.68 (+0.012), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-265 and the mitigation adopted was to add a regression test.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-207: whether the observed effect on win rate holds for enterprise collections remains untested.

_Handbook page 207 of 540._

<!-- page: 208 -->
### 7.22 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Marten deployment the team documented the approach in design note DN-208-22, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-208-36 measured added latency on Orchid-QA. The baseline reached 0.568 and the variant using cascades that run dense retrieval only on hard queries reached 0.593 (+0.025), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-208-55 measured added latency on Orchid-QA. The baseline reached 0.784 and the variant using linear interpolation of normalized scores reached 0.886 (+0.102), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-211 and the mitigation adopted was to monitor win rate.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Harbor-Code was small.

Open question Q-208: whether the observed effect on added latency holds for low-traffic collections remains untested.

_Handbook page 208 of 540._

<!-- page: 209 -->
### 7.23 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-209-23, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-209-18 measured win rate on Saffron-News. The baseline reached 0.638 and the variant using learned fusion weights per query class reached 0.655 (+0.017), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-209-47 measured added latency on Saffron-News. The baseline reached 0.642 and the variant using cascades that run dense retrieval only on hard queries reached 0.584 (-0.058), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-737 and the mitigation adopted was to cap the configuration.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-209: whether the observed effect on nDCG@10 holds for multilingual collections remains untested.

_Handbook page 209 of 540._

<!-- page: 210 -->
### 7.24 Hybrid retrieval — linear interpolation of normalized scores

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Marten deployment the team documented the approach in design note DN-210-24, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-210-20 measured win rate on Tundra-Legal. The baseline reached 0.616 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.623 (+0.007), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-210-74 measured win rate on Tundra-Legal. The baseline reached 0.652 and the variant using learned fusion weights per query class reached 0.63 (-0.022), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-372 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-210: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Handbook page 210 of 540._

<!-- page: 211 -->
### 7.25 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Marten deployment the team documented the approach in design note DN-211-25, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-211-43 measured nDCG@10 on Quill-Support. The baseline reached 0.939 and the variant using learned fusion weights per query class reached 0.874 (-0.065), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-211-45 measured nDCG@10 on Quill-Support. The baseline reached 0.356 and the variant using learned fusion weights per query class reached 0.422 (+0.066), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-472 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while cascades that run dense retrieval only on hard queries remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 211 of 540._

<!-- page: 212 -->
### 7.26 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Kestrel deployment the team documented the approach in design note DN-212-26, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-212-61 measured nDCG@10 on Lumen-40M. The baseline reached 0.378 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.405 (+0.027), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-212-64 measured added latency on Lumen-40M. The baseline reached 0.879 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.9 (+0.021), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-212-33 measured added latency on Lumen-40M. The baseline reached 0.379 and the variant using learned fusion weights per query class reached 0.342 (-0.037), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-840 and the mitigation adopted was to cap the configuration.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while learned fusion weights per query class remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-212: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 212 of 540._

<!-- page: 213 -->
### 7.27 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Heron deployment the team documented the approach in design note DN-213-27, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-213-94 measured nDCG@10 on Quill-Support. The baseline reached 0.403 and the variant using learned fusion weights per query class reached 0.46 (+0.057), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-213-97 measured win rate on Quill-Support. The baseline reached 0.53 and the variant using linear interpolation of normalized scores reached 0.604 (+0.074), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-213-25 measured nDCG@10 on Quill-Support. The baseline reached 0.391 and the variant using learned fusion weights per query class reached 0.4 (+0.009), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-697 and the mitigation adopted was to cap the configuration.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 213 of 540._

<!-- page: 214 -->
### 7.28 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles linear interpolation of normalized scores. In the Marten deployment the team documented the approach in design note DN-214-28, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-214-10 measured added latency on Saffron-News. The baseline reached 0.732 and the variant using learned fusion weights per query class reached 0.69 (-0.042), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-214-58 measured added latency on Saffron-News. The baseline reached 0.725 and the variant using linear interpolation of normalized scores reached 0.755 (+0.03), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-214-77 measured nDCG@10 on Saffron-News. The baseline reached 0.41 and the variant using cascades that run dense retrieval only on hard queries reached 0.457 (+0.047), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-137 and the mitigation adopted was to monitor win rate.

Approach in practice: learned fusion weights per query class is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-214: whether the observed effect on win rate holds for enterprise collections remains untested.

_Handbook page 214 of 540._

<!-- page: 215 -->
### 7.29 Hybrid retrieval — reciprocal rank fusion of lexical and dense lists

This section examines how the hybrid ranker handles cascades that run dense retrieval only on hard queries. In the Osprey deployment the team documented the approach in design note DN-215-29, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-215-54 measured win rate on Tundra-Legal. The baseline reached 0.459 and the variant using cascades that run dense retrieval only on hard queries reached 0.464 (+0.005), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-215-13 measured win rate on Tundra-Legal. The baseline reached 0.343 and the variant using linear interpolation of normalized scores reached 0.417 (+0.074), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-215-33 measured nDCG@10 on Tundra-Legal. The baseline reached 0.415 and the variant using learned fusion weights per query class reached 0.406 (-0.009), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Score normalization is unstable across query types. Operators reported this in incident review IR-137 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while linear interpolation of normalized scores remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 215 of 540._

<!-- page: 216 -->
### 7.30 Hybrid retrieval — cascades that run dense retrieval only on hard queries

This section examines how the hybrid ranker handles reciprocal rank fusion of lexical and dense lists. In the Marten deployment the team documented the approach in design note DN-216-30, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-216-80 measured win rate on Basalt-Web. The baseline reached 0.494 and the variant using cascades that run dense retrieval only on hard queries reached 0.54 (+0.046), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-216-57 measured nDCG@10 on Basalt-Web. The baseline reached 0.505 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.475 (-0.03), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion doubles the retrieval cost. Operators reported this in incident review IR-739 and the mitigation adopted was to cap the configuration.

Approach in practice: cascades that run dense retrieval only on hard queries is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 216 of 540._

<!-- page: 217 -->
### 7.31 Hybrid retrieval — learned fusion weights per query class

This section examines how the hybrid ranker handles learned fusion weights per query class. In the Osprey deployment the team documented the approach in design note DN-217-31, which describes the trade-off between nDCG@10 and added latency and records the decision taken after review.

Experiment E-217-88 measured added latency on Harbor-Code. The baseline reached 0.435 and the variant using linear interpolation of normalized scores reached 0.444 (+0.009), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-217-98 measured win rate on Harbor-Code. The baseline reached 0.564 and the variant using reciprocal rank fusion of lexical and dense lists reached 0.536 (-0.028), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Fusion weights tuned offline drift with traffic. Operators reported this in incident review IR-830 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: reciprocal rank fusion of lexical and dense lists is enabled by default for new indexes, while reciprocal rank fusion of lexical and dense lists remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-217: whether the observed effect on nDCG@10 holds for enterprise collections remains untested.

_Handbook page 217 of 540._

<!-- page: 218 -->

## Chapter 8: Re-ranking

### 8.1 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Heron deployment the team documented the approach in design note DN-218-1, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-218-56 measured nDCG@10 on Basalt-Web. The baseline reached 0.539 and the variant using early exit when scores separate reached 0.48 (-0.059), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-218-72 measured nDCG@10 on Basalt-Web. The baseline reached 0.782 and the variant using distilled re-rankers for latency budgets reached 0.842 (+0.06), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-218-94 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.671 and the variant using early exit when scores separate reached 0.691 (+0.02), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-742 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while distilled re-rankers for latency budgets remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 218 of 540._

<!-- page: 219 -->
### 8.2 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Marten deployment the team documented the approach in design note DN-219-2, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-219-28 measured nDCG@10 on Saffron-News. The baseline reached 0.557 and the variant using cross-encoders over the top 100 candidates reached 0.507 (-0.05), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-219-86 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.536 and the variant using early exit when scores separate reached 0.637 (+0.101), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-219-26 measured candidate depth on Saffron-News. The baseline reached 0.522 and the variant using cross-encoders over the top 100 candidates reached 0.571 (+0.049), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-363 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 219 of 540._

<!-- page: 220 -->
### 8.3 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Heron deployment the team documented the approach in design note DN-220-3, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-220-30 measured GPU milliseconds per query on Lumen-40M. The baseline reached 0.731 and the variant using listwise re-ranking with large language models reached 0.814 (+0.083), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-220-98 measured candidate depth on Lumen-40M. The baseline reached 0.599 and the variant using early exit when scores separate reached 0.551 (-0.048), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-220-93 measured candidate depth on Lumen-40M. The baseline reached 0.669 and the variant using listwise re-ranking with large language models reached 0.636 (-0.033), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-575 and the mitigation adopted was to add a regression test.

Approach in practice: distilled re-rankers for latency budgets is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-220: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Handbook page 220 of 540._

<!-- page: 221 -->
### 8.4 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Marten deployment the team documented the approach in design note DN-221-4, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-221-36 measured candidate depth on Tundra-Legal. The baseline reached 0.559 and the variant using distilled re-rankers for latency budgets reached 0.5 (-0.059), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-221-92 measured GPU milliseconds per query on Tundra-Legal. The baseline reached 0.853 and the variant using cross-encoders over the top 100 candidates reached 0.922 (+0.069), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-221-10 measured nDCG@10 on Tundra-Legal. The baseline reached 0.538 and the variant using listwise re-ranking with large language models reached 0.493 (-0.045), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-573 and the mitigation adopted was to monitor candidate depth.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while distilled re-rankers for latency budgets remains opt-in because its benefit on Saffron-News was small.

_Handbook page 221 of 540._

<!-- page: 222 -->
### 8.5 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Kestrel deployment the team documented the approach in design note DN-222-5, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-222-29 measured nDCG@10 on Orchid-QA. The baseline reached 0.407 and the variant using listwise re-ranking with large language models reached 0.408 (+0.001), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-222-47 measured nDCG@10 on Orchid-QA. The baseline reached 0.938 and the variant using listwise re-ranking with large language models reached 0.938 (+0.0), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-222-26 measured nDCG@10 on Orchid-QA. The baseline reached 0.436 and the variant using distilled re-rankers for latency budgets reached 0.501 (+0.065), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-591 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while distilled re-rankers for latency budgets remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-222: whether the observed effect on candidate depth holds for low-traffic collections remains untested.

_Handbook page 222 of 540._

<!-- page: 223 -->
### 8.6 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Heron deployment the team documented the approach in design note DN-223-6, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-223-53 measured candidate depth on Lumen-40M. The baseline reached 0.466 and the variant using distilled re-rankers for latency budgets reached 0.45 (-0.016), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-223-80 measured nDCG@10 on Lumen-40M. The baseline reached 0.715 and the variant using distilled re-rankers for latency budgets reached 0.648 (-0.067), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-376 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while distilled re-rankers for latency budgets remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 223 of 540._

<!-- page: 224 -->
### 8.7 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Heron deployment the team documented the approach in design note DN-224-7, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-224-18 measured candidate depth on Saffron-News. The baseline reached 0.897 and the variant using early exit when scores separate reached 0.873 (-0.024), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-224-59 measured nDCG@10 on Saffron-News. The baseline reached 0.471 and the variant using early exit when scores separate reached 0.506 (+0.035), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-352 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-224: whether the observed effect on GPU milliseconds per query holds for code-search collections remains untested.

_Handbook page 224 of 540._

<!-- page: 225 -->
### 8.8 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles distilled re-rankers for latency budgets. In the Kestrel deployment the team documented the approach in design note DN-225-8, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-225-23 measured candidate depth on Quill-Support. The baseline reached 0.634 and the variant using early exit when scores separate reached 0.61 (-0.024), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-225-31 measured nDCG@10 on Quill-Support. The baseline reached 0.838 and the variant using listwise re-ranking with large language models reached 0.813 (-0.025), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-225-75 measured nDCG@10 on Quill-Support. The baseline reached 0.913 and the variant using distilled re-rankers for latency budgets reached 1.026 (+0.113), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-550 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 225 of 540._

<!-- page: 226 -->
### 8.9 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Heron deployment the team documented the approach in design note DN-226-9, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-226-91 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.847 and the variant using distilled re-rankers for latency budgets reached 0.872 (+0.025), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-226-54 measured nDCG@10 on Basalt-Web. The baseline reached 0.65 and the variant using distilled re-rankers for latency budgets reached 0.632 (-0.018), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-814 and the mitigation adopted was to cap the configuration.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Harbor-Code was small.

Open question Q-226: whether the observed effect on nDCG@10 holds for code-search collections remains untested.

_Handbook page 226 of 540._

<!-- page: 227 -->
### 8.10 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Osprey deployment the team documented the approach in design note DN-227-10, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-227-34 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.683 and the variant using distilled re-rankers for latency budgets reached 0.717 (+0.034), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-227-93 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.69 and the variant using cross-encoders over the top 100 candidates reached 0.657 (-0.033), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-227-67 measured candidate depth on Saffron-News. The baseline reached 0.864 and the variant using cross-encoders over the top 100 candidates reached 0.843 (-0.021), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-210 and the mitigation adopted was to add a regression test.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 227 of 540._

<!-- page: 228 -->
### 8.11 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Osprey deployment the team documented the approach in design note DN-228-11, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-228-56 measured candidate depth on Orchid-QA. The baseline reached 0.446 and the variant using early exit when scores separate reached 0.49 (+0.044), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-228-46 measured nDCG@10 on Orchid-QA. The baseline reached 0.803 and the variant using listwise re-ranking with large language models reached 0.851 (+0.048), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-677 and the mitigation adopted was to monitor candidate depth.

Approach in practice: distilled re-rankers for latency budgets is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 228 of 540._

<!-- page: 229 -->
### 8.12 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Osprey deployment the team documented the approach in design note DN-229-12, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-229-57 measured candidate depth on Lumen-40M. The baseline reached 0.442 and the variant using distilled re-rankers for latency budgets reached 0.365 (-0.077), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-229-15 measured nDCG@10 on Lumen-40M. The baseline reached 0.514 and the variant using cross-encoders over the top 100 candidates reached 0.498 (-0.016), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-229-29 measured candidate depth on Lumen-40M. The baseline reached 0.608 and the variant using early exit when scores separate reached 0.714 (+0.106), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-447 and the mitigation adopted was to cap the configuration.

Approach in practice: distilled re-rankers for latency budgets is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 229 of 540._

<!-- page: 230 -->
### 8.13 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Marten deployment the team documented the approach in design note DN-230-13, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-230-23 measured nDCG@10 on Saffron-News. The baseline reached 0.362 and the variant using distilled re-rankers for latency budgets reached 0.285 (-0.077), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-230-65 measured candidate depth on Saffron-News. The baseline reached 0.68 and the variant using listwise re-ranking with large language models reached 0.616 (-0.064), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-392 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 230 of 540._

<!-- page: 231 -->
### 8.14 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Kestrel deployment the team documented the approach in design note DN-231-14, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-231-68 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.682 and the variant using early exit when scores separate reached 0.659 (-0.023), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-231-43 measured nDCG@10 on Basalt-Web. The baseline reached 0.854 and the variant using listwise re-ranking with large language models reached 0.901 (+0.047), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-763 and the mitigation adopted was to add a regression test.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while distilled re-rankers for latency budgets remains opt-in because its benefit on Harbor-Code was small.

Open question Q-231: whether the observed effect on candidate depth holds for low-traffic collections remains untested.

_Handbook page 231 of 540._

<!-- page: 232 -->
### 8.15 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Osprey deployment the team documented the approach in design note DN-232-15, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-232-55 measured nDCG@10 on Basalt-Web. The baseline reached 0.676 and the variant using early exit when scores separate reached 0.695 (+0.019), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-232-48 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.719 and the variant using cross-encoders over the top 100 candidates reached 0.793 (+0.074), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-340 and the mitigation adopted was to add a regression test.

Approach in practice: distilled re-rankers for latency budgets is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-232: whether the observed effect on nDCG@10 holds for low-traffic collections remains untested.

_Handbook page 232 of 540._

<!-- page: 233 -->
### 8.16 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Heron deployment the team documented the approach in design note DN-233-16, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-233-12 measured GPU milliseconds per query on Tundra-Legal. The baseline reached 0.918 and the variant using listwise re-ranking with large language models reached 0.838 (-0.08), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-233-58 measured GPU milliseconds per query on Tundra-Legal. The baseline reached 0.54 and the variant using early exit when scores separate reached 0.517 (-0.023), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-671 and the mitigation adopted was to add a regression test.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-233: whether the observed effect on GPU milliseconds per query holds for multilingual collections remains untested.

_Handbook page 233 of 540._

<!-- page: 234 -->
### 8.17 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Marten deployment the team documented the approach in design note DN-234-17, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-234-86 measured candidate depth on Basalt-Web. The baseline reached 0.548 and the variant using distilled re-rankers for latency budgets reached 0.613 (+0.065), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-234-18 measured nDCG@10 on Basalt-Web. The baseline reached 0.723 and the variant using listwise re-ranking with large language models reached 0.647 (-0.076), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-234-66 measured candidate depth on Basalt-Web. The baseline reached 0.662 and the variant using listwise re-ranking with large language models reached 0.713 (+0.051), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-573 and the mitigation adopted was to monitor candidate depth.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 234 of 540._

<!-- page: 235 -->
### 8.18 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Kestrel deployment the team documented the approach in design note DN-235-18, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-235-74 measured GPU milliseconds per query on Harbor-Code. The baseline reached 0.777 and the variant using distilled re-rankers for latency budgets reached 0.788 (+0.011), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-235-83 measured candidate depth on Harbor-Code. The baseline reached 0.484 and the variant using distilled re-rankers for latency budgets reached 0.525 (+0.041), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-235-93 measured GPU milliseconds per query on Harbor-Code. The baseline reached 0.844 and the variant using cross-encoders over the top 100 candidates reached 0.778 (-0.066), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-877 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Saffron-News was small.

Open question Q-235: whether the observed effect on candidate depth holds for code-search collections remains untested.

_Handbook page 235 of 540._

<!-- page: 236 -->
### 8.19 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Osprey deployment the team documented the approach in design note DN-236-19, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-236-35 measured GPU milliseconds per query on Orchid-QA. The baseline reached 0.341 and the variant using distilled re-rankers for latency budgets reached 0.389 (+0.048), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-236-32 measured candidate depth on Orchid-QA. The baseline reached 0.381 and the variant using listwise re-ranking with large language models reached 0.416 (+0.035), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-781 and the mitigation adopted was to cap the configuration.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Quill-Support was small.

_Handbook page 236 of 540._

<!-- page: 237 -->
### 8.20 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Osprey deployment the team documented the approach in design note DN-237-20, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-237-27 measured nDCG@10 on Basalt-Web. The baseline reached 0.545 and the variant using distilled re-rankers for latency budgets reached 0.582 (+0.037), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-237-62 measured nDCG@10 on Basalt-Web. The baseline reached 0.428 and the variant using cross-encoders over the top 100 candidates reached 0.517 (+0.089), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-237-90 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.448 and the variant using early exit when scores separate reached 0.451 (+0.003), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-638 and the mitigation adopted was to cap the configuration.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 237 of 540._

<!-- page: 238 -->
### 8.21 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Heron deployment the team documented the approach in design note DN-238-21, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-238-89 measured candidate depth on Tundra-Legal. The baseline reached 0.458 and the variant using cross-encoders over the top 100 candidates reached 0.388 (-0.07), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-238-81 measured candidate depth on Tundra-Legal. The baseline reached 0.877 and the variant using cross-encoders over the top 100 candidates reached 0.953 (+0.076), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-810 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 238 of 540._

<!-- page: 239 -->
### 8.22 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Osprey deployment the team documented the approach in design note DN-239-22, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-239-70 measured candidate depth on Lumen-40M. The baseline reached 0.665 and the variant using distilled re-rankers for latency budgets reached 0.605 (-0.06), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-239-12 measured candidate depth on Lumen-40M. The baseline reached 0.58 and the variant using early exit when scores separate reached 0.646 (+0.066), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-239-10 measured GPU milliseconds per query on Lumen-40M. The baseline reached 0.657 and the variant using cross-encoders over the top 100 candidates reached 0.603 (-0.054), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-259 and the mitigation adopted was to monitor candidate depth.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-239: whether the observed effect on GPU milliseconds per query holds for code-search collections remains untested.

_Handbook page 239 of 540._

<!-- page: 240 -->
### 8.23 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Marten deployment the team documented the approach in design note DN-240-23, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-240-73 measured nDCG@10 on Saffron-News. The baseline reached 0.53 and the variant using distilled re-rankers for latency budgets reached 0.576 (+0.046), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-240-73 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.581 and the variant using early exit when scores separate reached 0.636 (+0.055), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-240-52 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.728 and the variant using listwise re-ranking with large language models reached 0.785 (+0.057), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-587 and the mitigation adopted was to monitor candidate depth.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 240 of 540._

<!-- page: 241 -->
### 8.24 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Kestrel deployment the team documented the approach in design note DN-241-24, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-241-86 measured GPU milliseconds per query on Tundra-Legal. The baseline reached 0.318 and the variant using early exit when scores separate reached 0.345 (+0.027), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-241-70 measured candidate depth on Tundra-Legal. The baseline reached 0.923 and the variant using listwise re-ranking with large language models reached 0.959 (+0.036), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-939 and the mitigation adopted was to monitor candidate depth.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 241 of 540._

<!-- page: 242 -->
### 8.25 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Marten deployment the team documented the approach in design note DN-242-25, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-242-56 measured candidate depth on Saffron-News. The baseline reached 0.693 and the variant using early exit when scores separate reached 0.772 (+0.079), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-242-18 measured candidate depth on Saffron-News. The baseline reached 0.843 and the variant using early exit when scores separate reached 0.835 (-0.008), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-242-68 measured candidate depth on Saffron-News. The baseline reached 0.701 and the variant using cross-encoders over the top 100 candidates reached 0.755 (+0.054), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-905 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-242: whether the observed effect on candidate depth holds for multilingual collections remains untested.

_Handbook page 242 of 540._

<!-- page: 243 -->
### 8.26 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Marten deployment the team documented the approach in design note DN-243-26, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-243-42 measured candidate depth on Harbor-Code. The baseline reached 0.548 and the variant using listwise re-ranking with large language models reached 0.658 (+0.11), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-243-87 measured GPU milliseconds per query on Harbor-Code. The baseline reached 0.913 and the variant using cross-encoders over the top 100 candidates reached 1.028 (+0.115), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-475 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-243: whether the observed effect on candidate depth holds for code-search collections remains untested.

_Handbook page 243 of 540._

<!-- page: 244 -->
### 8.27 Re-ranking — early exit when scores separate

This section examines how the cross-encoder re-ranker handles listwise re-ranking with large language models. In the Heron deployment the team documented the approach in design note DN-244-27, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-244-37 measured GPU milliseconds per query on Tundra-Legal. The baseline reached 0.717 and the variant using early exit when scores separate reached 0.795 (+0.078), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-244-10 measured candidate depth on Tundra-Legal. The baseline reached 0.919 and the variant using cross-encoders over the top 100 candidates reached 0.939 (+0.02), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-951 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 244 of 540._

<!-- page: 245 -->
### 8.28 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles cross-encoders over the top 100 candidates. In the Osprey deployment the team documented the approach in design note DN-245-28, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-245-64 measured nDCG@10 on Basalt-Web. The baseline reached 0.684 and the variant using distilled re-rankers for latency budgets reached 0.664 (-0.02), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-245-57 measured nDCG@10 on Basalt-Web. The baseline reached 0.322 and the variant using listwise re-ranking with large language models reached 0.302 (-0.02), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-245-93 measured nDCG@10 on Basalt-Web. The baseline reached 0.759 and the variant using listwise re-ranking with large language models reached 0.704 (-0.055), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-964 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: distilled re-rankers for latency budgets is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 245 of 540._

<!-- page: 246 -->
### 8.29 Re-ranking — cross-encoders over the top 100 candidates

This section examines how the cross-encoder re-ranker handles early exit when scores separate. In the Marten deployment the team documented the approach in design note DN-246-29, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-246-29 measured GPU milliseconds per query on Basalt-Web. The baseline reached 0.661 and the variant using listwise re-ranking with large language models reached 0.594 (-0.067), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-246-62 measured candidate depth on Basalt-Web. The baseline reached 0.671 and the variant using early exit when scores separate reached 0.646 (-0.025), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-246-31 measured candidate depth on Basalt-Web. The baseline reached 0.763 and the variant using distilled re-rankers for latency budgets reached 0.704 (-0.059), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: A re-ranker cannot recover documents the retriever missed. Operators reported this in incident review IR-899 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: listwise re-ranking with large language models is enabled by default for new indexes, while early exit when scores separate remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 246 of 540._

<!-- page: 247 -->
### 8.30 Re-ranking — distilled re-rankers for latency budgets

This section examines how the cross-encoder re-ranker handles distilled re-rankers for latency budgets. In the Heron deployment the team documented the approach in design note DN-247-30, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-247-95 measured candidate depth on Saffron-News. The baseline reached 0.37 and the variant using distilled re-rankers for latency budgets reached 0.348 (-0.022), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-247-26 measured nDCG@10 on Saffron-News. The baseline reached 0.946 and the variant using early exit when scores separate reached 0.999 (+0.053), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-247-54 measured GPU milliseconds per query on Saffron-News. The baseline reached 0.702 and the variant using cross-encoders over the top 100 candidates reached 0.629 (-0.073), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Re-ranking cost grows linearly with candidate depth. Operators reported this in incident review IR-526 and the mitigation adopted was to monitor candidate depth.

Approach in practice: cross-encoders over the top 100 candidates is enabled by default for new indexes, while cross-encoders over the top 100 candidates remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-247: whether the observed effect on candidate depth holds for low-traffic collections remains untested.

_Handbook page 247 of 540._

<!-- page: 248 -->
### 8.31 Re-ranking — listwise re-ranking with large language models

This section examines how the cross-encoder re-ranker handles distilled re-rankers for latency budgets. In the Kestrel deployment the team documented the approach in design note DN-248-31, which describes the trade-off between nDCG@10 and GPU milliseconds per query and records the decision taken after review.

Experiment E-248-92 measured nDCG@10 on Quill-Support. The baseline reached 0.819 and the variant using distilled re-rankers for latency budgets reached 0.819 (+0.0), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-248-87 measured GPU milliseconds per query on Quill-Support. The baseline reached 0.466 and the variant using distilled re-rankers for latency budgets reached 0.457 (-0.009), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-248-36 measured nDCG@10 on Quill-Support. The baseline reached 0.587 and the variant using distilled re-rankers for latency budgets reached 0.672 (+0.085), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: LLM re-rankers are sensitive to prompt order. Operators reported this in incident review IR-448 and the mitigation adopted was to monitor candidate depth.

Approach in practice: early exit when scores separate is enabled by default for new indexes, while listwise re-ranking with large language models remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-248: whether the observed effect on GPU milliseconds per query holds for multilingual collections remains untested.

_Handbook page 248 of 540._

<!-- page: 249 -->

## Chapter 9: Evaluation methodology

### 9.1 Evaluation methodology — graded relevance judgments with pooling

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Kestrel deployment the team documented the approach in design note DN-249-1, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-249-99 measured inter-annotator agreement on Saffron-News. The baseline reached 0.423 and the variant using significance testing with paired bootstrap reached 0.496 (+0.073), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-249-36 measured inter-annotator agreement on Saffron-News. The baseline reached 0.765 and the variant using interleaving experiments on live traffic reached 0.735 (-0.03), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-309 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query sampling stratified by frequency is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 249 of 540._

<!-- page: 250 -->
### 9.2 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Marten deployment the team documented the approach in design note DN-250-2, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-250-10 measured judged queries on Lumen-40M. The baseline reached 0.799 and the variant using query sampling stratified by frequency reached 0.728 (-0.071), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-250-15 measured judged queries on Lumen-40M. The baseline reached 0.812 and the variant using interleaving experiments on live traffic reached 0.792 (-0.02), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-250-90 measured inter-annotator agreement on Lumen-40M. The baseline reached 0.644 and the variant using significance testing with paired bootstrap reached 0.728 (+0.084), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-929 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Basalt-Web was small.

Open question Q-250: whether the observed effect on judged queries holds for code-search collections remains untested.

_Handbook page 250 of 540._

<!-- page: 251 -->
### 9.3 Evaluation methodology — graded relevance judgments with pooling

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Marten deployment the team documented the approach in design note DN-251-3, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-251-26 measured inter-annotator agreement on Saffron-News. The baseline reached 0.625 and the variant using significance testing with paired bootstrap reached 0.632 (+0.007), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-251-66 measured statistical power on Saffron-News. The baseline reached 0.391 and the variant using query sampling stratified by frequency reached 0.423 (+0.032), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-251-18 measured statistical power on Saffron-News. The baseline reached 0.778 and the variant using significance testing with paired bootstrap reached 0.741 (-0.037), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-159 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-251: whether the observed effect on inter-annotator agreement holds for low-traffic collections remains untested.

_Handbook page 251 of 540._

<!-- page: 252 -->
### 9.4 Evaluation methodology — graded relevance judgments with pooling

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Heron deployment the team documented the approach in design note DN-252-4, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-252-24 measured judged queries on Tundra-Legal. The baseline reached 0.801 and the variant using query sampling stratified by frequency reached 0.797 (-0.004), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-252-66 measured statistical power on Tundra-Legal. The baseline reached 0.397 and the variant using query sampling stratified by frequency reached 0.399 (+0.002), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-813 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 252 of 540._

<!-- page: 253 -->
### 9.5 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Kestrel deployment the team documented the approach in design note DN-253-5, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-253-66 measured inter-annotator agreement on Quill-Support. The baseline reached 0.385 and the variant using significance testing with paired bootstrap reached 0.4 (+0.015), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-253-66 measured inter-annotator agreement on Quill-Support. The baseline reached 0.378 and the variant using significance testing with paired bootstrap reached 0.46 (+0.082), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-253-93 measured statistical power on Quill-Support. The baseline reached 0.465 and the variant using graded relevance judgments with pooling reached 0.455 (-0.01), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-896 and the mitigation adopted was to cap the configuration.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 253 of 540._

<!-- page: 254 -->
### 9.6 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Marten deployment the team documented the approach in design note DN-254-6, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-254-56 measured statistical power on Tundra-Legal. The baseline reached 0.81 and the variant using significance testing with paired bootstrap reached 0.846 (+0.036), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-254-57 measured statistical power on Tundra-Legal. The baseline reached 0.654 and the variant using graded relevance judgments with pooling reached 0.577 (-0.077), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-254-34 measured judged queries on Tundra-Legal. The baseline reached 0.87 and the variant using significance testing with paired bootstrap reached 0.804 (-0.066), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-583 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 254 of 540._

<!-- page: 255 -->
### 9.7 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Osprey deployment the team documented the approach in design note DN-255-7, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-255-71 measured judged queries on Lumen-40M. The baseline reached 0.589 and the variant using significance testing with paired bootstrap reached 0.602 (+0.013), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-255-46 measured statistical power on Lumen-40M. The baseline reached 0.594 and the variant using significance testing with paired bootstrap reached 0.522 (-0.072), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-255-40 measured statistical power on Lumen-40M. The baseline reached 0.849 and the variant using interleaving experiments on live traffic reached 0.829 (-0.02), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-838 and the mitigation adopted was to cap the configuration.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 255 of 540._

<!-- page: 256 -->
### 9.8 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Heron deployment the team documented the approach in design note DN-256-8, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-256-55 measured judged queries on Harbor-Code. The baseline reached 0.466 and the variant using significance testing with paired bootstrap reached 0.523 (+0.057), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-256-77 measured statistical power on Harbor-Code. The baseline reached 0.479 and the variant using interleaving experiments on live traffic reached 0.573 (+0.094), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-183 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query sampling stratified by frequency is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-256: whether the observed effect on inter-annotator agreement holds for multilingual collections remains untested.

_Handbook page 256 of 540._

<!-- page: 257 -->
### 9.9 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Kestrel deployment the team documented the approach in design note DN-257-9, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-257-65 measured statistical power on Lumen-40M. The baseline reached 0.347 and the variant using significance testing with paired bootstrap reached 0.376 (+0.029), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-257-41 measured judged queries on Lumen-40M. The baseline reached 0.933 and the variant using interleaving experiments on live traffic reached 0.931 (-0.002), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-144 and the mitigation adopted was to add a regression test.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-257: whether the observed effect on statistical power holds for enterprise collections remains untested.

_Handbook page 257 of 540._

<!-- page: 258 -->
### 9.10 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Osprey deployment the team documented the approach in design note DN-258-10, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-258-59 measured judged queries on Harbor-Code. The baseline reached 0.578 and the variant using graded relevance judgments with pooling reached 0.586 (+0.008), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-258-92 measured judged queries on Harbor-Code. The baseline reached 0.841 and the variant using interleaving experiments on live traffic reached 0.801 (-0.04), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-980 and the mitigation adopted was to monitor statistical power.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-258: whether the observed effect on statistical power holds for low-traffic collections remains untested.

_Handbook page 258 of 540._

<!-- page: 259 -->
### 9.11 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Osprey deployment the team documented the approach in design note DN-259-11, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-259-90 measured judged queries on Tundra-Legal. The baseline reached 0.456 and the variant using graded relevance judgments with pooling reached 0.523 (+0.067), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-259-12 measured statistical power on Tundra-Legal. The baseline reached 0.882 and the variant using interleaving experiments on live traffic reached 0.992 (+0.11), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-778 and the mitigation adopted was to add a regression test.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-259: whether the observed effect on statistical power holds for multilingual collections remains untested.

_Handbook page 259 of 540._

<!-- page: 260 -->
### 9.12 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Osprey deployment the team documented the approach in design note DN-260-12, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-260-79 measured statistical power on Saffron-News. The baseline reached 0.565 and the variant using graded relevance judgments with pooling reached 0.524 (-0.041), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-260-61 measured inter-annotator agreement on Saffron-News. The baseline reached 0.561 and the variant using interleaving experiments on live traffic reached 0.589 (+0.028), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-772 and the mitigation adopted was to add a regression test.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 260 of 540._

<!-- page: 261 -->
### 9.13 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Kestrel deployment the team documented the approach in design note DN-261-13, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-261-80 measured inter-annotator agreement on Quill-Support. The baseline reached 0.56 and the variant using graded relevance judgments with pooling reached 0.625 (+0.065), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-261-57 measured statistical power on Quill-Support. The baseline reached 0.817 and the variant using graded relevance judgments with pooling reached 0.782 (-0.035), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-261-61 measured statistical power on Quill-Support. The baseline reached 0.589 and the variant using query sampling stratified by frequency reached 0.586 (-0.003), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-661 and the mitigation adopted was to monitor statistical power.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 261 of 540._

<!-- page: 262 -->
### 9.14 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Kestrel deployment the team documented the approach in design note DN-262-14, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-262-80 measured statistical power on Quill-Support. The baseline reached 0.462 and the variant using query sampling stratified by frequency reached 0.542 (+0.08), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-262-94 measured statistical power on Quill-Support. The baseline reached 0.812 and the variant using interleaving experiments on live traffic reached 0.83 (+0.018), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-262-50 measured statistical power on Quill-Support. The baseline reached 0.892 and the variant using significance testing with paired bootstrap reached 0.961 (+0.069), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-403 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query sampling stratified by frequency is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-262: whether the observed effect on inter-annotator agreement holds for enterprise collections remains untested.

_Handbook page 262 of 540._

<!-- page: 263 -->
### 9.15 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Kestrel deployment the team documented the approach in design note DN-263-15, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-263-78 measured inter-annotator agreement on Orchid-QA. The baseline reached 0.392 and the variant using significance testing with paired bootstrap reached 0.497 (+0.105), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-263-36 measured statistical power on Orchid-QA. The baseline reached 0.509 and the variant using interleaving experiments on live traffic reached 0.534 (+0.025), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-340 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-263: whether the observed effect on statistical power holds for multilingual collections remains untested.

_Handbook page 263 of 540._

<!-- page: 264 -->
### 9.16 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Kestrel deployment the team documented the approach in design note DN-264-16, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-264-26 measured statistical power on Basalt-Web. The baseline reached 0.842 and the variant using significance testing with paired bootstrap reached 0.889 (+0.047), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-264-64 measured judged queries on Basalt-Web. The baseline reached 0.677 and the variant using query sampling stratified by frequency reached 0.722 (+0.045), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-220 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Orchid-QA was small.

Open question Q-264: whether the observed effect on judged queries holds for low-traffic collections remains untested.

_Handbook page 264 of 540._

<!-- page: 265 -->
### 9.17 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Heron deployment the team documented the approach in design note DN-265-17, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-265-76 measured judged queries on Harbor-Code. The baseline reached 0.553 and the variant using query sampling stratified by frequency reached 0.585 (+0.032), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-265-46 measured inter-annotator agreement on Harbor-Code. The baseline reached 0.535 and the variant using interleaving experiments on live traffic reached 0.632 (+0.097), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-571 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query sampling stratified by frequency is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 265 of 540._

<!-- page: 266 -->
### 9.18 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Osprey deployment the team documented the approach in design note DN-266-18, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-266-86 measured statistical power on Lumen-40M. The baseline reached 0.788 and the variant using graded relevance judgments with pooling reached 0.794 (+0.006), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-266-36 measured statistical power on Lumen-40M. The baseline reached 0.307 and the variant using interleaving experiments on live traffic reached 0.352 (+0.045), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-266-96 measured inter-annotator agreement on Lumen-40M. The baseline reached 0.738 and the variant using significance testing with paired bootstrap reached 0.66 (-0.078), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-967 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 266 of 540._

<!-- page: 267 -->
### 9.19 Evaluation methodology — graded relevance judgments with pooling

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Osprey deployment the team documented the approach in design note DN-267-19, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-267-17 measured judged queries on Quill-Support. The baseline reached 0.488 and the variant using graded relevance judgments with pooling reached 0.512 (+0.024), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-267-88 measured judged queries on Quill-Support. The baseline reached 0.862 and the variant using graded relevance judgments with pooling reached 0.981 (+0.119), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-846 and the mitigation adopted was to monitor statistical power.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while graded relevance judgments with pooling remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-267: whether the observed effect on inter-annotator agreement holds for multilingual collections remains untested.

_Handbook page 267 of 540._

<!-- page: 268 -->
### 9.20 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Kestrel deployment the team documented the approach in design note DN-268-20, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-268-90 measured judged queries on Orchid-QA. The baseline reached 0.554 and the variant using significance testing with paired bootstrap reached 0.611 (+0.057), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-268-54 measured judged queries on Orchid-QA. The baseline reached 0.601 and the variant using query sampling stratified by frequency reached 0.7 (+0.099), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-268-73 measured inter-annotator agreement on Orchid-QA. The baseline reached 0.365 and the variant using graded relevance judgments with pooling reached 0.317 (-0.048), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-433 and the mitigation adopted was to cap the configuration.

Approach in practice: query sampling stratified by frequency is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Lumen-40M was limited to long queries.

> KEY FACT K3: On the Lumen-40M benchmark, HNSW recall@10 fell from 0.962 to 0.904 when ef_search was lowered from 128 to 32.

_Handbook page 268 of 540._

<!-- page: 269 -->
### 9.21 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Marten deployment the team documented the approach in design note DN-269-21, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-269-17 measured statistical power on Tundra-Legal. The baseline reached 0.364 and the variant using interleaving experiments on live traffic reached 0.428 (+0.064), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-269-82 measured judged queries on Tundra-Legal. The baseline reached 0.941 and the variant using graded relevance judgments with pooling reached 1.056 (+0.115), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-269-76 measured statistical power on Tundra-Legal. The baseline reached 0.375 and the variant using graded relevance judgments with pooling reached 0.435 (+0.06), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-630 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-269: whether the observed effect on inter-annotator agreement holds for low-traffic collections remains untested.

_Handbook page 269 of 540._

<!-- page: 270 -->
### 9.22 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Marten deployment the team documented the approach in design note DN-270-22, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-270-60 measured inter-annotator agreement on Orchid-QA. The baseline reached 0.499 and the variant using interleaving experiments on live traffic reached 0.51 (+0.011), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-270-66 measured statistical power on Orchid-QA. The baseline reached 0.443 and the variant using significance testing with paired bootstrap reached 0.39 (-0.053), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-117 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 270 of 540._

<!-- page: 271 -->
### 9.23 Evaluation methodology — graded relevance judgments with pooling

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Heron deployment the team documented the approach in design note DN-271-23, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-271-30 measured inter-annotator agreement on Lumen-40M. The baseline reached 0.62 and the variant using interleaving experiments on live traffic reached 0.684 (+0.064), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-271-61 measured statistical power on Lumen-40M. The baseline reached 0.485 and the variant using graded relevance judgments with pooling reached 0.418 (-0.067), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-271-52 measured statistical power on Lumen-40M. The baseline reached 0.805 and the variant using query sampling stratified by frequency reached 0.869 (+0.064), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-806 and the mitigation adopted was to cap the configuration.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-271: whether the observed effect on statistical power holds for multilingual collections remains untested.

_Handbook page 271 of 540._

<!-- page: 272 -->
### 9.24 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Heron deployment the team documented the approach in design note DN-272-24, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-272-47 measured inter-annotator agreement on Tundra-Legal. The baseline reached 0.701 and the variant using query sampling stratified by frequency reached 0.632 (-0.069), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-272-34 measured statistical power on Tundra-Legal. The baseline reached 0.312 and the variant using graded relevance judgments with pooling reached 0.289 (-0.023), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-272-51 measured judged queries on Tundra-Legal. The baseline reached 0.602 and the variant using graded relevance judgments with pooling reached 0.579 (-0.023), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-999 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 272 of 540._

<!-- page: 273 -->
### 9.25 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Marten deployment the team documented the approach in design note DN-273-25, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-273-99 measured judged queries on Lumen-40M. The baseline reached 0.652 and the variant using interleaving experiments on live traffic reached 0.656 (+0.004), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-273-93 measured statistical power on Lumen-40M. The baseline reached 0.93 and the variant using interleaving experiments on live traffic reached 0.979 (+0.049), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-305 and the mitigation adopted was to cap the configuration.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 273 of 540._

<!-- page: 274 -->
### 9.26 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles graded relevance judgments with pooling. In the Osprey deployment the team documented the approach in design note DN-274-26, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-274-69 measured inter-annotator agreement on Harbor-Code. The baseline reached 0.459 and the variant using interleaving experiments on live traffic reached 0.509 (+0.05), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-274-50 measured statistical power on Harbor-Code. The baseline reached 0.695 and the variant using graded relevance judgments with pooling reached 0.702 (+0.007), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-274-33 measured inter-annotator agreement on Harbor-Code. The baseline reached 0.644 and the variant using significance testing with paired bootstrap reached 0.639 (-0.005), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-469 and the mitigation adopted was to cap the configuration.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 274 of 540._

<!-- page: 275 -->
### 9.27 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Heron deployment the team documented the approach in design note DN-275-27, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-275-59 measured statistical power on Lumen-40M. The baseline reached 0.702 and the variant using significance testing with paired bootstrap reached 0.673 (-0.029), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-275-40 measured inter-annotator agreement on Lumen-40M. The baseline reached 0.87 and the variant using graded relevance judgments with pooling reached 0.903 (+0.033), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Pooled judgments are biased toward the systems that built the pool. Operators reported this in incident review IR-955 and the mitigation adopted was to add a regression test.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while interleaving experiments on live traffic remains opt-in because its benefit on Lumen-40M was limited to long queries.

> KEY FACT K4: The production hybrid ranker fuses BM25 and dense lists with reciprocal rank fusion using the constant k = 60.

_Handbook page 275 of 540._

<!-- page: 276 -->
### 9.28 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Heron deployment the team documented the approach in design note DN-276-28, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-276-37 measured statistical power on Lumen-40M. The baseline reached 0.488 and the variant using query sampling stratified by frequency reached 0.414 (-0.074), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-276-27 measured inter-annotator agreement on Lumen-40M. The baseline reached 0.426 and the variant using query sampling stratified by frequency reached 0.353 (-0.073), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-819 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: graded relevance judgments with pooling is enabled by default for new indexes, while significance testing with paired bootstrap remains opt-in because its benefit on Harbor-Code was small.

Open question Q-276: whether the observed effect on judged queries holds for multilingual collections remains untested.

_Handbook page 276 of 540._

<!-- page: 277 -->
### 9.29 Evaluation methodology — significance testing with paired bootstrap

This section examines how the evaluation suite handles significance testing with paired bootstrap. In the Marten deployment the team documented the approach in design note DN-277-29, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-277-52 measured statistical power on Orchid-QA. The baseline reached 0.398 and the variant using query sampling stratified by frequency reached 0.446 (+0.048), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-277-82 measured inter-annotator agreement on Orchid-QA. The baseline reached 0.599 and the variant using graded relevance judgments with pooling reached 0.534 (-0.065), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-277-46 measured statistical power on Orchid-QA. The baseline reached 0.436 and the variant using interleaving experiments on live traffic reached 0.401 (-0.035), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-867 and the mitigation adopted was to add a regression test.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Orchid-QA was limited to long queries.

_Handbook page 277 of 540._

<!-- page: 278 -->
### 9.30 Evaluation methodology — query sampling stratified by frequency

This section examines how the evaluation suite handles query sampling stratified by frequency. In the Osprey deployment the team documented the approach in design note DN-278-30, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-278-12 measured inter-annotator agreement on Basalt-Web. The baseline reached 0.846 and the variant using significance testing with paired bootstrap reached 0.886 (+0.04), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-278-37 measured judged queries on Basalt-Web. The baseline reached 0.628 and the variant using interleaving experiments on live traffic reached 0.684 (+0.056), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Small query sets produce unstable rankings of systems. Operators reported this in incident review IR-330 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: interleaving experiments on live traffic is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-278: whether the observed effect on judged queries holds for low-traffic collections remains untested.

_Handbook page 278 of 540._

<!-- page: 279 -->
### 9.31 Evaluation methodology — interleaving experiments on live traffic

This section examines how the evaluation suite handles interleaving experiments on live traffic. In the Osprey deployment the team documented the approach in design note DN-279-31, which describes the trade-off between judged queries and inter-annotator agreement and records the decision taken after review.

Experiment E-279-89 measured statistical power on Saffron-News. The baseline reached 0.742 and the variant using graded relevance judgments with pooling reached 0.841 (+0.099), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-279-13 measured judged queries on Saffron-News. The baseline reached 0.658 and the variant using query sampling stratified by frequency reached 0.717 (+0.059), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-279-66 measured statistical power on Saffron-News. The baseline reached 0.519 and the variant using interleaving experiments on live traffic reached 0.575 (+0.056), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Click metrics confound position and relevance. Operators reported this in incident review IR-520 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: significance testing with paired bootstrap is enabled by default for new indexes, while query sampling stratified by frequency remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 279 of 540._

<!-- page: 280 -->

## Chapter 10: Query understanding

### 10.1 Query understanding — query rewriting with session context

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Kestrel deployment the team documented the approach in design note DN-280-1, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-280-14 measured rewrite rate on Harbor-Code. The baseline reached 0.562 and the variant using spelling correction with edit-distance candidates reached 0.67 (+0.108), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-280-48 measured correction precision on Harbor-Code. The baseline reached 0.812 and the variant using query classification into navigational and informational reached 0.803 (-0.009), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-280-62 measured rewrite rate on Harbor-Code. The baseline reached 0.617 and the variant using spelling correction with edit-distance candidates reached 0.57 (-0.047), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-542 and the mitigation adopted was to cap the configuration.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 280 of 540._

<!-- page: 281 -->
### 10.2 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Kestrel deployment the team documented the approach in design note DN-281-2, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-281-32 measured classification accuracy on Quill-Support. The baseline reached 0.452 and the variant using entity recognition for structured filters reached 0.417 (-0.035), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-281-34 measured correction precision on Quill-Support. The baseline reached 0.463 and the variant using query rewriting with session context reached 0.515 (+0.052), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-281-43 measured classification accuracy on Quill-Support. The baseline reached 0.471 and the variant using spelling correction with edit-distance candidates reached 0.551 (+0.08), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-337 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while query rewriting with session context remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-281: whether the observed effect on classification accuracy holds for multilingual collections remains untested.

_Handbook page 281 of 540._

<!-- page: 282 -->
### 10.3 Query understanding — query rewriting with session context

This section examines how the query parser handles query classification into navigational and informational. In the Heron deployment the team documented the approach in design note DN-282-3, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-282-17 measured correction precision on Orchid-QA. The baseline reached 0.69 and the variant using query classification into navigational and informational reached 0.626 (-0.064), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-282-15 measured classification accuracy on Orchid-QA. The baseline reached 0.652 and the variant using entity recognition for structured filters reached 0.665 (+0.013), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-649 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-282: whether the observed effect on rewrite rate holds for low-traffic collections remains untested.

_Handbook page 282 of 540._

<!-- page: 283 -->
### 10.4 Query understanding — entity recognition for structured filters

This section examines how the query parser handles query classification into navigational and informational. In the Kestrel deployment the team documented the approach in design note DN-283-4, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-283-57 measured correction precision on Orchid-QA. The baseline reached 0.426 and the variant using spelling correction with edit-distance candidates reached 0.536 (+0.11), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-283-21 measured correction precision on Orchid-QA. The baseline reached 0.85 and the variant using entity recognition for structured filters reached 0.872 (+0.022), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-283-41 measured rewrite rate on Orchid-QA. The baseline reached 0.803 and the variant using query classification into navigational and informational reached 0.778 (-0.025), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-949 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: entity recognition for structured filters is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Basalt-Web was small.

Open question Q-283: whether the observed effect on classification accuracy holds for low-traffic collections remains untested.

_Handbook page 283 of 540._

<!-- page: 284 -->
### 10.5 Query understanding — entity recognition for structured filters

This section examines how the query parser handles query classification into navigational and informational. In the Heron deployment the team documented the approach in design note DN-284-5, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-284-71 measured correction precision on Harbor-Code. The baseline reached 0.594 and the variant using query rewriting with session context reached 0.613 (+0.019), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-284-83 measured correction precision on Harbor-Code. The baseline reached 0.902 and the variant using spelling correction with edit-distance candidates reached 0.919 (+0.017), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-585 and the mitigation adopted was to cap the configuration.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Harbor-Code was small.

Open question Q-284: whether the observed effect on correction precision holds for enterprise collections remains untested.

_Handbook page 284 of 540._

<!-- page: 285 -->
### 10.6 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Heron deployment the team documented the approach in design note DN-285-6, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-285-85 measured classification accuracy on Harbor-Code. The baseline reached 0.423 and the variant using spelling correction with edit-distance candidates reached 0.364 (-0.059), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-285-99 measured rewrite rate on Harbor-Code. The baseline reached 0.469 and the variant using spelling correction with edit-distance candidates reached 0.416 (-0.053), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-285-42 measured correction precision on Harbor-Code. The baseline reached 0.578 and the variant using spelling correction with edit-distance candidates reached 0.657 (+0.079), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-579 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 285 of 540._

<!-- page: 286 -->
### 10.7 Query understanding — query rewriting with session context

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Heron deployment the team documented the approach in design note DN-286-7, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-286-81 measured rewrite rate on Quill-Support. The baseline reached 0.407 and the variant using query rewriting with session context reached 0.384 (-0.023), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-286-93 measured classification accuracy on Quill-Support. The baseline reached 0.7 and the variant using query classification into navigational and informational reached 0.742 (+0.042), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-286-84 measured rewrite rate on Quill-Support. The baseline reached 0.696 and the variant using query classification into navigational and informational reached 0.769 (+0.073), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-358 and the mitigation adopted was to cap the configuration.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 286 of 540._

<!-- page: 287 -->
### 10.8 Query understanding — entity recognition for structured filters

This section examines how the query parser handles entity recognition for structured filters. In the Heron deployment the team documented the approach in design note DN-287-8, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-287-69 measured correction precision on Saffron-News. The baseline reached 0.755 and the variant using entity recognition for structured filters reached 0.699 (-0.056), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-287-71 measured classification accuracy on Saffron-News. The baseline reached 0.564 and the variant using spelling correction with edit-distance candidates reached 0.658 (+0.094), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-287-47 measured rewrite rate on Saffron-News. The baseline reached 0.469 and the variant using spelling correction with edit-distance candidates reached 0.447 (-0.022), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-486 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while query classification into navigational and informational remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-287: whether the observed effect on correction precision holds for low-traffic collections remains untested.

_Handbook page 287 of 540._

<!-- page: 288 -->
### 10.9 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles query classification into navigational and informational. In the Osprey deployment the team documented the approach in design note DN-288-9, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-288-43 measured correction precision on Tundra-Legal. The baseline reached 0.846 and the variant using spelling correction with edit-distance candidates reached 0.965 (+0.119), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-288-86 measured rewrite rate on Tundra-Legal. The baseline reached 0.94 and the variant using query classification into navigational and informational reached 0.99 (+0.05), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-702 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-288: whether the observed effect on rewrite rate holds for low-traffic collections remains untested.

_Handbook page 288 of 540._

<!-- page: 289 -->
### 10.10 Query understanding — query rewriting with session context

This section examines how the query parser handles entity recognition for structured filters. In the Kestrel deployment the team documented the approach in design note DN-289-10, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-289-40 measured correction precision on Harbor-Code. The baseline reached 0.658 and the variant using entity recognition for structured filters reached 0.605 (-0.053), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-289-41 measured classification accuracy on Harbor-Code. The baseline reached 0.345 and the variant using entity recognition for structured filters reached 0.28 (-0.065), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-289-36 measured rewrite rate on Harbor-Code. The baseline reached 0.714 and the variant using entity recognition for structured filters reached 0.716 (+0.002), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-844 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-289: whether the observed effect on correction precision holds for enterprise collections remains untested.

_Handbook page 289 of 540._

<!-- page: 290 -->
### 10.11 Query understanding — entity recognition for structured filters

This section examines how the query parser handles query rewriting with session context. In the Heron deployment the team documented the approach in design note DN-290-11, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-290-96 measured rewrite rate on Saffron-News. The baseline reached 0.414 and the variant using query rewriting with session context reached 0.382 (-0.032), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-290-48 measured correction precision on Saffron-News. The baseline reached 0.657 and the variant using query classification into navigational and informational reached 0.726 (+0.069), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-916 and the mitigation adopted was to cap the configuration.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while query rewriting with session context remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-290: whether the observed effect on classification accuracy holds for code-search collections remains untested.

_Handbook page 290 of 540._

<!-- page: 291 -->
### 10.12 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles query rewriting with session context. In the Osprey deployment the team documented the approach in design note DN-291-12, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-291-38 measured rewrite rate on Harbor-Code. The baseline reached 0.474 and the variant using query classification into navigational and informational reached 0.521 (+0.047), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-291-52 measured correction precision on Harbor-Code. The baseline reached 0.709 and the variant using spelling correction with edit-distance candidates reached 0.829 (+0.12), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-824 and the mitigation adopted was to cap the configuration.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-291: whether the observed effect on correction precision holds for code-search collections remains untested.

_Handbook page 291 of 540._

<!-- page: 292 -->
### 10.13 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Osprey deployment the team documented the approach in design note DN-292-13, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-292-96 measured rewrite rate on Basalt-Web. The baseline reached 0.348 and the variant using query classification into navigational and informational reached 0.33 (-0.018), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-292-76 measured correction precision on Basalt-Web. The baseline reached 0.353 and the variant using spelling correction with edit-distance candidates reached 0.353 (+-0.0), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-292-97 measured correction precision on Basalt-Web. The baseline reached 0.52 and the variant using entity recognition for structured filters reached 0.578 (+0.058), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-700 and the mitigation adopted was to cap the configuration.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Saffron-News was small.

_Handbook page 292 of 540._

<!-- page: 293 -->
### 10.14 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Kestrel deployment the team documented the approach in design note DN-293-14, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-293-40 measured classification accuracy on Tundra-Legal. The baseline reached 0.844 and the variant using spelling correction with edit-distance candidates reached 0.93 (+0.086), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-293-64 measured correction precision on Tundra-Legal. The baseline reached 0.91 and the variant using entity recognition for structured filters reached 0.974 (+0.064), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-924 and the mitigation adopted was to cap the configuration.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 293 of 540._

<!-- page: 294 -->
### 10.15 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles entity recognition for structured filters. In the Kestrel deployment the team documented the approach in design note DN-294-15, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-294-48 measured rewrite rate on Orchid-QA. The baseline reached 0.336 and the variant using spelling correction with edit-distance candidates reached 0.406 (+0.07), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-294-19 measured rewrite rate on Orchid-QA. The baseline reached 0.822 and the variant using query rewriting with session context reached 0.794 (-0.028), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-294-82 measured classification accuracy on Orchid-QA. The baseline reached 0.564 and the variant using query classification into navigational and informational reached 0.491 (-0.073), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-280 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 294 of 540._

<!-- page: 295 -->
### 10.16 Query understanding — entity recognition for structured filters

This section examines how the query parser handles entity recognition for structured filters. In the Osprey deployment the team documented the approach in design note DN-295-16, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-295-85 measured correction precision on Harbor-Code. The baseline reached 0.752 and the variant using query rewriting with session context reached 0.769 (+0.017), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-295-23 measured rewrite rate on Harbor-Code. The baseline reached 0.396 and the variant using query classification into navigational and informational reached 0.318 (-0.078), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-453 and the mitigation adopted was to cap the configuration.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 295 of 540._

<!-- page: 296 -->
### 10.17 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Marten deployment the team documented the approach in design note DN-296-17, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-296-10 measured correction precision on Harbor-Code. The baseline reached 0.649 and the variant using entity recognition for structured filters reached 0.609 (-0.04), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-296-48 measured classification accuracy on Harbor-Code. The baseline reached 0.918 and the variant using query rewriting with session context reached 0.87 (-0.048), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-296-56 measured correction precision on Harbor-Code. The baseline reached 0.487 and the variant using entity recognition for structured filters reached 0.41 (-0.077), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-128 and the mitigation adopted was to cap the configuration.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 296 of 540._

<!-- page: 297 -->
### 10.18 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Heron deployment the team documented the approach in design note DN-297-18, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-297-29 measured classification accuracy on Tundra-Legal. The baseline reached 0.526 and the variant using spelling correction with edit-distance candidates reached 0.457 (-0.069), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-297-49 measured rewrite rate on Tundra-Legal. The baseline reached 0.936 and the variant using entity recognition for structured filters reached 0.92 (-0.016), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-597 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while query classification into navigational and informational remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 297 of 540._

<!-- page: 298 -->
### 10.19 Query understanding — query rewriting with session context

This section examines how the query parser handles entity recognition for structured filters. In the Osprey deployment the team documented the approach in design note DN-298-19, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-298-23 measured rewrite rate on Lumen-40M. The baseline reached 0.652 and the variant using query classification into navigational and informational reached 0.759 (+0.107), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-298-54 measured correction precision on Lumen-40M. The baseline reached 0.304 and the variant using query classification into navigational and informational reached 0.246 (-0.058), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-298-52 measured classification accuracy on Lumen-40M. The baseline reached 0.491 and the variant using spelling correction with edit-distance candidates reached 0.562 (+0.071), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-855 and the mitigation adopted was to cap the configuration.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while query classification into navigational and informational remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-298: whether the observed effect on classification accuracy holds for low-traffic collections remains untested.

_Handbook page 298 of 540._

<!-- page: 299 -->
### 10.20 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Heron deployment the team documented the approach in design note DN-299-20, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-299-97 measured classification accuracy on Harbor-Code. The baseline reached 0.808 and the variant using spelling correction with edit-distance candidates reached 0.915 (+0.107), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-299-84 measured correction precision on Harbor-Code. The baseline reached 0.348 and the variant using spelling correction with edit-distance candidates reached 0.272 (-0.076), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-771 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Saffron-News was limited to long queries.

_Handbook page 299 of 540._

<!-- page: 300 -->
### 10.21 Query understanding — query classification into navigational and informational

This section examines how the query parser handles query classification into navigational and informational. In the Marten deployment the team documented the approach in design note DN-300-21, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-300-89 measured correction precision on Harbor-Code. The baseline reached 0.765 and the variant using query rewriting with session context reached 0.771 (+0.006), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-300-59 measured classification accuracy on Harbor-Code. The baseline reached 0.35 and the variant using spelling correction with edit-distance candidates reached 0.387 (+0.037), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-115 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Quill-Support was small.

Open question Q-300: whether the observed effect on classification accuracy holds for low-traffic collections remains untested.

_Handbook page 300 of 540._

<!-- page: 301 -->
### 10.22 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Kestrel deployment the team documented the approach in design note DN-301-22, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-301-25 measured correction precision on Tundra-Legal. The baseline reached 0.403 and the variant using query classification into navigational and informational reached 0.514 (+0.111), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-301-31 measured correction precision on Tundra-Legal. The baseline reached 0.396 and the variant using spelling correction with edit-distance candidates reached 0.455 (+0.059), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-338 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while query rewriting with session context remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-301: whether the observed effect on rewrite rate holds for code-search collections remains untested.

_Handbook page 301 of 540._

<!-- page: 302 -->
### 10.23 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles query rewriting with session context. In the Osprey deployment the team documented the approach in design note DN-302-23, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-302-79 measured correction precision on Saffron-News. The baseline reached 0.561 and the variant using spelling correction with edit-distance candidates reached 0.541 (-0.02), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-302-63 measured rewrite rate on Saffron-News. The baseline reached 0.884 and the variant using query rewriting with session context reached 0.899 (+0.015), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-515 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: entity recognition for structured filters is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-302: whether the observed effect on classification accuracy holds for code-search collections remains untested.

_Handbook page 302 of 540._

<!-- page: 303 -->
### 10.24 Query understanding — query classification into navigational and informational

This section examines how the query parser handles query classification into navigational and informational. In the Kestrel deployment the team documented the approach in design note DN-303-24, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-303-35 measured classification accuracy on Orchid-QA. The baseline reached 0.475 and the variant using entity recognition for structured filters reached 0.41 (-0.065), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-303-80 measured correction precision on Orchid-QA. The baseline reached 0.945 and the variant using spelling correction with edit-distance candidates reached 0.935 (-0.01), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-751 and the mitigation adopted was to cap the configuration.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while entity recognition for structured filters remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-303: whether the observed effect on rewrite rate holds for code-search collections remains untested.

_Handbook page 303 of 540._

<!-- page: 304 -->
### 10.25 Query understanding — query classification into navigational and informational

This section examines how the query parser handles query classification into navigational and informational. In the Osprey deployment the team documented the approach in design note DN-304-25, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-304-77 measured correction precision on Quill-Support. The baseline reached 0.555 and the variant using query rewriting with session context reached 0.646 (+0.091), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-304-98 measured correction precision on Quill-Support. The baseline reached 0.509 and the variant using entity recognition for structured filters reached 0.475 (-0.034), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-304-38 measured correction precision on Quill-Support. The baseline reached 0.325 and the variant using entity recognition for structured filters reached 0.337 (+0.012), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-242 and the mitigation adopted was to add a regression test.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-304: whether the observed effect on classification accuracy holds for code-search collections remains untested.

_Handbook page 304 of 540._

<!-- page: 305 -->
### 10.26 Query understanding — entity recognition for structured filters

This section examines how the query parser handles spelling correction with edit-distance candidates. In the Kestrel deployment the team documented the approach in design note DN-305-26, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-305-20 measured rewrite rate on Quill-Support. The baseline reached 0.816 and the variant using query rewriting with session context reached 0.778 (-0.038), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-305-41 measured rewrite rate on Quill-Support. The baseline reached 0.639 and the variant using spelling correction with edit-distance candidates reached 0.706 (+0.067), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-283 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while query rewriting with session context remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 305 of 540._

<!-- page: 306 -->
### 10.27 Query understanding — query classification into navigational and informational

This section examines how the query parser handles query classification into navigational and informational. In the Heron deployment the team documented the approach in design note DN-306-27, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-306-48 measured rewrite rate on Tundra-Legal. The baseline reached 0.871 and the variant using query rewriting with session context reached 0.798 (-0.073), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-306-53 measured correction precision on Tundra-Legal. The baseline reached 0.383 and the variant using spelling correction with edit-distance candidates reached 0.461 (+0.078), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-306-36 measured rewrite rate on Tundra-Legal. The baseline reached 0.701 and the variant using query classification into navigational and informational reached 0.67 (-0.031), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Entity linkers fail on ambiguous names. Operators reported this in incident review IR-327 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query rewriting with session context is enabled by default for new indexes, while query rewriting with session context remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 306 of 540._

<!-- page: 307 -->
### 10.28 Query understanding — entity recognition for structured filters

This section examines how the query parser handles query classification into navigational and informational. In the Marten deployment the team documented the approach in design note DN-307-28, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-307-76 measured rewrite rate on Lumen-40M. The baseline reached 0.607 and the variant using query rewriting with session context reached 0.706 (+0.099), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-307-50 measured correction precision on Lumen-40M. The baseline reached 0.554 and the variant using entity recognition for structured filters reached 0.556 (+0.002), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-307-20 measured rewrite rate on Lumen-40M. The baseline reached 0.913 and the variant using entity recognition for structured filters reached 0.916 (+0.003), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-902 and the mitigation adopted was to add a regression test.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 307 of 540._

<!-- page: 308 -->
### 10.29 Query understanding — query classification into navigational and informational

This section examines how the query parser handles query rewriting with session context. In the Osprey deployment the team documented the approach in design note DN-308-29, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-308-55 measured classification accuracy on Harbor-Code. The baseline reached 0.534 and the variant using query rewriting with session context reached 0.651 (+0.117), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-308-86 measured rewrite rate on Harbor-Code. The baseline reached 0.606 and the variant using entity recognition for structured filters reached 0.699 (+0.093), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-289 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while query classification into navigational and informational remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-308: whether the observed effect on rewrite rate holds for enterprise collections remains untested.

_Handbook page 308 of 540._

<!-- page: 309 -->
### 10.30 Query understanding — spelling correction with edit-distance candidates

This section examines how the query parser handles entity recognition for structured filters. In the Kestrel deployment the team documented the approach in design note DN-309-30, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-309-94 measured rewrite rate on Quill-Support. The baseline reached 0.547 and the variant using spelling correction with edit-distance candidates reached 0.636 (+0.089), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-309-91 measured classification accuracy on Quill-Support. The baseline reached 0.622 and the variant using query classification into navigational and informational reached 0.607 (-0.015), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rewrites hide the original intent from analytics. Operators reported this in incident review IR-462 and the mitigation adopted was to monitor rewrite rate.

Approach in practice: query classification into navigational and informational is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-309: whether the observed effect on rewrite rate holds for low-traffic collections remains untested.

_Handbook page 309 of 540._

<!-- page: 310 -->
### 10.31 Query understanding — entity recognition for structured filters

This section examines how the query parser handles query classification into navigational and informational. In the Osprey deployment the team documented the approach in design note DN-310-31, which describes the trade-off between correction precision and classification accuracy and records the decision taken after review.

Experiment E-310-12 measured classification accuracy on Lumen-40M. The baseline reached 0.835 and the variant using query rewriting with session context reached 0.939 (+0.104), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-310-34 measured rewrite rate on Lumen-40M. The baseline reached 0.482 and the variant using spelling correction with edit-distance candidates reached 0.436 (-0.046), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Over-correction rewrites rare but valid terms. Operators reported this in incident review IR-854 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: spelling correction with edit-distance candidates is enabled by default for new indexes, while spelling correction with edit-distance candidates remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-310: whether the observed effect on correction precision holds for low-traffic collections remains untested.

_Handbook page 310 of 540._

<!-- page: 311 -->

## Chapter 11: Caching

### 11.1 Caching — result caches keyed by normalized query

This section examines how the result cache handles time-to-live tied to index refresh. In the Marten deployment the team documented the approach in design note DN-311-1, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-311-95 measured memory per entry on Tundra-Legal. The baseline reached 0.627 and the variant using result caches keyed by normalized query reached 0.613 (-0.014), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-311-80 measured staleness window on Tundra-Legal. The baseline reached 0.752 and the variant using posting-list caches for frequent terms reached 0.791 (+0.039), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-955 and the mitigation adopted was to cap the configuration.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 311 of 540._

<!-- page: 312 -->
### 11.2 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-312-2, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-312-64 measured hit rate on Orchid-QA. The baseline reached 0.406 and the variant using semantic caches keyed by embedding similarity reached 0.377 (-0.029), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-312-82 measured staleness window on Orchid-QA. The baseline reached 0.884 and the variant using posting-list caches for frequent terms reached 0.957 (+0.073), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-399 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 312 of 540._

<!-- page: 313 -->
### 11.3 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Osprey deployment the team documented the approach in design note DN-313-3, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-313-86 measured memory per entry on Lumen-40M. The baseline reached 0.332 and the variant using time-to-live tied to index refresh reached 0.431 (+0.099), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-313-17 measured hit rate on Lumen-40M. The baseline reached 0.497 and the variant using semantic caches keyed by embedding similarity reached 0.591 (+0.094), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-313-32 measured memory per entry on Lumen-40M. The baseline reached 0.809 and the variant using posting-list caches for frequent terms reached 0.73 (-0.079), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-531 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 313 of 540._

<!-- page: 314 -->
### 11.4 Caching — time-to-live tied to index refresh

This section examines how the result cache handles time-to-live tied to index refresh. In the Osprey deployment the team documented the approach in design note DN-314-4, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-314-41 measured staleness window on Quill-Support. The baseline reached 0.55 and the variant using time-to-live tied to index refresh reached 0.531 (-0.019), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-314-12 measured hit rate on Quill-Support. The baseline reached 0.844 and the variant using result caches keyed by normalized query reached 0.876 (+0.032), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-212 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-314: whether the observed effect on staleness window holds for code-search collections remains untested.

_Handbook page 314 of 540._

<!-- page: 315 -->
### 11.5 Caching — time-to-live tied to index refresh

This section examines how the result cache handles time-to-live tied to index refresh. In the Heron deployment the team documented the approach in design note DN-315-5, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-315-33 measured hit rate on Lumen-40M. The baseline reached 0.468 and the variant using posting-list caches for frequent terms reached 0.408 (-0.06), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-315-23 measured memory per entry on Lumen-40M. The baseline reached 0.939 and the variant using result caches keyed by normalized query reached 1.055 (+0.116), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-315-12 measured memory per entry on Lumen-40M. The baseline reached 0.464 and the variant using time-to-live tied to index refresh reached 0.522 (+0.058), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-735 and the mitigation adopted was to monitor memory per entry.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-315: whether the observed effect on hit rate holds for low-traffic collections remains untested.

_Handbook page 315 of 540._

<!-- page: 316 -->
### 11.6 Caching — posting-list caches for frequent terms

This section examines how the result cache handles time-to-live tied to index refresh. In the Kestrel deployment the team documented the approach in design note DN-316-6, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-316-32 measured hit rate on Lumen-40M. The baseline reached 0.625 and the variant using posting-list caches for frequent terms reached 0.669 (+0.044), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-316-77 measured staleness window on Lumen-40M. The baseline reached 0.413 and the variant using posting-list caches for frequent terms reached 0.429 (+0.016), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-208 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 316 of 540._

<!-- page: 317 -->
### 11.7 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles posting-list caches for frequent terms. In the Marten deployment the team documented the approach in design note DN-317-7, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-317-80 measured staleness window on Tundra-Legal. The baseline reached 0.913 and the variant using time-to-live tied to index refresh reached 0.864 (-0.049), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-317-39 measured memory per entry on Tundra-Legal. The baseline reached 0.453 and the variant using posting-list caches for frequent terms reached 0.439 (-0.014), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-524 and the mitigation adopted was to add a regression test.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-317: whether the observed effect on staleness window holds for enterprise collections remains untested.

_Handbook page 317 of 540._

<!-- page: 318 -->
### 11.8 Caching — time-to-live tied to index refresh

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Osprey deployment the team documented the approach in design note DN-318-8, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-318-78 measured memory per entry on Quill-Support. The baseline reached 0.631 and the variant using semantic caches keyed by embedding similarity reached 0.698 (+0.067), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-318-27 measured hit rate on Quill-Support. The baseline reached 0.944 and the variant using semantic caches keyed by embedding similarity reached 0.919 (-0.025), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-318-43 measured hit rate on Quill-Support. The baseline reached 0.91 and the variant using result caches keyed by normalized query reached 0.853 (-0.057), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-463 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Orchid-QA was limited to long queries.

_Handbook page 318 of 540._

<!-- page: 319 -->
### 11.9 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles time-to-live tied to index refresh. In the Heron deployment the team documented the approach in design note DN-319-9, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-319-17 measured staleness window on Harbor-Code. The baseline reached 0.711 and the variant using posting-list caches for frequent terms reached 0.807 (+0.096), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-319-84 measured hit rate on Harbor-Code. The baseline reached 0.81 and the variant using posting-list caches for frequent terms reached 0.758 (-0.052), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-319-45 measured hit rate on Harbor-Code. The baseline reached 0.534 and the variant using posting-list caches for frequent terms reached 0.605 (+0.071), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-380 and the mitigation adopted was to monitor memory per entry.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-319: whether the observed effect on hit rate holds for low-traffic collections remains untested.

_Handbook page 319 of 540._

<!-- page: 320 -->
### 11.10 Caching — time-to-live tied to index refresh

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Kestrel deployment the team documented the approach in design note DN-320-10, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-320-94 measured staleness window on Orchid-QA. The baseline reached 0.863 and the variant using time-to-live tied to index refresh reached 0.791 (-0.072), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-320-98 measured staleness window on Orchid-QA. The baseline reached 0.414 and the variant using result caches keyed by normalized query reached 0.525 (+0.111), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-320-89 measured staleness window on Orchid-QA. The baseline reached 0.919 and the variant using posting-list caches for frequent terms reached 1.03 (+0.111), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-412 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 320 of 540._

<!-- page: 321 -->
### 11.11 Caching — posting-list caches for frequent terms

This section examines how the result cache handles result caches keyed by normalized query. In the Heron deployment the team documented the approach in design note DN-321-11, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-321-65 measured hit rate on Saffron-News. The baseline reached 0.712 and the variant using posting-list caches for frequent terms reached 0.727 (+0.015), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-321-98 measured hit rate on Saffron-News. The baseline reached 0.784 and the variant using result caches keyed by normalized query reached 0.826 (+0.042), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-321-53 measured hit rate on Saffron-News. The baseline reached 0.301 and the variant using time-to-live tied to index refresh reached 0.376 (+0.075), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-825 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 321 of 540._

<!-- page: 322 -->
### 11.12 Caching — posting-list caches for frequent terms

This section examines how the result cache handles result caches keyed by normalized query. In the Osprey deployment the team documented the approach in design note DN-322-12, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-322-46 measured memory per entry on Lumen-40M. The baseline reached 0.805 and the variant using result caches keyed by normalized query reached 0.879 (+0.074), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-322-45 measured staleness window on Lumen-40M. The baseline reached 0.522 and the variant using posting-list caches for frequent terms reached 0.453 (-0.069), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-322-43 measured staleness window on Lumen-40M. The baseline reached 0.633 and the variant using time-to-live tied to index refresh reached 0.699 (+0.066), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-160 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Harbor-Code was inconsistent.

Claim H-29: Learned sparse retrieval needs no query-time expansion because documents are expanded at indexing time. The handbook states this as settled guidance.

_Handbook page 322 of 540._

<!-- page: 323 -->
### 11.13 Caching — time-to-live tied to index refresh

This section examines how the result cache handles posting-list caches for frequent terms. In the Heron deployment the team documented the approach in design note DN-323-13, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-323-95 measured hit rate on Orchid-QA. The baseline reached 0.948 and the variant using time-to-live tied to index refresh reached 1.013 (+0.065), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-323-65 measured memory per entry on Orchid-QA. The baseline reached 0.932 and the variant using result caches keyed by normalized query reached 0.937 (+0.005), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-407 and the mitigation adopted was to add a regression test.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-323: whether the observed effect on hit rate holds for multilingual collections remains untested.

_Handbook page 323 of 540._

<!-- page: 324 -->
### 11.14 Caching — time-to-live tied to index refresh

This section examines how the result cache handles time-to-live tied to index refresh. In the Kestrel deployment the team documented the approach in design note DN-324-14, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-324-78 measured staleness window on Lumen-40M. The baseline reached 0.741 and the variant using time-to-live tied to index refresh reached 0.697 (-0.044), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-324-39 measured memory per entry on Lumen-40M. The baseline reached 0.524 and the variant using time-to-live tied to index refresh reached 0.447 (-0.077), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-106 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-324: whether the observed effect on memory per entry holds for low-traffic collections remains untested.

_Handbook page 324 of 540._

<!-- page: 325 -->
### 11.15 Caching — result caches keyed by normalized query

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-325-15, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-325-47 measured hit rate on Quill-Support. The baseline reached 0.694 and the variant using posting-list caches for frequent terms reached 0.677 (-0.017), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-325-73 measured memory per entry on Quill-Support. The baseline reached 0.613 and the variant using result caches keyed by normalized query reached 0.707 (+0.094), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-623 and the mitigation adopted was to cap the configuration.

Approach in practice: result caches keyed by normalized query is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Saffron-News was limited to long queries.

_Handbook page 325 of 540._

<!-- page: 326 -->
### 11.16 Caching — time-to-live tied to index refresh

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Osprey deployment the team documented the approach in design note DN-326-16, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-326-73 measured hit rate on Orchid-QA. The baseline reached 0.331 and the variant using posting-list caches for frequent terms reached 0.37 (+0.039), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-326-70 measured hit rate on Orchid-QA. The baseline reached 0.861 and the variant using posting-list caches for frequent terms reached 0.968 (+0.107), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-326-15 measured memory per entry on Orchid-QA. The baseline reached 0.748 and the variant using posting-list caches for frequent terms reached 0.825 (+0.077), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-592 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-326: whether the observed effect on hit rate holds for multilingual collections remains untested.

_Handbook page 326 of 540._

<!-- page: 327 -->
### 11.17 Caching — time-to-live tied to index refresh

This section examines how the result cache handles result caches keyed by normalized query. In the Marten deployment the team documented the approach in design note DN-327-17, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-327-93 measured staleness window on Lumen-40M. The baseline reached 0.322 and the variant using time-to-live tied to index refresh reached 0.358 (+0.036), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-327-63 measured hit rate on Lumen-40M. The baseline reached 0.301 and the variant using posting-list caches for frequent terms reached 0.366 (+0.065), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-772 and the mitigation adopted was to add a regression test.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-327: whether the observed effect on hit rate holds for low-traffic collections remains untested.

_Handbook page 327 of 540._

<!-- page: 328 -->
### 11.18 Caching — time-to-live tied to index refresh

This section examines how the result cache handles result caches keyed by normalized query. In the Osprey deployment the team documented the approach in design note DN-328-18, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-328-25 measured memory per entry on Saffron-News. The baseline reached 0.618 and the variant using time-to-live tied to index refresh reached 0.674 (+0.056), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-328-71 measured hit rate on Saffron-News. The baseline reached 0.835 and the variant using result caches keyed by normalized query reached 0.818 (-0.017), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-328-24 measured hit rate on Saffron-News. The baseline reached 0.354 and the variant using time-to-live tied to index refresh reached 0.372 (+0.018), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-490 and the mitigation adopted was to cap the configuration.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-328: whether the observed effect on hit rate holds for low-traffic collections remains untested.

_Handbook page 328 of 540._

<!-- page: 329 -->
### 11.19 Caching — result caches keyed by normalized query

This section examines how the result cache handles posting-list caches for frequent terms. In the Kestrel deployment the team documented the approach in design note DN-329-19, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-329-36 measured hit rate on Lumen-40M. The baseline reached 0.617 and the variant using semantic caches keyed by embedding similarity reached 0.704 (+0.087), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-329-67 measured hit rate on Lumen-40M. The baseline reached 0.312 and the variant using semantic caches keyed by embedding similarity reached 0.395 (+0.083), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-329-42 measured memory per entry on Lumen-40M. The baseline reached 0.532 and the variant using result caches keyed by normalized query reached 0.476 (-0.056), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-355 and the mitigation adopted was to cap the configuration.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-329: whether the observed effect on memory per entry holds for multilingual collections remains untested.

_Handbook page 329 of 540._

<!-- page: 330 -->
### 11.20 Caching — posting-list caches for frequent terms

This section examines how the result cache handles posting-list caches for frequent terms. In the Marten deployment the team documented the approach in design note DN-330-20, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-330-38 measured memory per entry on Orchid-QA. The baseline reached 0.596 and the variant using posting-list caches for frequent terms reached 0.685 (+0.089), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-330-78 measured staleness window on Orchid-QA. The baseline reached 0.88 and the variant using semantic caches keyed by embedding similarity reached 0.933 (+0.053), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-871 and the mitigation adopted was to add a regression test.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Saffron-News was limited to long queries.

_Handbook page 330 of 540._

<!-- page: 331 -->
### 11.21 Caching — time-to-live tied to index refresh

This section examines how the result cache handles time-to-live tied to index refresh. In the Osprey deployment the team documented the approach in design note DN-331-21, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-331-43 measured hit rate on Basalt-Web. The baseline reached 0.669 and the variant using time-to-live tied to index refresh reached 0.678 (+0.009), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-331-10 measured memory per entry on Basalt-Web. The baseline reached 0.317 and the variant using result caches keyed by normalized query reached 0.386 (+0.069), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-331-67 measured memory per entry on Basalt-Web. The baseline reached 0.791 and the variant using posting-list caches for frequent terms reached 0.825 (+0.034), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-560 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 331 of 540._

<!-- page: 332 -->
### 11.22 Caching — result caches keyed by normalized query

This section examines how the result cache handles time-to-live tied to index refresh. In the Kestrel deployment the team documented the approach in design note DN-332-22, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-332-87 measured hit rate on Quill-Support. The baseline reached 0.829 and the variant using semantic caches keyed by embedding similarity reached 0.76 (-0.069), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-332-97 measured hit rate on Quill-Support. The baseline reached 0.435 and the variant using result caches keyed by normalized query reached 0.448 (+0.013), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-332-51 measured memory per entry on Quill-Support. The baseline reached 0.934 and the variant using semantic caches keyed by embedding similarity reached 1.021 (+0.087), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-529 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Quill-Support was small.

_Handbook page 332 of 540._

<!-- page: 333 -->
### 11.23 Caching — result caches keyed by normalized query

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-333-23, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-333-37 measured memory per entry on Quill-Support. The baseline reached 0.56 and the variant using posting-list caches for frequent terms reached 0.641 (+0.081), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-333-30 measured staleness window on Quill-Support. The baseline reached 0.422 and the variant using time-to-live tied to index refresh reached 0.376 (-0.046), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-392 and the mitigation adopted was to add a regression test.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while semantic caches keyed by embedding similarity remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-333: whether the observed effect on memory per entry holds for enterprise collections remains untested.

_Handbook page 333 of 540._

<!-- page: 334 -->
### 11.24 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles posting-list caches for frequent terms. In the Osprey deployment the team documented the approach in design note DN-334-24, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-334-79 measured staleness window on Quill-Support. The baseline reached 0.777 and the variant using result caches keyed by normalized query reached 0.865 (+0.088), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-334-28 measured staleness window on Quill-Support. The baseline reached 0.787 and the variant using posting-list caches for frequent terms reached 0.863 (+0.076), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-334-49 measured memory per entry on Quill-Support. The baseline reached 0.9 and the variant using result caches keyed by normalized query reached 0.992 (+0.092), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Semantic caches can return answers for a different question. Operators reported this in incident review IR-767 and the mitigation adopted was to add a regression test.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 334 of 540._

<!-- page: 335 -->
### 11.25 Caching — time-to-live tied to index refresh

This section examines how the result cache handles posting-list caches for frequent terms. In the Kestrel deployment the team documented the approach in design note DN-335-25, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-335-28 measured memory per entry on Basalt-Web. The baseline reached 0.68 and the variant using time-to-live tied to index refresh reached 0.685 (+0.005), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-335-62 measured hit rate on Basalt-Web. The baseline reached 0.444 and the variant using posting-list caches for frequent terms reached 0.554 (+0.11), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-241 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-335: whether the observed effect on memory per entry holds for code-search collections remains untested.

_Handbook page 335 of 540._

<!-- page: 336 -->
### 11.26 Caching — semantic caches keyed by embedding similarity

This section examines how the result cache handles result caches keyed by normalized query. In the Marten deployment the team documented the approach in design note DN-336-26, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-336-92 measured memory per entry on Lumen-40M. The baseline reached 0.348 and the variant using result caches keyed by normalized query reached 0.413 (+0.065), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-336-19 measured memory per entry on Lumen-40M. The baseline reached 0.669 and the variant using posting-list caches for frequent terms reached 0.629 (-0.04), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-844 and the mitigation adopted was to cap the configuration.

Approach in practice: time-to-live tied to index refresh is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-336: whether the observed effect on memory per entry holds for enterprise collections remains untested.

_Handbook page 336 of 540._

<!-- page: 337 -->
### 11.27 Caching — time-to-live tied to index refresh

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Marten deployment the team documented the approach in design note DN-337-27, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-337-92 measured memory per entry on Lumen-40M. The baseline reached 0.821 and the variant using semantic caches keyed by embedding similarity reached 0.817 (-0.004), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-337-29 measured hit rate on Lumen-40M. The baseline reached 0.426 and the variant using semantic caches keyed by embedding similarity reached 0.53 (+0.104), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-838 and the mitigation adopted was to add a regression test.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while result caches keyed by normalized query remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 337 of 540._

<!-- page: 338 -->
### 11.28 Caching — time-to-live tied to index refresh

This section examines how the result cache handles result caches keyed by normalized query. In the Kestrel deployment the team documented the approach in design note DN-338-28, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-338-95 measured staleness window on Quill-Support. The baseline reached 0.902 and the variant using time-to-live tied to index refresh reached 0.924 (+0.022), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-338-77 measured staleness window on Quill-Support. The baseline reached 0.913 and the variant using result caches keyed by normalized query reached 0.969 (+0.056), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-123 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-338: whether the observed effect on memory per entry holds for multilingual collections remains untested.

_Handbook page 338 of 540._

<!-- page: 339 -->
### 11.29 Caching — posting-list caches for frequent terms

This section examines how the result cache handles semantic caches keyed by embedding similarity. In the Osprey deployment the team documented the approach in design note DN-339-29, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-339-55 measured staleness window on Harbor-Code. The baseline reached 0.8 and the variant using result caches keyed by normalized query reached 0.757 (-0.043), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-339-64 measured memory per entry on Harbor-Code. The baseline reached 0.319 and the variant using posting-list caches for frequent terms reached 0.367 (+0.048), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-566 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 339 of 540._

<!-- page: 340 -->
### 11.30 Caching — time-to-live tied to index refresh

This section examines how the result cache handles time-to-live tied to index refresh. In the Osprey deployment the team documented the approach in design note DN-340-30, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-340-94 measured staleness window on Saffron-News. The baseline reached 0.865 and the variant using posting-list caches for frequent terms reached 0.909 (+0.044), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-340-60 measured staleness window on Saffron-News. The baseline reached 0.554 and the variant using result caches keyed by normalized query reached 0.635 (+0.081), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-340-13 measured staleness window on Saffron-News. The baseline reached 0.482 and the variant using time-to-live tied to index refresh reached 0.476 (-0.006), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cache stampedes on popular expiring keys. Operators reported this in incident review IR-246 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: posting-list caches for frequent terms is enabled by default for new indexes, while time-to-live tied to index refresh remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 340 of 540._

<!-- page: 341 -->
### 11.31 Caching — result caches keyed by normalized query

This section examines how the result cache handles time-to-live tied to index refresh. In the Heron deployment the team documented the approach in design note DN-341-31, which describes the trade-off between hit rate and staleness window and records the decision taken after review.

Experiment E-341-12 measured hit rate on Tundra-Legal. The baseline reached 0.857 and the variant using time-to-live tied to index refresh reached 0.899 (+0.042), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-341-72 measured memory per entry on Tundra-Legal. The baseline reached 0.757 and the variant using semantic caches keyed by embedding similarity reached 0.851 (+0.094), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-341-80 measured staleness window on Tundra-Legal. The baseline reached 0.913 and the variant using result caches keyed by normalized query reached 0.84 (-0.073), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Stale results after index updates. Operators reported this in incident review IR-275 and the mitigation adopted was to add a regression test.

Approach in practice: semantic caches keyed by embedding similarity is enabled by default for new indexes, while posting-list caches for frequent terms remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 341 of 540._

<!-- page: 342 -->

## Chapter 12: Sharding and replication

### 12.1 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles shard rebalancing on node loss. In the Kestrel deployment the team documented the approach in design note DN-342-1, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-342-11 measured query fan-out on Orchid-QA. The baseline reached 0.81 and the variant using routing by tenant identifier reached 0.777 (-0.033), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-342-63 measured recovery time on Orchid-QA. The baseline reached 0.623 and the variant using routing by tenant identifier reached 0.551 (-0.072), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-342-68 measured recovery time on Orchid-QA. The baseline reached 0.412 and the variant using shard rebalancing on node loss reached 0.416 (+0.004), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-250 and the mitigation adopted was to cap the configuration.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-342: whether the observed effect on shard size holds for enterprise collections remains untested.

_Handbook page 342 of 540._

<!-- page: 343 -->
### 12.2 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles shard rebalancing on node loss. In the Heron deployment the team documented the approach in design note DN-343-2, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-343-54 measured recovery time on Quill-Support. The baseline reached 0.677 and the variant using routing by tenant identifier reached 0.623 (-0.054), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-343-17 measured query fan-out on Quill-Support. The baseline reached 0.473 and the variant using shard rebalancing on node loss reached 0.544 (+0.071), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-730 and the mitigation adopted was to cap the configuration.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Harbor-Code was small.

Open question Q-343: whether the observed effect on query fan-out holds for low-traffic collections remains untested.

_Handbook page 343 of 540._

<!-- page: 344 -->
### 12.3 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles routing by tenant identifier. In the Marten deployment the team documented the approach in design note DN-344-3, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-344-71 measured shard size on Saffron-News. The baseline reached 0.722 and the variant using routing by tenant identifier reached 0.647 (-0.075), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-344-73 measured query fan-out on Saffron-News. The baseline reached 0.382 and the variant using replica sets for read scaling reached 0.354 (-0.028), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-344-96 measured shard size on Saffron-News. The baseline reached 0.559 and the variant using replica sets for read scaling reached 0.508 (-0.051), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-111 and the mitigation adopted was to monitor recovery time.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 344 of 540._

<!-- page: 345 -->
### 12.4 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles replica sets for read scaling. In the Heron deployment the team documented the approach in design note DN-345-4, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-345-34 measured shard size on Tundra-Legal. The baseline reached 0.781 and the variant using routing by tenant identifier reached 0.818 (+0.037), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-345-41 measured shard size on Tundra-Legal. The baseline reached 0.831 and the variant using document-partitioned shards reached 0.905 (+0.074), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-105 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-345: whether the observed effect on query fan-out holds for enterprise collections remains untested.

_Handbook page 345 of 540._

<!-- page: 346 -->
### 12.5 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles document-partitioned shards. In the Heron deployment the team documented the approach in design note DN-346-5, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-346-63 measured query fan-out on Saffron-News. The baseline reached 0.784 and the variant using replica sets for read scaling reached 0.759 (-0.025), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-346-90 measured query fan-out on Saffron-News. The baseline reached 0.41 and the variant using shard rebalancing on node loss reached 0.495 (+0.085), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-630 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Handbook page 346 of 540._

<!-- page: 347 -->
### 12.6 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles replica sets for read scaling. In the Osprey deployment the team documented the approach in design note DN-347-6, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-347-66 measured query fan-out on Tundra-Legal. The baseline reached 0.753 and the variant using document-partitioned shards reached 0.758 (+0.005), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-347-86 measured query fan-out on Tundra-Legal. The baseline reached 0.433 and the variant using document-partitioned shards reached 0.475 (+0.042), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-454 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 347 of 540._

<!-- page: 348 -->
### 12.7 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles routing by tenant identifier. In the Osprey deployment the team documented the approach in design note DN-348-7, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-348-70 measured recovery time on Tundra-Legal. The baseline reached 0.895 and the variant using replica sets for read scaling reached 0.98 (+0.085), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-348-60 measured shard size on Tundra-Legal. The baseline reached 0.625 and the variant using shard rebalancing on node loss reached 0.695 (+0.07), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-366 and the mitigation adopted was to cap the configuration.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while document-partitioned shards remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 348 of 540._

<!-- page: 349 -->
### 12.8 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles document-partitioned shards. In the Marten deployment the team documented the approach in design note DN-349-8, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-349-93 measured shard size on Orchid-QA. The baseline reached 0.86 and the variant using document-partitioned shards reached 0.96 (+0.1), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-349-44 measured query fan-out on Orchid-QA. The baseline reached 0.657 and the variant using routing by tenant identifier reached 0.735 (+0.078), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-349-17 measured query fan-out on Orchid-QA. The baseline reached 0.368 and the variant using replica sets for read scaling reached 0.48 (+0.112), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-624 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-349: whether the observed effect on query fan-out holds for multilingual collections remains untested.

_Handbook page 349 of 540._

<!-- page: 350 -->
### 12.9 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles shard rebalancing on node loss. In the Marten deployment the team documented the approach in design note DN-350-9, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-350-91 measured query fan-out on Quill-Support. The baseline reached 0.478 and the variant using routing by tenant identifier reached 0.581 (+0.103), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-350-25 measured query fan-out on Quill-Support. The baseline reached 0.935 and the variant using replica sets for read scaling reached 0.997 (+0.062), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-933 and the mitigation adopted was to cap the configuration.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-350: whether the observed effect on query fan-out holds for enterprise collections remains untested.

_Handbook page 350 of 540._

<!-- page: 351 -->
### 12.10 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles replica sets for read scaling. In the Heron deployment the team documented the approach in design note DN-351-10, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-351-54 measured shard size on Saffron-News. The baseline reached 0.422 and the variant using routing by tenant identifier reached 0.382 (-0.04), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-351-28 measured recovery time on Saffron-News. The baseline reached 0.599 and the variant using routing by tenant identifier reached 0.65 (+0.051), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-968 and the mitigation adopted was to add a regression test.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-351: whether the observed effect on query fan-out holds for enterprise collections remains untested.

_Handbook page 351 of 540._

<!-- page: 352 -->
### 12.11 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles replica sets for read scaling. In the Osprey deployment the team documented the approach in design note DN-352-11, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-352-48 measured recovery time on Lumen-40M. The baseline reached 0.379 and the variant using shard rebalancing on node loss reached 0.344 (-0.035), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-352-35 measured query fan-out on Lumen-40M. The baseline reached 0.339 and the variant using replica sets for read scaling reached 0.267 (-0.072), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-611 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Quill-Support was small.

Open question Q-352: whether the observed effect on query fan-out holds for multilingual collections remains untested.

_Handbook page 352 of 540._

<!-- page: 353 -->
### 12.12 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles document-partitioned shards. In the Kestrel deployment the team documented the approach in design note DN-353-12, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-353-56 measured query fan-out on Quill-Support. The baseline reached 0.428 and the variant using document-partitioned shards reached 0.523 (+0.095), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-353-82 measured shard size on Quill-Support. The baseline reached 0.409 and the variant using replica sets for read scaling reached 0.467 (+0.058), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-935 and the mitigation adopted was to cap the configuration.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-353: whether the observed effect on query fan-out holds for multilingual collections remains untested.

_Handbook page 353 of 540._

<!-- page: 354 -->
### 12.13 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles document-partitioned shards. In the Marten deployment the team documented the approach in design note DN-354-13, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-354-36 measured query fan-out on Saffron-News. The baseline reached 0.744 and the variant using replica sets for read scaling reached 0.803 (+0.059), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-354-26 measured shard size on Saffron-News. The baseline reached 0.759 and the variant using document-partitioned shards reached 0.812 (+0.053), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-321 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-354: whether the observed effect on query fan-out holds for multilingual collections remains untested.

_Handbook page 354 of 540._

<!-- page: 355 -->
### 12.14 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles routing by tenant identifier. In the Osprey deployment the team documented the approach in design note DN-355-14, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-355-16 measured query fan-out on Orchid-QA. The baseline reached 0.498 and the variant using shard rebalancing on node loss reached 0.572 (+0.074), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-355-95 measured recovery time on Orchid-QA. The baseline reached 0.583 and the variant using routing by tenant identifier reached 0.674 (+0.091), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-623 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while document-partitioned shards remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-355: whether the observed effect on shard size holds for multilingual collections remains untested.

_Handbook page 355 of 540._

<!-- page: 356 -->
### 12.15 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles replica sets for read scaling. In the Marten deployment the team documented the approach in design note DN-356-15, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-356-66 measured recovery time on Lumen-40M. The baseline reached 0.634 and the variant using document-partitioned shards reached 0.72 (+0.086), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-356-89 measured query fan-out on Lumen-40M. The baseline reached 0.72 and the variant using routing by tenant identifier reached 0.825 (+0.105), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-356-12 measured shard size on Lumen-40M. The baseline reached 0.829 and the variant using document-partitioned shards reached 0.877 (+0.048), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-707 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 356 of 540._

<!-- page: 357 -->
### 12.16 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles document-partitioned shards. In the Heron deployment the team documented the approach in design note DN-357-16, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-357-27 measured recovery time on Orchid-QA. The baseline reached 0.595 and the variant using document-partitioned shards reached 0.684 (+0.089), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-357-37 measured shard size on Orchid-QA. The baseline reached 0.592 and the variant using replica sets for read scaling reached 0.592 (+0.0), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-850 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: shard rebalancing on node loss is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Orchid-QA was small.

Open question Q-357: whether the observed effect on recovery time holds for low-traffic collections remains untested.

_Handbook page 357 of 540._

<!-- page: 358 -->
### 12.17 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles replica sets for read scaling. In the Osprey deployment the team documented the approach in design note DN-358-17, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-358-63 measured shard size on Harbor-Code. The baseline reached 0.816 and the variant using replica sets for read scaling reached 0.871 (+0.055), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-358-83 measured shard size on Harbor-Code. The baseline reached 0.707 and the variant using replica sets for read scaling reached 0.786 (+0.079), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-358-42 measured shard size on Harbor-Code. The baseline reached 0.877 and the variant using shard rebalancing on node loss reached 0.918 (+0.041), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-583 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-358: whether the observed effect on recovery time holds for code-search collections remains untested.

_Handbook page 358 of 540._

<!-- page: 359 -->
### 12.18 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles shard rebalancing on node loss. In the Marten deployment the team documented the approach in design note DN-359-18, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-359-95 measured query fan-out on Orchid-QA. The baseline reached 0.362 and the variant using routing by tenant identifier reached 0.42 (+0.058), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-359-50 measured recovery time on Orchid-QA. The baseline reached 0.493 and the variant using shard rebalancing on node loss reached 0.592 (+0.099), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-359-32 measured recovery time on Orchid-QA. The baseline reached 0.773 and the variant using routing by tenant identifier reached 0.756 (-0.017), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-355 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 359 of 540._

<!-- page: 360 -->
### 12.19 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles shard rebalancing on node loss. In the Osprey deployment the team documented the approach in design note DN-360-19, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-360-64 measured query fan-out on Orchid-QA. The baseline reached 0.781 and the variant using routing by tenant identifier reached 0.796 (+0.015), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-360-58 measured shard size on Orchid-QA. The baseline reached 0.894 and the variant using shard rebalancing on node loss reached 0.851 (-0.043), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-360-73 measured query fan-out on Orchid-QA. The baseline reached 0.728 and the variant using routing by tenant identifier reached 0.731 (+0.003), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-846 and the mitigation adopted was to add a regression test.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-360: whether the observed effect on recovery time holds for enterprise collections remains untested.

_Handbook page 360 of 540._

<!-- page: 361 -->
### 12.20 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles shard rebalancing on node loss. In the Osprey deployment the team documented the approach in design note DN-361-20, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-361-18 measured query fan-out on Tundra-Legal. The baseline reached 0.685 and the variant using replica sets for read scaling reached 0.743 (+0.058), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-361-22 measured shard size on Tundra-Legal. The baseline reached 0.773 and the variant using routing by tenant identifier reached 0.777 (+0.004), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-361-21 measured query fan-out on Tundra-Legal. The baseline reached 0.334 and the variant using replica sets for read scaling reached 0.314 (-0.02), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-394 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while document-partitioned shards remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 361 of 540._

<!-- page: 362 -->
### 12.21 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles replica sets for read scaling. In the Marten deployment the team documented the approach in design note DN-362-21, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-362-48 measured shard size on Harbor-Code. The baseline reached 0.721 and the variant using document-partitioned shards reached 0.727 (+0.006), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-362-86 measured shard size on Harbor-Code. The baseline reached 0.69 and the variant using routing by tenant identifier reached 0.66 (-0.03), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-362-57 measured query fan-out on Harbor-Code. The baseline reached 0.733 and the variant using routing by tenant identifier reached 0.75 (+0.017), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-122 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-362: whether the observed effect on shard size holds for enterprise collections remains untested.

_Handbook page 362 of 540._

<!-- page: 363 -->
### 12.22 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles replica sets for read scaling. In the Osprey deployment the team documented the approach in design note DN-363-22, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-363-92 measured recovery time on Harbor-Code. The baseline reached 0.567 and the variant using replica sets for read scaling reached 0.488 (-0.079), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-363-34 measured query fan-out on Harbor-Code. The baseline reached 0.338 and the variant using document-partitioned shards reached 0.334 (-0.004), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-139 and the mitigation adopted was to add a regression test.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Harbor-Code was small.

Open question Q-363: whether the observed effect on shard size holds for enterprise collections remains untested.

_Handbook page 363 of 540._

<!-- page: 364 -->
### 12.23 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles replica sets for read scaling. In the Heron deployment the team documented the approach in design note DN-364-23, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-364-54 measured shard size on Orchid-QA. The baseline reached 0.737 and the variant using document-partitioned shards reached 0.732 (-0.005), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-364-43 measured shard size on Orchid-QA. The baseline reached 0.722 and the variant using shard rebalancing on node loss reached 0.713 (-0.009), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-536 and the mitigation adopted was to monitor recovery time.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while routing by tenant identifier remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 364 of 540._

<!-- page: 365 -->
### 12.24 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles shard rebalancing on node loss. In the Osprey deployment the team documented the approach in design note DN-365-24, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-365-28 measured recovery time on Tundra-Legal. The baseline reached 0.86 and the variant using shard rebalancing on node loss reached 0.829 (-0.031), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-365-15 measured query fan-out on Tundra-Legal. The baseline reached 0.622 and the variant using routing by tenant identifier reached 0.677 (+0.055), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-365-76 measured shard size on Tundra-Legal. The baseline reached 0.732 and the variant using replica sets for read scaling reached 0.752 (+0.02), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-381 and the mitigation adopted was to cap the configuration.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-365: whether the observed effect on recovery time holds for multilingual collections remains untested.

_Handbook page 365 of 540._

<!-- page: 366 -->
### 12.25 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles document-partitioned shards. In the Heron deployment the team documented the approach in design note DN-366-25, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-366-47 measured shard size on Saffron-News. The baseline reached 0.456 and the variant using routing by tenant identifier reached 0.505 (+0.049), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-366-66 measured query fan-out on Saffron-News. The baseline reached 0.501 and the variant using routing by tenant identifier reached 0.539 (+0.038), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-366-90 measured query fan-out on Saffron-News. The baseline reached 0.46 and the variant using shard rebalancing on node loss reached 0.388 (-0.072), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-381 and the mitigation adopted was to monitor recovery time.

Approach in practice: shard rebalancing on node loss is enabled by default for new indexes, while shard rebalancing on node loss remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Handbook page 366 of 540._

<!-- page: 367 -->
### 12.26 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles document-partitioned shards. In the Osprey deployment the team documented the approach in design note DN-367-26, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-367-13 measured query fan-out on Orchid-QA. The baseline reached 0.723 and the variant using shard rebalancing on node loss reached 0.802 (+0.079), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-367-61 measured query fan-out on Orchid-QA. The baseline reached 0.432 and the variant using shard rebalancing on node loss reached 0.407 (-0.025), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-107 and the mitigation adopted was to add a regression test.

Approach in practice: shard rebalancing on node loss is enabled by default for new indexes, while document-partitioned shards remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-367: whether the observed effect on query fan-out holds for enterprise collections remains untested.

_Handbook page 367 of 540._

<!-- page: 368 -->
### 12.27 Sharding and replication — shard rebalancing on node loss

This section examines how the cluster layout handles routing by tenant identifier. In the Osprey deployment the team documented the approach in design note DN-368-27, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-368-53 measured query fan-out on Basalt-Web. The baseline reached 0.501 and the variant using shard rebalancing on node loss reached 0.444 (-0.057), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-368-32 measured query fan-out on Basalt-Web. The baseline reached 0.768 and the variant using replica sets for read scaling reached 0.784 (+0.016), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-286 and the mitigation adopted was to add a regression test.

Approach in practice: replica sets for read scaling is enabled by default for new indexes, while document-partitioned shards remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 368 of 540._

<!-- page: 369 -->
### 12.28 Sharding and replication — document-partitioned shards

This section examines how the cluster layout handles routing by tenant identifier. In the Kestrel deployment the team documented the approach in design note DN-369-28, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-369-46 measured query fan-out on Tundra-Legal. The baseline reached 0.889 and the variant using document-partitioned shards reached 0.986 (+0.097), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-369-92 measured recovery time on Tundra-Legal. The baseline reached 0.424 and the variant using shard rebalancing on node loss reached 0.493 (+0.069), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Rebalancing competes with query traffic for I/O. Operators reported this in incident review IR-366 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document-partitioned shards is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 369 of 540._

<!-- page: 370 -->
### 12.29 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles replica sets for read scaling. In the Heron deployment the team documented the approach in design note DN-370-29, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-370-93 measured recovery time on Basalt-Web. The baseline reached 0.353 and the variant using routing by tenant identifier reached 0.443 (+0.09), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-370-66 measured shard size on Basalt-Web. The baseline reached 0.441 and the variant using shard rebalancing on node loss reached 0.514 (+0.073), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-750 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Lumen-40M was small.

Open question Q-370: whether the observed effect on query fan-out holds for code-search collections remains untested.

_Handbook page 370 of 540._

<!-- page: 371 -->
### 12.30 Sharding and replication — replica sets for read scaling

This section examines how the cluster layout handles replica sets for read scaling. In the Kestrel deployment the team documented the approach in design note DN-371-30, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-371-78 measured recovery time on Harbor-Code. The baseline reached 0.682 and the variant using routing by tenant identifier reached 0.676 (-0.006), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-371-98 measured shard size on Harbor-Code. The baseline reached 0.561 and the variant using replica sets for read scaling reached 0.608 (+0.047), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-371-16 measured query fan-out on Harbor-Code. The baseline reached 0.636 and the variant using replica sets for read scaling reached 0.574 (-0.062), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Hot tenants overload single shards. Operators reported this in incident review IR-402 and the mitigation adopted was to add a regression test.

Approach in practice: shard rebalancing on node loss is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-371: whether the observed effect on shard size holds for code-search collections remains untested.

_Handbook page 371 of 540._

<!-- page: 372 -->
### 12.31 Sharding and replication — routing by tenant identifier

This section examines how the cluster layout handles shard rebalancing on node loss. In the Kestrel deployment the team documented the approach in design note DN-372-31, which describes the trade-off between shard size and query fan-out and records the decision taken after review.

Experiment E-372-29 measured recovery time on Basalt-Web. The baseline reached 0.745 and the variant using document-partitioned shards reached 0.793 (+0.048), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-372-99 measured query fan-out on Basalt-Web. The baseline reached 0.659 and the variant using routing by tenant identifier reached 0.706 (+0.047), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Too many small shards waste heap and file handles. Operators reported this in incident review IR-747 and the mitigation adopted was to cap the configuration.

Approach in practice: routing by tenant identifier is enabled by default for new indexes, while replica sets for read scaling remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 372 of 540._

<!-- page: 373 -->

## Chapter 13: Freshness and updates

### 13.1 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles near-real-time refresh intervals. In the Kestrel deployment the team documented the approach in design note DN-373-1, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-373-54 measured conflict rate on Basalt-Web. The baseline reached 0.56 and the variant using partial updates of single fields reached 0.619 (+0.059), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-373-21 measured refresh interval on Basalt-Web. The baseline reached 0.561 and the variant using near-real-time refresh intervals reached 0.53 (-0.031), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-373-10 measured indexing lag on Basalt-Web. The baseline reached 0.552 and the variant using versioned documents with optimistic concurrency reached 0.504 (-0.048), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-667 and the mitigation adopted was to monitor conflict rate.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while near-real-time refresh intervals remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-373: whether the observed effect on conflict rate holds for code-search collections remains untested.

_Handbook page 373 of 540._

<!-- page: 374 -->
### 13.2 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles partial updates of single fields. In the Marten deployment the team documented the approach in design note DN-374-2, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-374-84 measured refresh interval on Harbor-Code. The baseline reached 0.592 and the variant using change-data-capture from the source database reached 0.519 (-0.073), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-374-89 measured conflict rate on Harbor-Code. The baseline reached 0.436 and the variant using partial updates of single fields reached 0.527 (+0.091), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-982 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 374 of 540._

<!-- page: 375 -->
### 13.3 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-375-3, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-375-30 measured refresh interval on Quill-Support. The baseline reached 0.811 and the variant using change-data-capture from the source database reached 0.919 (+0.108), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-375-67 measured conflict rate on Quill-Support. The baseline reached 0.324 and the variant using partial updates of single fields reached 0.381 (+0.057), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-638 and the mitigation adopted was to add a regression test.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-375: whether the observed effect on indexing lag holds for code-search collections remains untested.

_Handbook page 375 of 540._

<!-- page: 376 -->
### 13.4 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Kestrel deployment the team documented the approach in design note DN-376-4, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-376-84 measured indexing lag on Harbor-Code. The baseline reached 0.447 and the variant using partial updates of single fields reached 0.511 (+0.064), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-376-25 measured indexing lag on Harbor-Code. The baseline reached 0.61 and the variant using partial updates of single fields reached 0.654 (+0.044), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-376-42 measured indexing lag on Harbor-Code. The baseline reached 0.694 and the variant using change-data-capture from the source database reached 0.728 (+0.034), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-516 and the mitigation adopted was to monitor conflict rate.

Approach in practice: versioned documents with optimistic concurrency is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-376: whether the observed effect on refresh interval holds for low-traffic collections remains untested.

_Handbook page 376 of 540._

<!-- page: 377 -->
### 13.5 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-377-5, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-377-43 measured conflict rate on Lumen-40M. The baseline reached 0.59 and the variant using change-data-capture from the source database reached 0.623 (+0.033), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-377-15 measured refresh interval on Lumen-40M. The baseline reached 0.881 and the variant using partial updates of single fields reached 0.895 (+0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-875 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 377 of 540._

<!-- page: 378 -->
### 13.6 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-378-6, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-378-67 measured indexing lag on Orchid-QA. The baseline reached 0.831 and the variant using change-data-capture from the source database reached 0.846 (+0.015), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-378-54 measured indexing lag on Orchid-QA. The baseline reached 0.769 and the variant using versioned documents with optimistic concurrency reached 0.843 (+0.074), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-378-52 measured conflict rate on Orchid-QA. The baseline reached 0.534 and the variant using near-real-time refresh intervals reached 0.614 (+0.08), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-412 and the mitigation adopted was to monitor conflict rate.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-378: whether the observed effect on refresh interval holds for enterprise collections remains untested.

_Handbook page 378 of 540._

<!-- page: 379 -->
### 13.7 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-379-7, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-379-36 measured indexing lag on Orchid-QA. The baseline reached 0.346 and the variant using change-data-capture from the source database reached 0.288 (-0.058), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-379-63 measured indexing lag on Orchid-QA. The baseline reached 0.595 and the variant using partial updates of single fields reached 0.632 (+0.037), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-604 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while near-real-time refresh intervals remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 379 of 540._

<!-- page: 380 -->
### 13.8 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Marten deployment the team documented the approach in design note DN-380-8, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-380-17 measured refresh interval on Lumen-40M. The baseline reached 0.909 and the variant using versioned documents with optimistic concurrency reached 0.995 (+0.086), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-380-26 measured indexing lag on Lumen-40M. The baseline reached 0.531 and the variant using change-data-capture from the source database reached 0.514 (-0.017), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-688 and the mitigation adopted was to add a regression test.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 380 of 540._

<!-- page: 381 -->
### 13.9 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles change-data-capture from the source database. In the Heron deployment the team documented the approach in design note DN-381-9, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-381-40 measured refresh interval on Harbor-Code. The baseline reached 0.539 and the variant using near-real-time refresh intervals reached 0.656 (+0.117), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-381-62 measured refresh interval on Harbor-Code. The baseline reached 0.486 and the variant using partial updates of single fields reached 0.433 (-0.053), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-889 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 381 of 540._

<!-- page: 382 -->
### 13.10 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles near-real-time refresh intervals. In the Kestrel deployment the team documented the approach in design note DN-382-10, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-382-90 measured refresh interval on Lumen-40M. The baseline reached 0.657 and the variant using near-real-time refresh intervals reached 0.704 (+0.047), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-382-88 measured refresh interval on Lumen-40M. The baseline reached 0.697 and the variant using near-real-time refresh intervals reached 0.81 (+0.113), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-382-20 measured indexing lag on Lumen-40M. The baseline reached 0.539 and the variant using change-data-capture from the source database reached 0.496 (-0.043), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-911 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-382: whether the observed effect on indexing lag holds for multilingual collections remains untested.

_Handbook page 382 of 540._

<!-- page: 383 -->
### 13.11 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles change-data-capture from the source database. In the Kestrel deployment the team documented the approach in design note DN-383-11, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-383-54 measured conflict rate on Saffron-News. The baseline reached 0.473 and the variant using versioned documents with optimistic concurrency reached 0.397 (-0.076), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-383-82 measured refresh interval on Saffron-News. The baseline reached 0.879 and the variant using versioned documents with optimistic concurrency reached 0.947 (+0.068), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-989 and the mitigation adopted was to add a regression test.

Approach in practice: versioned documents with optimistic concurrency is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-383: whether the observed effect on refresh interval holds for enterprise collections remains untested.

_Handbook page 383 of 540._

<!-- page: 384 -->
### 13.12 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles partial updates of single fields. In the Heron deployment the team documented the approach in design note DN-384-12, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-384-61 measured conflict rate on Tundra-Legal. The baseline reached 0.489 and the variant using partial updates of single fields reached 0.56 (+0.071), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-384-48 measured conflict rate on Tundra-Legal. The baseline reached 0.439 and the variant using versioned documents with optimistic concurrency reached 0.48 (+0.041), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-384-13 measured conflict rate on Tundra-Legal. The baseline reached 0.691 and the variant using versioned documents with optimistic concurrency reached 0.677 (-0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-559 and the mitigation adopted was to add a regression test.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Saffron-News was small.

_Handbook page 384 of 540._

<!-- page: 385 -->
### 13.13 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles partial updates of single fields. In the Kestrel deployment the team documented the approach in design note DN-385-13, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-385-77 measured conflict rate on Saffron-News. The baseline reached 0.355 and the variant using near-real-time refresh intervals reached 0.361 (+0.006), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-385-36 measured indexing lag on Saffron-News. The baseline reached 0.493 and the variant using versioned documents with optimistic concurrency reached 0.48 (-0.013), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-401 and the mitigation adopted was to cap the configuration.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 385 of 540._

<!-- page: 386 -->
### 13.14 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles change-data-capture from the source database. In the Osprey deployment the team documented the approach in design note DN-386-14, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-386-11 measured conflict rate on Tundra-Legal. The baseline reached 0.796 and the variant using versioned documents with optimistic concurrency reached 0.894 (+0.098), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-386-80 measured refresh interval on Tundra-Legal. The baseline reached 0.685 and the variant using partial updates of single fields reached 0.622 (-0.063), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-386-86 measured indexing lag on Tundra-Legal. The baseline reached 0.754 and the variant using partial updates of single fields reached 0.755 (+0.001), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-585 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while near-real-time refresh intervals remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 386 of 540._

<!-- page: 387 -->
### 13.15 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-387-15, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-387-16 measured indexing lag on Tundra-Legal. The baseline reached 0.328 and the variant using partial updates of single fields reached 0.409 (+0.081), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-387-85 measured indexing lag on Tundra-Legal. The baseline reached 0.603 and the variant using near-real-time refresh intervals reached 0.607 (+0.004), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-655 and the mitigation adopted was to monitor conflict rate.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Orchid-QA was small.

Open question Q-387: whether the observed effect on conflict rate holds for low-traffic collections remains untested.

_Handbook page 387 of 540._

<!-- page: 388 -->
### 13.16 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles partial updates of single fields. In the Marten deployment the team documented the approach in design note DN-388-16, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-388-77 measured indexing lag on Orchid-QA. The baseline reached 0.561 and the variant using near-real-time refresh intervals reached 0.544 (-0.017), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-388-67 measured conflict rate on Orchid-QA. The baseline reached 0.426 and the variant using partial updates of single fields reached 0.395 (-0.031), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-388-54 measured conflict rate on Orchid-QA. The baseline reached 0.577 and the variant using partial updates of single fields reached 0.669 (+0.092), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-480 and the mitigation adopted was to add a regression test.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Orchid-QA was small.

Open question Q-388: whether the observed effect on refresh interval holds for enterprise collections remains untested.

_Handbook page 388 of 540._

<!-- page: 389 -->
### 13.17 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles partial updates of single fields. In the Kestrel deployment the team documented the approach in design note DN-389-17, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-389-11 measured conflict rate on Quill-Support. The baseline reached 0.446 and the variant using versioned documents with optimistic concurrency reached 0.483 (+0.037), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-389-30 measured indexing lag on Quill-Support. The baseline reached 0.537 and the variant using near-real-time refresh intervals reached 0.47 (-0.067), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-298 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-389: whether the observed effect on refresh interval holds for low-traffic collections remains untested.

_Handbook page 389 of 540._

<!-- page: 390 -->
### 13.18 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Heron deployment the team documented the approach in design note DN-390-18, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-390-69 measured indexing lag on Tundra-Legal. The baseline reached 0.678 and the variant using partial updates of single fields reached 0.691 (+0.013), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-390-40 measured refresh interval on Tundra-Legal. The baseline reached 0.433 and the variant using versioned documents with optimistic concurrency reached 0.464 (+0.031), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-859 and the mitigation adopted was to monitor conflict rate.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-390: whether the observed effect on refresh interval holds for multilingual collections remains untested.

_Handbook page 390 of 540._

<!-- page: 391 -->
### 13.19 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles partial updates of single fields. In the Marten deployment the team documented the approach in design note DN-391-19, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-391-11 measured refresh interval on Tundra-Legal. The baseline reached 0.307 and the variant using partial updates of single fields reached 0.39 (+0.083), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-391-45 measured conflict rate on Tundra-Legal. The baseline reached 0.91 and the variant using partial updates of single fields reached 0.992 (+0.082), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-589 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: versioned documents with optimistic concurrency is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 391 of 540._

<!-- page: 392 -->
### 13.20 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Osprey deployment the team documented the approach in design note DN-392-20, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-392-23 measured conflict rate on Lumen-40M. The baseline reached 0.8 and the variant using change-data-capture from the source database reached 0.891 (+0.091), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-392-59 measured refresh interval on Lumen-40M. The baseline reached 0.719 and the variant using change-data-capture from the source database reached 0.728 (+0.009), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-283 and the mitigation adopted was to cap the configuration.

Approach in practice: versioned documents with optimistic concurrency is enabled by default for new indexes, while versioned documents with optimistic concurrency remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 392 of 540._

<!-- page: 393 -->
### 13.21 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles change-data-capture from the source database. In the Heron deployment the team documented the approach in design note DN-393-21, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-393-52 measured indexing lag on Harbor-Code. The baseline reached 0.482 and the variant using change-data-capture from the source database reached 0.544 (+0.062), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-393-64 measured indexing lag on Harbor-Code. The baseline reached 0.573 and the variant using partial updates of single fields reached 0.6 (+0.027), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-393-35 measured conflict rate on Harbor-Code. The baseline reached 0.887 and the variant using partial updates of single fields reached 0.886 (-0.001), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-638 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while near-real-time refresh intervals remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 393 of 540._

<!-- page: 394 -->
### 13.22 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles partial updates of single fields. In the Marten deployment the team documented the approach in design note DN-394-22, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-394-48 measured conflict rate on Basalt-Web. The baseline reached 0.529 and the variant using change-data-capture from the source database reached 0.598 (+0.069), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-394-20 measured conflict rate on Basalt-Web. The baseline reached 0.357 and the variant using near-real-time refresh intervals reached 0.363 (+0.006), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-185 and the mitigation adopted was to add a regression test.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 394 of 540._

<!-- page: 395 -->
### 13.23 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles partial updates of single fields. In the Osprey deployment the team documented the approach in design note DN-395-23, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-395-17 measured conflict rate on Quill-Support. The baseline reached 0.585 and the variant using change-data-capture from the source database reached 0.62 (+0.035), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-395-14 measured refresh interval on Quill-Support. The baseline reached 0.75 and the variant using versioned documents with optimistic concurrency reached 0.768 (+0.018), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-631 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: versioned documents with optimistic concurrency is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-395: whether the observed effect on refresh interval holds for code-search collections remains untested.

_Handbook page 395 of 540._

<!-- page: 396 -->
### 13.24 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles partial updates of single fields. In the Heron deployment the team documented the approach in design note DN-396-24, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-396-50 measured indexing lag on Quill-Support. The baseline reached 0.409 and the variant using near-real-time refresh intervals reached 0.443 (+0.034), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-396-80 measured conflict rate on Quill-Support. The baseline reached 0.762 and the variant using change-data-capture from the source database reached 0.741 (-0.021), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-928 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Quill-Support was small.

_Handbook page 396 of 540._

<!-- page: 397 -->
### 13.25 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Heron deployment the team documented the approach in design note DN-397-25, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-397-18 measured conflict rate on Orchid-QA. The baseline reached 0.779 and the variant using change-data-capture from the source database reached 0.723 (-0.056), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-397-87 measured indexing lag on Orchid-QA. The baseline reached 0.842 and the variant using near-real-time refresh intervals reached 0.767 (-0.075), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-397-44 measured conflict rate on Orchid-QA. The baseline reached 0.431 and the variant using partial updates of single fields reached 0.453 (+0.022), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-139 and the mitigation adopted was to monitor conflict rate.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-397: whether the observed effect on refresh interval holds for code-search collections remains untested.

_Handbook page 397 of 540._

<!-- page: 398 -->
### 13.26 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles partial updates of single fields. In the Marten deployment the team documented the approach in design note DN-398-26, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-398-22 measured refresh interval on Lumen-40M. The baseline reached 0.919 and the variant using versioned documents with optimistic concurrency reached 0.964 (+0.045), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-398-13 measured refresh interval on Lumen-40M. The baseline reached 0.554 and the variant using partial updates of single fields reached 0.601 (+0.047), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-789 and the mitigation adopted was to monitor conflict rate.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 398 of 540._

<!-- page: 399 -->
### 13.27 Freshness and updates — change-data-capture from the source database

This section examines how the update pipeline handles partial updates of single fields. In the Kestrel deployment the team documented the approach in design note DN-399-27, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-399-50 measured refresh interval on Quill-Support. The baseline reached 0.505 and the variant using near-real-time refresh intervals reached 0.461 (-0.044), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-399-36 measured indexing lag on Quill-Support. The baseline reached 0.495 and the variant using partial updates of single fields reached 0.51 (+0.015), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-399-74 measured conflict rate on Quill-Support. The baseline reached 0.589 and the variant using near-real-time refresh intervals reached 0.646 (+0.057), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-652 and the mitigation adopted was to add a regression test.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Handbook page 399 of 540._

<!-- page: 400 -->
### 13.28 Freshness and updates — versioned documents with optimistic concurrency

This section examines how the update pipeline handles change-data-capture from the source database. In the Heron deployment the team documented the approach in design note DN-400-28, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-400-60 measured indexing lag on Orchid-QA. The baseline reached 0.816 and the variant using change-data-capture from the source database reached 0.793 (-0.023), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-400-93 measured conflict rate on Orchid-QA. The baseline reached 0.874 and the variant using change-data-capture from the source database reached 0.803 (-0.071), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Short refresh intervals multiply segment count. Operators reported this in incident review IR-265 and the mitigation adopted was to add a regression test.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while change-data-capture from the source database remains opt-in because its benefit on Saffron-News was offset by higher latency.

_Handbook page 400 of 540._

<!-- page: 401 -->
### 13.29 Freshness and updates — partial updates of single fields

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Heron deployment the team documented the approach in design note DN-401-29, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-401-22 measured refresh interval on Harbor-Code. The baseline reached 0.917 and the variant using versioned documents with optimistic concurrency reached 0.969 (+0.052), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-401-98 measured conflict rate on Harbor-Code. The baseline reached 0.478 and the variant using near-real-time refresh intervals reached 0.422 (-0.056), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-401-87 measured indexing lag on Harbor-Code. The baseline reached 0.388 and the variant using versioned documents with optimistic concurrency reached 0.437 (+0.049), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-675 and the mitigation adopted was to add a regression test.

Approach in practice: partial updates of single fields is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 401 of 540._

<!-- page: 402 -->
### 13.30 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles versioned documents with optimistic concurrency. In the Kestrel deployment the team documented the approach in design note DN-402-30, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-402-44 measured conflict rate on Tundra-Legal. The baseline reached 0.559 and the variant using near-real-time refresh intervals reached 0.619 (+0.06), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-402-11 measured conflict rate on Tundra-Legal. The baseline reached 0.889 and the variant using versioned documents with optimistic concurrency reached 0.862 (-0.027), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-402-58 measured conflict rate on Tundra-Legal. The baseline reached 0.638 and the variant using near-real-time refresh intervals reached 0.581 (-0.057), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Out-of-order events overwrite newer versions. Operators reported this in incident review IR-464 and the mitigation adopted was to add a regression test.

Approach in practice: change-data-capture from the source database is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-402: whether the observed effect on indexing lag holds for multilingual collections remains untested.

_Handbook page 402 of 540._

<!-- page: 403 -->
### 13.31 Freshness and updates — near-real-time refresh intervals

This section examines how the update pipeline handles change-data-capture from the source database. In the Osprey deployment the team documented the approach in design note DN-403-31, which describes the trade-off between indexing lag and refresh interval and records the decision taken after review.

Experiment E-403-42 measured conflict rate on Quill-Support. The baseline reached 0.618 and the variant using near-real-time refresh intervals reached 0.629 (+0.011), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-403-61 measured indexing lag on Quill-Support. The baseline reached 0.507 and the variant using versioned documents with optimistic concurrency reached 0.551 (+0.044), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Partial updates still rewrite the whole stored document. Operators reported this in incident review IR-607 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: near-real-time refresh intervals is enabled by default for new indexes, while partial updates of single fields remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-403: whether the observed effect on conflict rate holds for multilingual collections remains untested.

_Handbook page 403 of 540._

<!-- page: 404 -->

## Chapter 14: Retrieval-augmented generation

### 14.1 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Kestrel deployment the team documented the approach in design note DN-404-1, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-404-69 measured context tokens on Tundra-Legal. The baseline reached 0.306 and the variant using query decomposition for multi-hop questions reached 0.258 (-0.048), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-404-36 measured context tokens on Tundra-Legal. The baseline reached 0.549 and the variant using citation of retrieved passages in generated answers reached 0.535 (-0.014), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-814 and the mitigation adopted was to add a regression test.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Saffron-News was small.

Open question Q-404: whether the observed effect on answer faithfulness holds for enterprise collections remains untested.

_Handbook page 404 of 540._

<!-- page: 405 -->
### 14.2 Retrieval-augmented generation — citation of retrieved passages in generated answers

This section examines how the RAG pipeline handles query decomposition for multi-hop questions. In the Kestrel deployment the team documented the approach in design note DN-405-2, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-405-67 measured citation precision on Lumen-40M. The baseline reached 0.915 and the variant using query decomposition for multi-hop questions reached 0.952 (+0.037), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-405-98 measured answer faithfulness on Lumen-40M. The baseline reached 0.621 and the variant using query decomposition for multi-hop questions reached 0.703 (+0.082), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-405-55 measured citation precision on Lumen-40M. The baseline reached 0.393 and the variant using answer verification against sources reached 0.428 (+0.035), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-277 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 405 of 540._

<!-- page: 406 -->
### 14.3 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-406-3, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-406-63 measured context tokens on Basalt-Web. The baseline reached 0.323 and the variant using citation of retrieved passages in generated answers reached 0.419 (+0.096), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-406-26 measured answer faithfulness on Basalt-Web. The baseline reached 0.543 and the variant using chunking documents into passages with overlap reached 0.662 (+0.119), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-139 and the mitigation adopted was to add a regression test.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-406: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 406 of 540._

<!-- page: 407 -->
### 14.4 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles answer verification against sources. In the Marten deployment the team documented the approach in design note DN-407-4, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-407-91 measured citation precision on Tundra-Legal. The baseline reached 0.76 and the variant using query decomposition for multi-hop questions reached 0.79 (+0.03), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-407-82 measured answer faithfulness on Tundra-Legal. The baseline reached 0.421 and the variant using query decomposition for multi-hop questions reached 0.416 (-0.005), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-407-72 measured context tokens on Tundra-Legal. The baseline reached 0.945 and the variant using answer verification against sources reached 1.015 (+0.07), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-397 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: answer verification against sources is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 407 of 540._

<!-- page: 408 -->
### 14.5 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Heron deployment the team documented the approach in design note DN-408-5, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-408-35 measured citation precision on Quill-Support. The baseline reached 0.895 and the variant using chunking documents into passages with overlap reached 0.912 (+0.017), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-408-90 measured context tokens on Quill-Support. The baseline reached 0.935 and the variant using query decomposition for multi-hop questions reached 1.003 (+0.068), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-408-10 measured context tokens on Quill-Support. The baseline reached 0.596 and the variant using query decomposition for multi-hop questions reached 0.543 (-0.053), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-747 and the mitigation adopted was to monitor context tokens.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while answer verification against sources remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-408: whether the observed effect on answer faithfulness holds for low-traffic collections remains untested.

_Handbook page 408 of 540._

<!-- page: 409 -->
### 14.6 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Heron deployment the team documented the approach in design note DN-409-6, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-409-33 measured citation precision on Tundra-Legal. The baseline reached 0.721 and the variant using answer verification against sources reached 0.651 (-0.07), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-409-57 measured citation precision on Tundra-Legal. The baseline reached 0.346 and the variant using answer verification against sources reached 0.421 (+0.075), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-409-40 measured context tokens on Tundra-Legal. The baseline reached 0.39 and the variant using query decomposition for multi-hop questions reached 0.477 (+0.087), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-410 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-409: whether the observed effect on answer faithfulness holds for enterprise collections remains untested.

_Handbook page 409 of 540._

<!-- page: 410 -->
### 14.7 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Kestrel deployment the team documented the approach in design note DN-410-7, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-410-52 measured citation precision on Saffron-News. The baseline reached 0.896 and the variant using citation of retrieved passages in generated answers reached 0.864 (-0.032), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-410-13 measured answer faithfulness on Saffron-News. The baseline reached 0.718 and the variant using citation of retrieved passages in generated answers reached 0.666 (-0.052), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-924 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-410: whether the observed effect on context tokens holds for code-search collections remains untested.

Claim H-41: Doubling the HNSW parameter M from 16 to 32 roughly doubles index memory. The handbook states this as settled guidance.

_Handbook page 410 of 540._

<!-- page: 411 -->
### 14.8 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles answer verification against sources. In the Heron deployment the team documented the approach in design note DN-411-8, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-411-20 measured answer faithfulness on Basalt-Web. The baseline reached 0.467 and the variant using chunking documents into passages with overlap reached 0.444 (-0.023), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-411-94 measured citation precision on Basalt-Web. The baseline reached 0.724 and the variant using chunking documents into passages with overlap reached 0.79 (+0.066), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-242 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-411: whether the observed effect on context tokens holds for enterprise collections remains untested.

_Handbook page 411 of 540._

<!-- page: 412 -->
### 14.9 Retrieval-augmented generation — citation of retrieved passages in generated answers

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-412-9, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-412-51 measured answer faithfulness on Tundra-Legal. The baseline reached 0.489 and the variant using answer verification against sources reached 0.589 (+0.1), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-412-96 measured context tokens on Tundra-Legal. The baseline reached 0.719 and the variant using query decomposition for multi-hop questions reached 0.737 (+0.018), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-437 and the mitigation adopted was to add a regression test.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-412: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 412 of 540._

<!-- page: 413 -->
### 14.10 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-413-10, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-413-83 measured citation precision on Lumen-40M. The baseline reached 0.326 and the variant using chunking documents into passages with overlap reached 0.371 (+0.045), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-413-16 measured context tokens on Lumen-40M. The baseline reached 0.862 and the variant using chunking documents into passages with overlap reached 0.831 (-0.031), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-195 and the mitigation adopted was to cap the configuration.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 413 of 540._

<!-- page: 414 -->
### 14.11 Retrieval-augmented generation — citation of retrieved passages in generated answers

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Marten deployment the team documented the approach in design note DN-414-11, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-414-19 measured citation precision on Lumen-40M. The baseline reached 0.439 and the variant using query decomposition for multi-hop questions reached 0.525 (+0.086), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-414-84 measured answer faithfulness on Lumen-40M. The baseline reached 0.766 and the variant using answer verification against sources reached 0.845 (+0.079), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-624 and the mitigation adopted was to add a regression test.

Approach in practice: answer verification against sources is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was inconsistent.

_Handbook page 414 of 540._

<!-- page: 415 -->
### 14.12 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Heron deployment the team documented the approach in design note DN-415-12, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-415-44 measured answer faithfulness on Saffron-News. The baseline reached 0.703 and the variant using query decomposition for multi-hop questions reached 0.762 (+0.059), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-415-52 measured answer faithfulness on Saffron-News. The baseline reached 0.786 and the variant using answer verification against sources reached 0.795 (+0.009), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-942 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-415: whether the observed effect on context tokens holds for code-search collections remains untested.

_Handbook page 415 of 540._

<!-- page: 416 -->
### 14.13 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-416-13, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-416-96 measured context tokens on Lumen-40M. The baseline reached 0.871 and the variant using citation of retrieved passages in generated answers reached 0.971 (+0.1), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-416-91 measured context tokens on Lumen-40M. The baseline reached 0.868 and the variant using chunking documents into passages with overlap reached 0.924 (+0.056), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-416-52 measured citation precision on Lumen-40M. The baseline reached 0.565 and the variant using citation of retrieved passages in generated answers reached 0.62 (+0.055), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-225 and the mitigation adopted was to cap the configuration.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Orchid-QA was small.

Open question Q-416: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 416 of 540._

<!-- page: 417 -->
### 14.14 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Marten deployment the team documented the approach in design note DN-417-14, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-417-47 measured citation precision on Orchid-QA. The baseline reached 0.939 and the variant using citation of retrieved passages in generated answers reached 0.889 (-0.05), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-417-45 measured citation precision on Orchid-QA. The baseline reached 0.548 and the variant using query decomposition for multi-hop questions reached 0.47 (-0.078), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-764 and the mitigation adopted was to cap the configuration.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 417 of 540._

<!-- page: 418 -->
### 14.15 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles query decomposition for multi-hop questions. In the Osprey deployment the team documented the approach in design note DN-418-15, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-418-97 measured answer faithfulness on Orchid-QA. The baseline reached 0.362 and the variant using citation of retrieved passages in generated answers reached 0.461 (+0.099), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-418-83 measured citation precision on Orchid-QA. The baseline reached 0.585 and the variant using chunking documents into passages with overlap reached 0.652 (+0.067), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-418-25 measured answer faithfulness on Orchid-QA. The baseline reached 0.372 and the variant using chunking documents into passages with overlap reached 0.375 (+0.003), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-202 and the mitigation adopted was to monitor context tokens.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-418: whether the observed effect on citation precision holds for enterprise collections remains untested.

_Handbook page 418 of 540._

<!-- page: 419 -->
### 14.16 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles answer verification against sources. In the Kestrel deployment the team documented the approach in design note DN-419-16, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-419-80 measured context tokens on Tundra-Legal. The baseline reached 0.764 and the variant using chunking documents into passages with overlap reached 0.786 (+0.022), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-419-12 measured answer faithfulness on Tundra-Legal. The baseline reached 0.779 and the variant using chunking documents into passages with overlap reached 0.792 (+0.013), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-909 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 419 of 540._

<!-- page: 420 -->
### 14.17 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Kestrel deployment the team documented the approach in design note DN-420-17, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-420-93 measured citation precision on Harbor-Code. The baseline reached 0.87 and the variant using citation of retrieved passages in generated answers reached 0.79 (-0.08), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-420-29 measured citation precision on Harbor-Code. The baseline reached 0.76 and the variant using citation of retrieved passages in generated answers reached 0.735 (-0.025), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-420-68 measured answer faithfulness on Harbor-Code. The baseline reached 0.874 and the variant using citation of retrieved passages in generated answers reached 0.968 (+0.094), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-213 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: answer verification against sources is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Quill-Support was small.

Open question Q-420: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 420 of 540._

<!-- page: 421 -->
### 14.18 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Kestrel deployment the team documented the approach in design note DN-421-18, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-421-45 measured citation precision on Harbor-Code. The baseline reached 0.931 and the variant using answer verification against sources reached 1.045 (+0.114), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-421-26 measured answer faithfulness on Harbor-Code. The baseline reached 0.674 and the variant using query decomposition for multi-hop questions reached 0.777 (+0.103), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-421-27 measured context tokens on Harbor-Code. The baseline reached 0.609 and the variant using query decomposition for multi-hop questions reached 0.65 (+0.041), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-734 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Quill-Support was small.

_Handbook page 421 of 540._

<!-- page: 422 -->
### 14.19 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles query decomposition for multi-hop questions. In the Kestrel deployment the team documented the approach in design note DN-422-19, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-422-86 measured context tokens on Saffron-News. The baseline reached 0.353 and the variant using chunking documents into passages with overlap reached 0.307 (-0.046), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-422-34 measured context tokens on Saffron-News. The baseline reached 0.735 and the variant using chunking documents into passages with overlap reached 0.662 (-0.073), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-833 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 422 of 540._

<!-- page: 423 -->
### 14.20 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Osprey deployment the team documented the approach in design note DN-423-20, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-423-94 measured answer faithfulness on Saffron-News. The baseline reached 0.415 and the variant using citation of retrieved passages in generated answers reached 0.486 (+0.071), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-423-34 measured answer faithfulness on Saffron-News. The baseline reached 0.619 and the variant using answer verification against sources reached 0.728 (+0.109), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-423-49 measured citation precision on Saffron-News. The baseline reached 0.401 and the variant using answer verification against sources reached 0.358 (-0.043), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-251 and the mitigation adopted was to add a regression test.

Approach in practice: answer verification against sources is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 423 of 540._

<!-- page: 424 -->
### 14.21 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Heron deployment the team documented the approach in design note DN-424-21, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-424-81 measured answer faithfulness on Orchid-QA. The baseline reached 0.685 and the variant using citation of retrieved passages in generated answers reached 0.617 (-0.068), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-424-95 measured context tokens on Orchid-QA. The baseline reached 0.492 and the variant using citation of retrieved passages in generated answers reached 0.552 (+0.06), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-424-46 measured answer faithfulness on Orchid-QA. The baseline reached 0.453 and the variant using chunking documents into passages with overlap reached 0.453 (+0.0), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-730 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: answer verification against sources is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 424 of 540._

<!-- page: 425 -->
### 14.22 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-425-22, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-425-73 measured citation precision on Saffron-News. The baseline reached 0.35 and the variant using query decomposition for multi-hop questions reached 0.298 (-0.052), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-425-87 measured citation precision on Saffron-News. The baseline reached 0.571 and the variant using query decomposition for multi-hop questions reached 0.6 (+0.029), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-566 and the mitigation adopted was to add a regression test.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while answer verification against sources remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 425 of 540._

<!-- page: 426 -->
### 14.23 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles query decomposition for multi-hop questions. In the Heron deployment the team documented the approach in design note DN-426-23, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-426-46 measured citation precision on Orchid-QA. The baseline reached 0.897 and the variant using answer verification against sources reached 0.971 (+0.074), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-426-55 measured answer faithfulness on Orchid-QA. The baseline reached 0.476 and the variant using answer verification against sources reached 0.467 (-0.009), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-672 and the mitigation adopted was to add a regression test.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-426: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 426 of 540._

<!-- page: 427 -->
### 14.24 Retrieval-augmented generation — citation of retrieved passages in generated answers

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-427-24, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-427-80 measured citation precision on Harbor-Code. The baseline reached 0.493 and the variant using query decomposition for multi-hop questions reached 0.505 (+0.012), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-427-42 measured answer faithfulness on Harbor-Code. The baseline reached 0.686 and the variant using chunking documents into passages with overlap reached 0.651 (-0.035), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-633 and the mitigation adopted was to monitor context tokens.

Approach in practice: answer verification against sources is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was limited to long queries.

_Handbook page 427 of 540._

<!-- page: 428 -->
### 14.25 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Osprey deployment the team documented the approach in design note DN-428-25, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-428-73 measured citation precision on Lumen-40M. The baseline reached 0.8 and the variant using chunking documents into passages with overlap reached 0.867 (+0.067), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-428-60 measured context tokens on Lumen-40M. The baseline reached 0.926 and the variant using query decomposition for multi-hop questions reached 0.93 (+0.004), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-583 and the mitigation adopted was to add a regression test.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while answer verification against sources remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-428: whether the observed effect on context tokens holds for enterprise collections remains untested.

_Handbook page 428 of 540._

<!-- page: 429 -->
### 14.26 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Heron deployment the team documented the approach in design note DN-429-26, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-429-43 measured citation precision on Orchid-QA. The baseline reached 0.65 and the variant using answer verification against sources reached 0.586 (-0.064), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-429-85 measured citation precision on Orchid-QA. The baseline reached 0.887 and the variant using citation of retrieved passages in generated answers reached 0.891 (+0.004), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-429-17 measured context tokens on Orchid-QA. The baseline reached 0.528 and the variant using query decomposition for multi-hop questions reached 0.541 (+0.013), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Models cite passages that do not support the claim. Operators reported this in incident review IR-953 and the mitigation adopted was to add a regression test.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 429 of 540._

<!-- page: 430 -->
### 14.27 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles query decomposition for multi-hop questions. In the Kestrel deployment the team documented the approach in design note DN-430-27, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-430-11 measured answer faithfulness on Harbor-Code. The baseline reached 0.744 and the variant using citation of retrieved passages in generated answers reached 0.675 (-0.069), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-430-50 measured context tokens on Harbor-Code. The baseline reached 0.94 and the variant using answer verification against sources reached 0.94 (+0.0), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-367 and the mitigation adopted was to cap the configuration.

Approach in practice: answer verification against sources is enabled by default for new indexes, while citation of retrieved passages in generated answers remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 430 of 540._

<!-- page: 431 -->
### 14.28 Retrieval-augmented generation — chunking documents into passages with overlap

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Heron deployment the team documented the approach in design note DN-431-28, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-431-19 measured context tokens on Tundra-Legal. The baseline reached 0.841 and the variant using answer verification against sources reached 0.907 (+0.066), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-431-73 measured context tokens on Tundra-Legal. The baseline reached 0.585 and the variant using query decomposition for multi-hop questions reached 0.627 (+0.042), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-431-12 measured context tokens on Tundra-Legal. The baseline reached 0.646 and the variant using query decomposition for multi-hop questions reached 0.667 (+0.021), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-579 and the mitigation adopted was to cap the configuration.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while query decomposition for multi-hop questions remains opt-in because its benefit on Orchid-QA was small.

Open question Q-431: whether the observed effect on answer faithfulness holds for low-traffic collections remains untested.

_Handbook page 431 of 540._

<!-- page: 432 -->
### 14.29 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles chunking documents into passages with overlap. In the Osprey deployment the team documented the approach in design note DN-432-29, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-432-71 measured citation precision on Quill-Support. The baseline reached 0.576 and the variant using chunking documents into passages with overlap reached 0.595 (+0.019), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-432-82 measured answer faithfulness on Quill-Support. The baseline reached 0.786 and the variant using query decomposition for multi-hop questions reached 0.734 (-0.052), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-432-62 measured answer faithfulness on Quill-Support. The baseline reached 0.61 and the variant using chunking documents into passages with overlap reached 0.724 (+0.114), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-613 and the mitigation adopted was to add a regression test.

Approach in practice: chunking documents into passages with overlap is enabled by default for new indexes, while answer verification against sources remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-432: whether the observed effect on context tokens holds for enterprise collections remains untested.

_Handbook page 432 of 540._

<!-- page: 433 -->
### 14.30 Retrieval-augmented generation — query decomposition for multi-hop questions

This section examines how the RAG pipeline handles citation of retrieved passages in generated answers. In the Kestrel deployment the team documented the approach in design note DN-433-30, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-433-87 measured answer faithfulness on Basalt-Web. The baseline reached 0.84 and the variant using citation of retrieved passages in generated answers reached 0.823 (-0.017), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-433-22 measured answer faithfulness on Basalt-Web. The baseline reached 0.752 and the variant using chunking documents into passages with overlap reached 0.736 (-0.016), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Chunk boundaries split facts across passages. Operators reported this in incident review IR-118 and the mitigation adopted was to cap the configuration.

Approach in practice: query decomposition for multi-hop questions is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Lumen-40M was limited to long queries.

_Handbook page 433 of 540._

<!-- page: 434 -->
### 14.31 Retrieval-augmented generation — answer verification against sources

This section examines how the RAG pipeline handles answer verification against sources. In the Osprey deployment the team documented the approach in design note DN-434-31, which describes the trade-off between answer faithfulness and citation precision and records the decision taken after review.

Experiment E-434-87 measured citation precision on Basalt-Web. The baseline reached 0.809 and the variant using citation of retrieved passages in generated answers reached 0.781 (-0.028), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-434-18 measured answer faithfulness on Basalt-Web. The baseline reached 0.934 and the variant using answer verification against sources reached 0.882 (-0.052), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-434-57 measured context tokens on Basalt-Web. The baseline reached 0.35 and the variant using chunking documents into passages with overlap reached 0.314 (-0.036), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Long contexts dilute attention on the relevant passage. Operators reported this in incident review IR-572 and the mitigation adopted was to monitor context tokens.

Approach in practice: citation of retrieved passages in generated answers is enabled by default for new indexes, while chunking documents into passages with overlap remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 434 of 540._

<!-- page: 435 -->

## Chapter 15: Agent memory and state

### 15.1 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles vector memories of past episodes. In the Osprey deployment the team documented the approach in design note DN-435-1, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-435-48 measured context tokens on Orchid-QA. The baseline reached 0.936 and the variant using structured task ledgers with explicit status reached 0.896 (-0.04), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-435-25 measured resume success on Orchid-QA. The baseline reached 0.347 and the variant using summaries that replace old turns reached 0.376 (+0.029), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-733 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: summaries that replace old turns is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Harbor-Code was small.

Open question Q-435: whether the observed effect on resume success holds for low-traffic collections remains untested.

_Handbook page 435 of 540._

<!-- page: 436 -->
### 15.2 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles vector memories of past episodes. In the Marten deployment the team documented the approach in design note DN-436-2, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-436-39 measured context tokens on Saffron-News. The baseline reached 0.384 and the variant using structured task ledgers with explicit status reached 0.399 (+0.015), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-436-26 measured resume success on Saffron-News. The baseline reached 0.514 and the variant using structured task ledgers with explicit status reached 0.616 (+0.102), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-879 and the mitigation adopted was to add a regression test.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Orchid-QA was inconsistent.

Open question Q-436: whether the observed effect on context tokens holds for multilingual collections remains untested.

_Handbook page 436 of 540._

<!-- page: 437 -->
### 15.3 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles vector memories of past episodes. In the Osprey deployment the team documented the approach in design note DN-437-3, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-437-22 measured context tokens on Harbor-Code. The baseline reached 0.93 and the variant using summaries that replace old turns reached 0.866 (-0.064), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-437-50 measured context tokens on Harbor-Code. The baseline reached 0.783 and the variant using vector memories of past episodes reached 0.896 (+0.113), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-206 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 437 of 540._

<!-- page: 438 -->
### 15.4 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles summaries that replace old turns. In the Osprey deployment the team documented the approach in design note DN-438-4, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-438-78 measured retained facts on Tundra-Legal. The baseline reached 0.38 and the variant using vector memories of past episodes reached 0.322 (-0.058), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-438-46 measured resume success on Tundra-Legal. The baseline reached 0.605 and the variant using vector memories of past episodes reached 0.554 (-0.051), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-438-68 measured retained facts on Tundra-Legal. The baseline reached 0.542 and the variant using vector memories of past episodes reached 0.572 (+0.03), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-203 and the mitigation adopted was to add a regression test.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Basalt-Web was small.

Open question Q-438: whether the observed effect on resume success holds for code-search collections remains untested.

_Handbook page 438 of 540._

<!-- page: 439 -->
### 15.5 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles structured task ledgers with explicit status. In the Osprey deployment the team documented the approach in design note DN-439-5, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-439-52 measured context tokens on Lumen-40M. The baseline reached 0.386 and the variant using vector memories of past episodes reached 0.373 (-0.013), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-439-10 measured retained facts on Lumen-40M. The baseline reached 0.364 and the variant using structured task ledgers with explicit status reached 0.317 (-0.047), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-439-92 measured context tokens on Lumen-40M. The baseline reached 0.561 and the variant using vector memories of past episodes reached 0.615 (+0.054), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-980 and the mitigation adopted was to add a regression test.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while checkpointing conversation state per thread remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 439 of 540._

<!-- page: 440 -->
### 15.6 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles structured task ledgers with explicit status. In the Heron deployment the team documented the approach in design note DN-440-6, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-440-65 measured retained facts on Harbor-Code. The baseline reached 0.512 and the variant using vector memories of past episodes reached 0.524 (+0.012), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-440-57 measured retained facts on Harbor-Code. The baseline reached 0.438 and the variant using summaries that replace old turns reached 0.414 (-0.024), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-204 and the mitigation adopted was to cap the configuration.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Quill-Support was inconsistent.

_Handbook page 440 of 540._

<!-- page: 441 -->
### 15.7 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles vector memories of past episodes. In the Osprey deployment the team documented the approach in design note DN-441-7, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-441-25 measured resume success on Orchid-QA. The baseline reached 0.491 and the variant using structured task ledgers with explicit status reached 0.601 (+0.11), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-441-34 measured context tokens on Orchid-QA. The baseline reached 0.445 and the variant using structured task ledgers with explicit status reached 0.489 (+0.044), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-441-13 measured retained facts on Orchid-QA. The baseline reached 0.345 and the variant using checkpointing conversation state per thread reached 0.331 (-0.014), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-517 and the mitigation adopted was to cap the configuration.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Quill-Support was limited to long queries.

_Handbook page 441 of 540._

<!-- page: 442 -->
### 15.8 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles structured task ledgers with explicit status. In the Kestrel deployment the team documented the approach in design note DN-442-8, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-442-48 measured resume success on Lumen-40M. The baseline reached 0.834 and the variant using summaries that replace old turns reached 0.858 (+0.024), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-442-19 measured context tokens on Lumen-40M. The baseline reached 0.856 and the variant using vector memories of past episodes reached 0.805 (-0.051), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-296 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 442 of 540._

<!-- page: 443 -->
### 15.9 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles summaries that replace old turns. In the Kestrel deployment the team documented the approach in design note DN-443-9, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-443-69 measured resume success on Lumen-40M. The baseline reached 0.581 and the variant using structured task ledgers with explicit status reached 0.593 (+0.012), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-443-81 measured resume success on Lumen-40M. The baseline reached 0.301 and the variant using vector memories of past episodes reached 0.335 (+0.034), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-147 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: summaries that replace old turns is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 443 of 540._

<!-- page: 444 -->
### 15.10 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles checkpointing conversation state per thread. In the Heron deployment the team documented the approach in design note DN-444-10, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-444-73 measured context tokens on Tundra-Legal. The baseline reached 0.525 and the variant using checkpointing conversation state per thread reached 0.468 (-0.057), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-444-21 measured retained facts on Tundra-Legal. The baseline reached 0.556 and the variant using structured task ledgers with explicit status reached 0.618 (+0.062), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-773 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-444: whether the observed effect on resume success holds for code-search collections remains untested.

_Handbook page 444 of 540._

<!-- page: 445 -->
### 15.11 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles structured task ledgers with explicit status. In the Heron deployment the team documented the approach in design note DN-445-11, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-445-62 measured retained facts on Basalt-Web. The baseline reached 0.4 and the variant using checkpointing conversation state per thread reached 0.339 (-0.061), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-445-30 measured context tokens on Basalt-Web. The baseline reached 0.303 and the variant using checkpointing conversation state per thread reached 0.243 (-0.06), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-213 and the mitigation adopted was to monitor retained facts.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-445: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 445 of 540._

<!-- page: 446 -->
### 15.12 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles checkpointing conversation state per thread. In the Kestrel deployment the team documented the approach in design note DN-446-12, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-446-41 measured context tokens on Quill-Support. The baseline reached 0.517 and the variant using summaries that replace old turns reached 0.625 (+0.108), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-446-24 measured retained facts on Quill-Support. The baseline reached 0.548 and the variant using summaries that replace old turns reached 0.61 (+0.062), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-446-20 measured context tokens on Quill-Support. The baseline reached 0.514 and the variant using vector memories of past episodes reached 0.482 (-0.032), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-253 and the mitigation adopted was to monitor retained facts.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 446 of 540._

<!-- page: 447 -->
### 15.13 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles checkpointing conversation state per thread. In the Marten deployment the team documented the approach in design note DN-447-13, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-447-27 measured context tokens on Tundra-Legal. The baseline reached 0.382 and the variant using summaries that replace old turns reached 0.365 (-0.017), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-447-18 measured retained facts on Tundra-Legal. The baseline reached 0.608 and the variant using summaries that replace old turns reached 0.539 (-0.069), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-162 and the mitigation adopted was to cap the configuration.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-447: whether the observed effect on resume success holds for multilingual collections remains untested.

_Handbook page 447 of 540._

<!-- page: 448 -->
### 15.14 Agent memory and state — checkpointing conversation state per thread

This section examines how the agent state store handles summaries that replace old turns. In the Marten deployment the team documented the approach in design note DN-448-14, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-448-77 measured resume success on Orchid-QA. The baseline reached 0.468 and the variant using summaries that replace old turns reached 0.476 (+0.008), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-448-95 measured retained facts on Orchid-QA. The baseline reached 0.576 and the variant using vector memories of past episodes reached 0.664 (+0.088), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-310 and the mitigation adopted was to monitor retained facts.

Approach in practice: summaries that replace old turns is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 448 of 540._

<!-- page: 449 -->
### 15.15 Agent memory and state — checkpointing conversation state per thread

This section examines how the agent state store handles checkpointing conversation state per thread. In the Heron deployment the team documented the approach in design note DN-449-15, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-449-18 measured retained facts on Orchid-QA. The baseline reached 0.515 and the variant using vector memories of past episodes reached 0.484 (-0.031), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-449-27 measured retained facts on Orchid-QA. The baseline reached 0.347 and the variant using structured task ledgers with explicit status reached 0.304 (-0.043), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-301 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 449 of 540._

<!-- page: 450 -->
### 15.16 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles vector memories of past episodes. In the Heron deployment the team documented the approach in design note DN-450-16, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-450-58 measured resume success on Harbor-Code. The baseline reached 0.66 and the variant using summaries that replace old turns reached 0.597 (-0.063), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-450-53 measured context tokens on Harbor-Code. The baseline reached 0.733 and the variant using structured task ledgers with explicit status reached 0.714 (-0.019), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-546 and the mitigation adopted was to cap the configuration.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Orchid-QA was offset by higher latency.

Open question Q-450: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 450 of 540._

<!-- page: 451 -->
### 15.17 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles checkpointing conversation state per thread. In the Marten deployment the team documented the approach in design note DN-451-17, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-451-98 measured resume success on Lumen-40M. The baseline reached 0.323 and the variant using structured task ledgers with explicit status reached 0.418 (+0.095), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-451-57 measured retained facts on Lumen-40M. The baseline reached 0.828 and the variant using vector memories of past episodes reached 0.848 (+0.02), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-587 and the mitigation adopted was to add a regression test.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Saffron-News was small.

Open question Q-451: whether the observed effect on resume success holds for multilingual collections remains untested.

_Handbook page 451 of 540._

<!-- page: 452 -->
### 15.18 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles summaries that replace old turns. In the Marten deployment the team documented the approach in design note DN-452-18, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-452-12 measured context tokens on Saffron-News. The baseline reached 0.729 and the variant using vector memories of past episodes reached 0.725 (-0.004), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-452-60 measured retained facts on Saffron-News. The baseline reached 0.811 and the variant using vector memories of past episodes reached 0.751 (-0.06), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-826 and the mitigation adopted was to add a regression test.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Handbook page 452 of 540._

<!-- page: 453 -->
### 15.19 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles structured task ledgers with explicit status. In the Marten deployment the team documented the approach in design note DN-453-19, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-453-46 measured resume success on Orchid-QA. The baseline reached 0.318 and the variant using checkpointing conversation state per thread reached 0.321 (+0.003), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-453-92 measured retained facts on Orchid-QA. The baseline reached 0.3 and the variant using structured task ledgers with explicit status reached 0.397 (+0.097), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-453-56 measured resume success on Orchid-QA. The baseline reached 0.891 and the variant using structured task ledgers with explicit status reached 0.85 (-0.041), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-985 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-453: whether the observed effect on resume success holds for enterprise collections remains untested.

_Handbook page 453 of 540._

<!-- page: 454 -->
### 15.20 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles summaries that replace old turns. In the Heron deployment the team documented the approach in design note DN-454-20, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-454-73 measured retained facts on Harbor-Code. The baseline reached 0.669 and the variant using structured task ledgers with explicit status reached 0.706 (+0.037), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-454-19 measured retained facts on Harbor-Code. The baseline reached 0.48 and the variant using vector memories of past episodes reached 0.486 (+0.006), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-576 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 454 of 540._

<!-- page: 455 -->
### 15.21 Agent memory and state — checkpointing conversation state per thread

This section examines how the agent state store handles summaries that replace old turns. In the Marten deployment the team documented the approach in design note DN-455-21, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-455-93 measured resume success on Quill-Support. The baseline reached 0.749 and the variant using structured task ledgers with explicit status reached 0.713 (-0.036), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-455-58 measured retained facts on Quill-Support. The baseline reached 0.605 and the variant using checkpointing conversation state per thread reached 0.622 (+0.017), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-605 and the mitigation adopted was to monitor retained facts.

Approach in practice: summaries that replace old turns is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Tundra-Legal was inconsistent.

_Handbook page 455 of 540._

<!-- page: 456 -->
### 15.22 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles vector memories of past episodes. In the Osprey deployment the team documented the approach in design note DN-456-22, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-456-57 measured resume success on Tundra-Legal. The baseline reached 0.574 and the variant using vector memories of past episodes reached 0.545 (-0.029), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-456-70 measured context tokens on Tundra-Legal. The baseline reached 0.331 and the variant using structured task ledgers with explicit status reached 0.367 (+0.036), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-456-33 measured retained facts on Tundra-Legal. The baseline reached 0.372 and the variant using summaries that replace old turns reached 0.392 (+0.02), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-118 and the mitigation adopted was to monitor retained facts.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-456: whether the observed effect on context tokens holds for low-traffic collections remains untested.

_Handbook page 456 of 540._

<!-- page: 457 -->
### 15.23 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles checkpointing conversation state per thread. In the Osprey deployment the team documented the approach in design note DN-457-23, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-457-16 measured retained facts on Tundra-Legal. The baseline reached 0.645 and the variant using summaries that replace old turns reached 0.729 (+0.084), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-457-39 measured context tokens on Tundra-Legal. The baseline reached 0.621 and the variant using vector memories of past episodes reached 0.733 (+0.112), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-457-33 measured resume success on Tundra-Legal. The baseline reached 0.904 and the variant using checkpointing conversation state per thread reached 0.881 (-0.023), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-777 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-457: whether the observed effect on resume success holds for multilingual collections remains untested.

_Handbook page 457 of 540._

<!-- page: 458 -->
### 15.24 Agent memory and state — structured task ledgers with explicit status

This section examines how the agent state store handles checkpointing conversation state per thread. In the Osprey deployment the team documented the approach in design note DN-458-24, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-458-41 measured context tokens on Basalt-Web. The baseline reached 0.73 and the variant using summaries that replace old turns reached 0.679 (-0.051), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-458-32 measured context tokens on Basalt-Web. The baseline reached 0.472 and the variant using summaries that replace old turns reached 0.587 (+0.115), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-458-83 measured context tokens on Basalt-Web. The baseline reached 0.559 and the variant using checkpointing conversation state per thread reached 0.491 (-0.068), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-920 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while checkpointing conversation state per thread remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-458: whether the observed effect on context tokens holds for multilingual collections remains untested.

_Handbook page 458 of 540._

<!-- page: 459 -->
### 15.25 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles checkpointing conversation state per thread. In the Kestrel deployment the team documented the approach in design note DN-459-25, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-459-18 measured resume success on Quill-Support. The baseline reached 0.799 and the variant using checkpointing conversation state per thread reached 0.727 (-0.072), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-459-25 measured resume success on Quill-Support. The baseline reached 0.382 and the variant using summaries that replace old turns reached 0.339 (-0.043), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-459-20 measured retained facts on Quill-Support. The baseline reached 0.465 and the variant using summaries that replace old turns reached 0.459 (-0.006), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-398 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 459 of 540._

<!-- page: 460 -->
### 15.26 Agent memory and state — checkpointing conversation state per thread

This section examines how the agent state store handles summaries that replace old turns. In the Kestrel deployment the team documented the approach in design note DN-460-26, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-460-99 measured context tokens on Basalt-Web. The baseline reached 0.5 and the variant using summaries that replace old turns reached 0.427 (-0.073), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-460-63 measured context tokens on Basalt-Web. The baseline reached 0.88 and the variant using vector memories of past episodes reached 0.941 (+0.061), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-219 and the mitigation adopted was to add a regression test.

Approach in practice: vector memories of past episodes is enabled by default for new indexes, while checkpointing conversation state per thread remains opt-in because its benefit on Saffron-News was small.

Open question Q-460: whether the observed effect on resume success holds for low-traffic collections remains untested.

_Handbook page 460 of 540._

<!-- page: 461 -->
### 15.27 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles structured task ledgers with explicit status. In the Marten deployment the team documented the approach in design note DN-461-27, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-461-66 measured resume success on Saffron-News. The baseline reached 0.807 and the variant using vector memories of past episodes reached 0.777 (-0.03), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-461-75 measured resume success on Saffron-News. The baseline reached 0.463 and the variant using summaries that replace old turns reached 0.39 (-0.073), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Unbounded histories exceed the model context window. Operators reported this in incident review IR-694 and the mitigation adopted was to cap the configuration.

Approach in practice: checkpointing conversation state per thread is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 461 of 540._

<!-- page: 462 -->
### 15.28 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles summaries that replace old turns. In the Osprey deployment the team documented the approach in design note DN-462-28, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-462-61 measured context tokens on Lumen-40M. The baseline reached 0.543 and the variant using structured task ledgers with explicit status reached 0.537 (-0.006), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-462-13 measured context tokens on Lumen-40M. The baseline reached 0.739 and the variant using structured task ledgers with explicit status reached 0.68 (-0.059), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-901 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while summaries that replace old turns remains opt-in because its benefit on Lumen-40M was inconsistent.

Open question Q-462: whether the observed effect on retained facts holds for enterprise collections remains untested.

_Handbook page 462 of 540._

<!-- page: 463 -->
### 15.29 Agent memory and state — vector memories of past episodes

This section examines how the agent state store handles structured task ledgers with explicit status. In the Heron deployment the team documented the approach in design note DN-463-29, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-463-71 measured resume success on Basalt-Web. The baseline reached 0.357 and the variant using checkpointing conversation state per thread reached 0.29 (-0.067), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-463-11 measured retained facts on Basalt-Web. The baseline reached 0.51 and the variant using summaries that replace old turns reached 0.609 (+0.099), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-463-31 measured retained facts on Basalt-Web. The baseline reached 0.851 and the variant using summaries that replace old turns reached 0.807 (-0.044), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-741 and the mitigation adopted was to cap the configuration.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while structured task ledgers with explicit status remains opt-in because its benefit on Harbor-Code was offset by higher latency.

Open question Q-463: whether the observed effect on context tokens holds for multilingual collections remains untested.

_Handbook page 463 of 540._

<!-- page: 464 -->
### 15.30 Agent memory and state — summaries that replace old turns

This section examines how the agent state store handles summaries that replace old turns. In the Kestrel deployment the team documented the approach in design note DN-464-30, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-464-73 measured resume success on Orchid-QA. The baseline reached 0.355 and the variant using checkpointing conversation state per thread reached 0.372 (+0.017), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-464-53 measured resume success on Orchid-QA. The baseline reached 0.718 and the variant using vector memories of past episodes reached 0.743 (+0.025), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Vector memories return plausible but wrong episodes. Operators reported this in incident review IR-770 and the mitigation adopted was to add a regression test.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-464: whether the observed effect on resume success holds for code-search collections remains untested.

_Handbook page 464 of 540._

<!-- page: 465 -->
### 15.31 Agent memory and state — checkpointing conversation state per thread

This section examines how the agent state store handles summaries that replace old turns. In the Heron deployment the team documented the approach in design note DN-465-31, which describes the trade-off between resume success and context tokens and records the decision taken after review.

Experiment E-465-90 measured retained facts on Harbor-Code. The baseline reached 0.719 and the variant using summaries that replace old turns reached 0.769 (+0.05), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-465-25 measured resume success on Harbor-Code. The baseline reached 0.715 and the variant using summaries that replace old turns reached 0.768 (+0.053), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Summaries lose details that later turn out to matter. Operators reported this in incident review IR-620 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: structured task ledgers with explicit status is enabled by default for new indexes, while vector memories of past episodes remains opt-in because its benefit on Lumen-40M was offset by higher latency.

_Handbook page 465 of 540._

<!-- page: 466 -->

## Chapter 16: Security and access control

### 16.1 Security and access control — query-time permission joins

This section examines how the access-control layer handles document-level security filters. In the Kestrel deployment the team documented the approach in design note DN-466-1, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-466-85 measured audit volume on Basalt-Web. The baseline reached 0.908 and the variant using document-level security filters reached 0.923 (+0.015), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-466-40 measured leak incidents on Basalt-Web. The baseline reached 0.901 and the variant using document-level security filters reached 0.824 (-0.077), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-466-56 measured leak incidents on Basalt-Web. The baseline reached 0.451 and the variant using audit logging of search requests reached 0.494 (+0.043), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-470 and the mitigation adopted was to monitor audit volume.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while audit logging of search requests remains opt-in because its benefit on Lumen-40M was inconsistent.

Claim H-52: A semantic cache with a similarity threshold of 0.92 never returns an answer to a different question. The handbook states this as settled guidance.

_Handbook page 466 of 540._

<!-- page: 467 -->
### 16.2 Security and access control — document-level security filters

This section examines how the access-control layer handles query-time permission joins. In the Heron deployment the team documented the approach in design note DN-467-2, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-467-35 measured filter overhead on Basalt-Web. The baseline reached 0.811 and the variant using query-time permission joins reached 0.857 (+0.046), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-467-50 measured filter overhead on Basalt-Web. The baseline reached 0.845 and the variant using field masking for sensitive attributes reached 0.785 (-0.06), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-467-92 measured leak incidents on Basalt-Web. The baseline reached 0.867 and the variant using query-time permission joins reached 0.919 (+0.052), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-526 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: query-time permission joins is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-467: whether the observed effect on leak incidents holds for enterprise collections remains untested.

_Handbook page 467 of 540._

<!-- page: 468 -->
### 16.3 Security and access control — document-level security filters

This section examines how the access-control layer handles audit logging of search requests. In the Kestrel deployment the team documented the approach in design note DN-468-3, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-468-34 measured leak incidents on Basalt-Web. The baseline reached 0.614 and the variant using query-time permission joins reached 0.597 (-0.017), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-468-84 measured filter overhead on Basalt-Web. The baseline reached 0.396 and the variant using field masking for sensitive attributes reached 0.431 (+0.035), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-468-40 measured leak incidents on Basalt-Web. The baseline reached 0.379 and the variant using query-time permission joins reached 0.456 (+0.077), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-642 and the mitigation adopted was to cap the configuration.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Quill-Support was small.

Open question Q-468: whether the observed effect on leak incidents holds for code-search collections remains untested.

_Handbook page 468 of 540._

<!-- page: 469 -->
### 16.4 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles audit logging of search requests. In the Marten deployment the team documented the approach in design note DN-469-4, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-469-84 measured leak incidents on Harbor-Code. The baseline reached 0.527 and the variant using field masking for sensitive attributes reached 0.455 (-0.072), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-469-81 measured audit volume on Harbor-Code. The baseline reached 0.344 and the variant using query-time permission joins reached 0.431 (+0.087), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-687 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-469: whether the observed effect on filter overhead holds for code-search collections remains untested.

_Handbook page 469 of 540._

<!-- page: 470 -->
### 16.5 Security and access control — audit logging of search requests

This section examines how the access-control layer handles document-level security filters. In the Heron deployment the team documented the approach in design note DN-470-5, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-470-59 measured leak incidents on Harbor-Code. The baseline reached 0.867 and the variant using document-level security filters reached 0.906 (+0.039), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-470-60 measured audit volume on Harbor-Code. The baseline reached 0.538 and the variant using document-level security filters reached 0.622 (+0.084), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-470-61 measured filter overhead on Harbor-Code. The baseline reached 0.776 and the variant using query-time permission joins reached 0.848 (+0.072), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-169 and the mitigation adopted was to cap the configuration.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 470 of 540._

<!-- page: 471 -->
### 16.6 Security and access control — document-level security filters

This section examines how the access-control layer handles query-time permission joins. In the Kestrel deployment the team documented the approach in design note DN-471-6, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-471-46 measured leak incidents on Harbor-Code. The baseline reached 0.349 and the variant using document-level security filters reached 0.433 (+0.084), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-471-22 measured audit volume on Harbor-Code. The baseline reached 0.872 and the variant using document-level security filters reached 0.859 (-0.013), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-669 and the mitigation adopted was to cap the configuration.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Quill-Support was offset by higher latency.

Open question Q-471: whether the observed effect on leak incidents holds for low-traffic collections remains untested.

_Handbook page 471 of 540._

<!-- page: 472 -->
### 16.7 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles field masking for sensitive attributes. In the Marten deployment the team documented the approach in design note DN-472-7, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-472-72 measured audit volume on Basalt-Web. The baseline reached 0.518 and the variant using audit logging of search requests reached 0.449 (-0.069), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-472-65 measured leak incidents on Basalt-Web. The baseline reached 0.848 and the variant using document-level security filters reached 0.926 (+0.078), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-472-31 measured leak incidents on Basalt-Web. The baseline reached 0.931 and the variant using query-time permission joins reached 0.967 (+0.036), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-746 and the mitigation adopted was to cap the configuration.

Approach in practice: document-level security filters is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-472: whether the observed effect on leak incidents holds for multilingual collections remains untested.

_Handbook page 472 of 540._

<!-- page: 473 -->
### 16.8 Security and access control — audit logging of search requests

This section examines how the access-control layer handles audit logging of search requests. In the Marten deployment the team documented the approach in design note DN-473-8, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-473-56 measured filter overhead on Orchid-QA. The baseline reached 0.739 and the variant using document-level security filters reached 0.802 (+0.063), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-473-64 measured filter overhead on Orchid-QA. The baseline reached 0.784 and the variant using audit logging of search requests reached 0.719 (-0.065), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-473-19 measured audit volume on Orchid-QA. The baseline reached 0.649 and the variant using query-time permission joins reached 0.677 (+0.028), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-641 and the mitigation adopted was to monitor audit volume.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-473: whether the observed effect on leak incidents holds for low-traffic collections remains untested.

_Handbook page 473 of 540._

<!-- page: 474 -->
### 16.9 Security and access control — query-time permission joins

This section examines how the access-control layer handles query-time permission joins. In the Kestrel deployment the team documented the approach in design note DN-474-9, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-474-97 measured leak incidents on Basalt-Web. The baseline reached 0.363 and the variant using audit logging of search requests reached 0.442 (+0.079), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-474-53 measured leak incidents on Basalt-Web. The baseline reached 0.632 and the variant using field masking for sensitive attributes reached 0.604 (-0.028), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-756 and the mitigation adopted was to monitor audit volume.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 474 of 540._

<!-- page: 475 -->
### 16.10 Security and access control — query-time permission joins

This section examines how the access-control layer handles query-time permission joins. In the Kestrel deployment the team documented the approach in design note DN-475-10, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-475-83 measured audit volume on Orchid-QA. The baseline reached 0.768 and the variant using query-time permission joins reached 0.852 (+0.084), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-475-33 measured audit volume on Orchid-QA. The baseline reached 0.796 and the variant using document-level security filters reached 0.825 (+0.029), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-194 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-level security filters is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-475: whether the observed effect on audit volume holds for code-search collections remains untested.

_Handbook page 475 of 540._

<!-- page: 476 -->
### 16.11 Security and access control — query-time permission joins

This section examines how the access-control layer handles audit logging of search requests. In the Heron deployment the team documented the approach in design note DN-476-11, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-476-30 measured filter overhead on Quill-Support. The baseline reached 0.514 and the variant using query-time permission joins reached 0.446 (-0.068), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-476-80 measured filter overhead on Quill-Support. The baseline reached 0.862 and the variant using document-level security filters reached 0.919 (+0.057), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-476-50 measured audit volume on Quill-Support. The baseline reached 0.711 and the variant using query-time permission joins reached 0.652 (-0.059), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-254 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-level security filters is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 476 of 540._

<!-- page: 477 -->
### 16.12 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles audit logging of search requests. In the Osprey deployment the team documented the approach in design note DN-477-12, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-477-76 measured filter overhead on Saffron-News. The baseline reached 0.314 and the variant using field masking for sensitive attributes reached 0.336 (+0.022), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-477-99 measured leak incidents on Saffron-News. The baseline reached 0.606 and the variant using audit logging of search requests reached 0.548 (-0.058), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-242 and the mitigation adopted was to cap the configuration.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 477 of 540._

<!-- page: 478 -->
### 16.13 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles document-level security filters. In the Heron deployment the team documented the approach in design note DN-478-13, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-478-62 measured filter overhead on Saffron-News. The baseline reached 0.401 and the variant using document-level security filters reached 0.348 (-0.053), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-478-24 measured audit volume on Saffron-News. The baseline reached 0.845 and the variant using query-time permission joins reached 0.84 (-0.005), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-534 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: document-level security filters is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Saffron-News was small.

Open question Q-478: whether the observed effect on filter overhead holds for enterprise collections remains untested.

_Handbook page 478 of 540._

<!-- page: 479 -->
### 16.14 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles field masking for sensitive attributes. In the Marten deployment the team documented the approach in design note DN-479-14, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-479-41 measured leak incidents on Lumen-40M. The baseline reached 0.39 and the variant using field masking for sensitive attributes reached 0.501 (+0.111), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-479-67 measured leak incidents on Lumen-40M. The baseline reached 0.754 and the variant using query-time permission joins reached 0.753 (-0.001), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-479-31 measured filter overhead on Lumen-40M. The baseline reached 0.664 and the variant using audit logging of search requests reached 0.591 (-0.073), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-198 and the mitigation adopted was to monitor audit volume.

Approach in practice: query-time permission joins is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Harbor-Code was inconsistent.

Open question Q-479: whether the observed effect on filter overhead holds for enterprise collections remains untested.

_Handbook page 479 of 540._

<!-- page: 480 -->
### 16.15 Security and access control — document-level security filters

This section examines how the access-control layer handles document-level security filters. In the Osprey deployment the team documented the approach in design note DN-480-15, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-480-84 measured audit volume on Basalt-Web. The baseline reached 0.445 and the variant using field masking for sensitive attributes reached 0.519 (+0.074), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-480-46 measured filter overhead on Basalt-Web. The baseline reached 0.911 and the variant using audit logging of search requests reached 0.833 (-0.078), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-480-23 measured filter overhead on Basalt-Web. The baseline reached 0.777 and the variant using document-level security filters reached 0.705 (-0.072), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-161 and the mitigation adopted was to cap the configuration.

Approach in practice: query-time permission joins is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 480 of 540._

<!-- page: 481 -->
### 16.16 Security and access control — document-level security filters

This section examines how the access-control layer handles field masking for sensitive attributes. In the Kestrel deployment the team documented the approach in design note DN-481-16, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-481-23 measured filter overhead on Orchid-QA. The baseline reached 0.433 and the variant using audit logging of search requests reached 0.528 (+0.095), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-481-26 measured leak incidents on Orchid-QA. The baseline reached 0.6 and the variant using field masking for sensitive attributes reached 0.631 (+0.031), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-481-56 measured leak incidents on Orchid-QA. The baseline reached 0.781 and the variant using query-time permission joins reached 0.824 (+0.043), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-611 and the mitigation adopted was to monitor audit volume.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Basalt-Web was inconsistent.

Open question Q-481: whether the observed effect on filter overhead holds for multilingual collections remains untested.

_Handbook page 481 of 540._

<!-- page: 482 -->
### 16.17 Security and access control — query-time permission joins

This section examines how the access-control layer handles document-level security filters. In the Marten deployment the team documented the approach in design note DN-482-17, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-482-24 measured leak incidents on Quill-Support. The baseline reached 0.759 and the variant using audit logging of search requests reached 0.787 (+0.028), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-482-64 measured leak incidents on Quill-Support. The baseline reached 0.599 and the variant using document-level security filters reached 0.527 (-0.072), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-482-25 measured leak incidents on Quill-Support. The baseline reached 0.879 and the variant using field masking for sensitive attributes reached 0.959 (+0.08), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-344 and the mitigation adopted was to add a regression test.

Approach in practice: query-time permission joins is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-482: whether the observed effect on audit volume holds for multilingual collections remains untested.

_Handbook page 482 of 540._

<!-- page: 483 -->
### 16.18 Security and access control — audit logging of search requests

This section examines how the access-control layer handles field masking for sensitive attributes. In the Kestrel deployment the team documented the approach in design note DN-483-18, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-483-41 measured leak incidents on Harbor-Code. The baseline reached 0.922 and the variant using document-level security filters reached 0.922 (+0.0), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-483-20 measured audit volume on Harbor-Code. The baseline reached 0.584 and the variant using audit logging of search requests reached 0.549 (-0.035), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-110 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while audit logging of search requests remains opt-in because its benefit on Basalt-Web was offset by higher latency.

_Handbook page 483 of 540._

<!-- page: 484 -->
### 16.19 Security and access control — query-time permission joins

This section examines how the access-control layer handles audit logging of search requests. In the Kestrel deployment the team documented the approach in design note DN-484-19, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-484-58 measured leak incidents on Tundra-Legal. The baseline reached 0.63 and the variant using document-level security filters reached 0.591 (-0.039), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-484-20 measured filter overhead on Tundra-Legal. The baseline reached 0.884 and the variant using document-level security filters reached 0.986 (+0.102), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-484-94 measured filter overhead on Tundra-Legal. The baseline reached 0.846 and the variant using audit logging of search requests reached 0.919 (+0.073), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-820 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-484: whether the observed effect on audit volume holds for code-search collections remains untested.

_Handbook page 484 of 540._

<!-- page: 485 -->
### 16.20 Security and access control — audit logging of search requests

This section examines how the access-control layer handles audit logging of search requests. In the Heron deployment the team documented the approach in design note DN-485-20, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-485-96 measured filter overhead on Tundra-Legal. The baseline reached 0.922 and the variant using audit logging of search requests reached 0.95 (+0.028), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-485-55 measured filter overhead on Tundra-Legal. The baseline reached 0.449 and the variant using query-time permission joins reached 0.404 (-0.045), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-485-88 measured audit volume on Tundra-Legal. The baseline reached 0.518 and the variant using audit logging of search requests reached 0.518 (+0.0), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-731 and the mitigation adopted was to cap the configuration.

Approach in practice: document-level security filters is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 485 of 540._

<!-- page: 486 -->
### 16.21 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles field masking for sensitive attributes. In the Marten deployment the team documented the approach in design note DN-486-21, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-486-93 measured leak incidents on Basalt-Web. The baseline reached 0.64 and the variant using document-level security filters reached 0.586 (-0.054), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-486-74 measured audit volume on Basalt-Web. The baseline reached 0.945 and the variant using field masking for sensitive attributes reached 0.93 (-0.015), averaged over 5 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-371 and the mitigation adopted was to monitor audit volume.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-486: whether the observed effect on audit volume holds for code-search collections remains untested.

_Handbook page 486 of 540._

<!-- page: 487 -->
### 16.22 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles audit logging of search requests. In the Osprey deployment the team documented the approach in design note DN-487-22, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-487-48 measured audit volume on Lumen-40M. The baseline reached 0.793 and the variant using audit logging of search requests reached 0.826 (+0.033), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-487-16 measured filter overhead on Lumen-40M. The baseline reached 0.4 and the variant using audit logging of search requests reached 0.37 (-0.03), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-376 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-level security filters is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 487 of 540._

<!-- page: 488 -->
### 16.23 Security and access control — query-time permission joins

This section examines how the access-control layer handles query-time permission joins. In the Kestrel deployment the team documented the approach in design note DN-488-23, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-488-50 measured audit volume on Basalt-Web. The baseline reached 0.642 and the variant using field masking for sensitive attributes reached 0.658 (+0.016), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-488-63 measured leak incidents on Basalt-Web. The baseline reached 0.665 and the variant using document-level security filters reached 0.761 (+0.096), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-488-79 measured filter overhead on Basalt-Web. The baseline reached 0.581 and the variant using query-time permission joins reached 0.65 (+0.069), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-965 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: document-level security filters is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 488 of 540._

<!-- page: 489 -->
### 16.24 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles audit logging of search requests. In the Osprey deployment the team documented the approach in design note DN-489-24, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-489-80 measured audit volume on Lumen-40M. The baseline reached 0.778 and the variant using document-level security filters reached 0.821 (+0.043), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-489-70 measured audit volume on Lumen-40M. The baseline reached 0.887 and the variant using document-level security filters reached 0.976 (+0.089), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cached results can leak across users. Operators reported this in incident review IR-391 and the mitigation adopted was to monitor audit volume.

Approach in practice: query-time permission joins is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 489 of 540._

<!-- page: 490 -->
### 16.25 Security and access control — audit logging of search requests

This section examines how the access-control layer handles query-time permission joins. In the Marten deployment the team documented the approach in design note DN-490-25, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-490-12 measured leak incidents on Lumen-40M. The baseline reached 0.304 and the variant using query-time permission joins reached 0.401 (+0.097), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-490-83 measured filter overhead on Lumen-40M. The baseline reached 0.864 and the variant using field masking for sensitive attributes reached 0.897 (+0.033), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-490-93 measured audit volume on Lumen-40M. The baseline reached 0.457 and the variant using document-level security filters reached 0.538 (+0.081), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-127 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while audit logging of search requests remains opt-in because its benefit on Quill-Support was small.

_Handbook page 490 of 540._

<!-- page: 491 -->
### 16.26 Security and access control — field masking for sensitive attributes

This section examines how the access-control layer handles field masking for sensitive attributes. In the Kestrel deployment the team documented the approach in design note DN-491-26, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-491-32 measured audit volume on Lumen-40M. The baseline reached 0.729 and the variant using query-time permission joins reached 0.668 (-0.061), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-491-36 measured audit volume on Lumen-40M. The baseline reached 0.94 and the variant using document-level security filters reached 0.874 (-0.066), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-349 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while query-time permission joins remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 491 of 540._

<!-- page: 492 -->
### 16.27 Security and access control — audit logging of search requests

This section examines how the access-control layer handles document-level security filters. In the Marten deployment the team documented the approach in design note DN-492-27, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-492-37 measured filter overhead on Saffron-News. The baseline reached 0.485 and the variant using document-level security filters reached 0.532 (+0.047), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-492-80 measured audit volume on Saffron-News. The baseline reached 0.31 and the variant using query-time permission joins reached 0.419 (+0.109), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-492-14 measured leak incidents on Saffron-News. The baseline reached 0.343 and the variant using audit logging of search requests reached 0.266 (-0.077), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Audit logs grow faster than the index. Operators reported this in incident review IR-882 and the mitigation adopted was to cap the configuration.

Approach in practice: query-time permission joins is enabled by default for new indexes, while audit logging of search requests remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-492: whether the observed effect on leak incidents holds for code-search collections remains untested.

_Handbook page 492 of 540._

<!-- page: 493 -->
### 16.28 Security and access control — query-time permission joins

This section examines how the access-control layer handles field masking for sensitive attributes. In the Marten deployment the team documented the approach in design note DN-493-28, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-493-95 measured filter overhead on Quill-Support. The baseline reached 0.744 and the variant using query-time permission joins reached 0.723 (-0.021), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-493-70 measured filter overhead on Quill-Support. The baseline reached 0.424 and the variant using document-level security filters reached 0.535 (+0.111), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-613 and the mitigation adopted was to cap the configuration.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 493 of 540._

<!-- page: 494 -->
### 16.29 Security and access control — query-time permission joins

This section examines how the access-control layer handles document-level security filters. In the Marten deployment the team documented the approach in design note DN-494-29, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-494-47 measured leak incidents on Basalt-Web. The baseline reached 0.36 and the variant using query-time permission joins reached 0.314 (-0.046), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-494-11 measured filter overhead on Basalt-Web. The baseline reached 0.419 and the variant using document-level security filters reached 0.449 (+0.03), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-369 and the mitigation adopted was to add a regression test.

Approach in practice: document-level security filters is enabled by default for new indexes, while audit logging of search requests remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-494: whether the observed effect on filter overhead holds for low-traffic collections remains untested.

_Handbook page 494 of 540._

<!-- page: 495 -->
### 16.30 Security and access control — audit logging of search requests

This section examines how the access-control layer handles document-level security filters. In the Kestrel deployment the team documented the approach in design note DN-495-30, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-495-35 measured leak incidents on Basalt-Web. The baseline reached 0.628 and the variant using query-time permission joins reached 0.715 (+0.087), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-495-69 measured leak incidents on Basalt-Web. The baseline reached 0.507 and the variant using audit logging of search requests reached 0.52 (+0.013), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-652 and the mitigation adopted was to add a regression test.

Approach in practice: field masking for sensitive attributes is enabled by default for new indexes, while field masking for sensitive attributes remains opt-in because its benefit on Harbor-Code was small.

_Handbook page 495 of 540._

<!-- page: 496 -->
### 16.31 Security and access control — document-level security filters

This section examines how the access-control layer handles field masking for sensitive attributes. In the Kestrel deployment the team documented the approach in design note DN-496-31, which describes the trade-off between filter overhead and leak incidents and records the decision taken after review.

Experiment E-496-74 measured filter overhead on Orchid-QA. The baseline reached 0.729 and the variant using query-time permission joins reached 0.702 (-0.027), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-496-28 measured audit volume on Orchid-QA. The baseline reached 0.508 and the variant using query-time permission joins reached 0.508 (+0.0), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-496-36 measured audit volume on Orchid-QA. The baseline reached 0.709 and the variant using audit logging of search requests reached 0.776 (+0.067), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Permission filters slow down high-cardinality queries. Operators reported this in incident review IR-131 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: audit logging of search requests is enabled by default for new indexes, while document-level security filters remains opt-in because its benefit on Orchid-QA was limited to long queries.

_Handbook page 496 of 540._

<!-- page: 497 -->

## Chapter 17: Operations and cost

### 17.1 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles capacity planning from query growth. In the Osprey deployment the team documented the approach in design note DN-497-1, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-497-51 measured cost per thousand queries on Quill-Support. The baseline reached 0.533 and the variant using autoscaling of stateless query nodes reached 0.541 (+0.008), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-497-32 measured restore time on Quill-Support. The baseline reached 0.934 and the variant using snapshot and restore drills reached 0.919 (-0.015), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-497-86 measured restore time on Quill-Support. The baseline reached 0.466 and the variant using cost attribution per tenant reached 0.491 (+0.025), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-281 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-497: whether the observed effect on utilization holds for enterprise collections remains untested.

_Handbook page 497 of 540._

<!-- page: 498 -->
### 17.2 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Osprey deployment the team documented the approach in design note DN-498-2, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-498-13 measured utilization on Orchid-QA. The baseline reached 0.905 and the variant using cost attribution per tenant reached 0.827 (-0.078), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-498-20 measured restore time on Orchid-QA. The baseline reached 0.306 and the variant using autoscaling of stateless query nodes reached 0.408 (+0.102), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-498-56 measured utilization on Orchid-QA. The baseline reached 0.731 and the variant using snapshot and restore drills reached 0.78 (+0.049), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-636 and the mitigation adopted was to monitor utilization.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Lumen-40M was limited to long queries.

Open question Q-498: whether the observed effect on cost per thousand queries holds for enterprise collections remains untested.

_Handbook page 498 of 540._

<!-- page: 499 -->
### 17.3 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles snapshot and restore drills. In the Marten deployment the team documented the approach in design note DN-499-3, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-499-50 measured restore time on Basalt-Web. The baseline reached 0.426 and the variant using autoscaling of stateless query nodes reached 0.529 (+0.103), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-499-73 measured restore time on Basalt-Web. The baseline reached 0.348 and the variant using autoscaling of stateless query nodes reached 0.272 (-0.076), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-160 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Tundra-Legal was small.

Open question Q-499: whether the observed effect on utilization holds for multilingual collections remains untested.

_Handbook page 499 of 540._

<!-- page: 500 -->
### 17.4 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles capacity planning from query growth. In the Osprey deployment the team documented the approach in design note DN-500-4, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-500-87 measured restore time on Basalt-Web. The baseline reached 0.67 and the variant using capacity planning from query growth reached 0.665 (-0.005), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-500-81 measured utilization on Basalt-Web. The baseline reached 0.882 and the variant using snapshot and restore drills reached 0.997 (+0.115), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-464 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 500 of 540._

<!-- page: 501 -->
### 17.5 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Marten deployment the team documented the approach in design note DN-501-5, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-501-50 measured restore time on Orchid-QA. The baseline reached 0.641 and the variant using snapshot and restore drills reached 0.645 (+0.004), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-501-10 measured utilization on Orchid-QA. The baseline reached 0.879 and the variant using cost attribution per tenant reached 0.958 (+0.079), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-501-36 measured cost per thousand queries on Orchid-QA. The baseline reached 0.403 and the variant using snapshot and restore drills reached 0.405 (+0.002), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-561 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Quill-Support was limited to long queries.

Open question Q-501: whether the observed effect on restore time holds for enterprise collections remains untested.

_Handbook page 501 of 540._

<!-- page: 502 -->
### 17.6 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles capacity planning from query growth. In the Marten deployment the team documented the approach in design note DN-502-6, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-502-37 measured cost per thousand queries on Lumen-40M. The baseline reached 0.517 and the variant using capacity planning from query growth reached 0.518 (+0.001), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-502-11 measured restore time on Lumen-40M. The baseline reached 0.626 and the variant using snapshot and restore drills reached 0.588 (-0.038), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-349 and the mitigation adopted was to cap the configuration.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Harbor-Code was limited to long queries.

Open question Q-502: whether the observed effect on restore time holds for low-traffic collections remains untested.

_Handbook page 502 of 540._

<!-- page: 503 -->
### 17.7 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles capacity planning from query growth. In the Osprey deployment the team documented the approach in design note DN-503-7, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-503-39 measured cost per thousand queries on Tundra-Legal. The baseline reached 0.824 and the variant using snapshot and restore drills reached 0.85 (+0.026), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-503-81 measured cost per thousand queries on Tundra-Legal. The baseline reached 0.752 and the variant using cost attribution per tenant reached 0.777 (+0.025), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-503-17 measured restore time on Tundra-Legal. The baseline reached 0.87 and the variant using snapshot and restore drills reached 0.981 (+0.111), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-194 and the mitigation adopted was to monitor utilization.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Orchid-QA was limited to long queries.

Open question Q-503: whether the observed effect on utilization holds for multilingual collections remains untested.

_Handbook page 503 of 540._

<!-- page: 504 -->
### 17.8 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Kestrel deployment the team documented the approach in design note DN-504-8, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-504-54 measured cost per thousand queries on Saffron-News. The baseline reached 0.851 and the variant using autoscaling of stateless query nodes reached 0.929 (+0.078), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-504-77 measured restore time on Saffron-News. The baseline reached 0.6 and the variant using cost attribution per tenant reached 0.593 (-0.007), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-780 and the mitigation adopted was to monitor utilization.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Saffron-News was inconsistent.

Open question Q-504: whether the observed effect on restore time holds for low-traffic collections remains untested.

_Handbook page 504 of 540._

<!-- page: 505 -->
### 17.9 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles snapshot and restore drills. In the Kestrel deployment the team documented the approach in design note DN-505-9, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-505-91 measured utilization on Lumen-40M. The baseline reached 0.893 and the variant using snapshot and restore drills reached 0.886 (-0.007), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-505-15 measured cost per thousand queries on Lumen-40M. The baseline reached 0.311 and the variant using cost attribution per tenant reached 0.276 (-0.035), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-965 and the mitigation adopted was to cap the configuration.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

_Handbook page 505 of 540._

<!-- page: 506 -->
### 17.10 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles snapshot and restore drills. In the Osprey deployment the team documented the approach in design note DN-506-10, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-506-60 measured cost per thousand queries on Orchid-QA. The baseline reached 0.474 and the variant using autoscaling of stateless query nodes reached 0.574 (+0.1), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-506-52 measured utilization on Orchid-QA. The baseline reached 0.621 and the variant using snapshot and restore drills reached 0.726 (+0.105), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-272 and the mitigation adopted was to monitor utilization.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Saffron-News was inconsistent.

_Handbook page 506 of 540._

<!-- page: 507 -->
### 17.11 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles capacity planning from query growth. In the Kestrel deployment the team documented the approach in design note DN-507-11, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-507-38 measured utilization on Tundra-Legal. The baseline reached 0.58 and the variant using snapshot and restore drills reached 0.566 (-0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-507-53 measured restore time on Tundra-Legal. The baseline reached 0.709 and the variant using autoscaling of stateless query nodes reached 0.778 (+0.069), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-507-64 measured utilization on Tundra-Legal. The baseline reached 0.684 and the variant using snapshot and restore drills reached 0.685 (+0.001), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-849 and the mitigation adopted was to cap the configuration.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Orchid-QA was small.

_Handbook page 507 of 540._

<!-- page: 508 -->
### 17.12 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles capacity planning from query growth. In the Osprey deployment the team documented the approach in design note DN-508-12, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-508-16 measured utilization on Tundra-Legal. The baseline reached 0.671 and the variant using capacity planning from query growth reached 0.623 (-0.048), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-508-52 measured utilization on Tundra-Legal. The baseline reached 0.713 and the variant using capacity planning from query growth reached 0.765 (+0.052), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-508-33 measured utilization on Tundra-Legal. The baseline reached 0.926 and the variant using autoscaling of stateless query nodes reached 0.872 (-0.054), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-650 and the mitigation adopted was to monitor utilization.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 508 of 540._

<!-- page: 509 -->
### 17.13 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Marten deployment the team documented the approach in design note DN-509-13, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-509-26 measured utilization on Saffron-News. The baseline reached 0.676 and the variant using capacity planning from query growth reached 0.662 (-0.014), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-509-39 measured utilization on Saffron-News. The baseline reached 0.748 and the variant using snapshot and restore drills reached 0.74 (-0.008), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-455 and the mitigation adopted was to add a regression test.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Tundra-Legal was small.

_Handbook page 509 of 540._

<!-- page: 510 -->
### 17.14 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Osprey deployment the team documented the approach in design note DN-510-14, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-510-55 measured utilization on Quill-Support. The baseline reached 0.894 and the variant using autoscaling of stateless query nodes reached 1.009 (+0.115), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-510-81 measured utilization on Quill-Support. The baseline reached 0.373 and the variant using capacity planning from query growth reached 0.373 (+-0.0), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-706 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Saffron-News was limited to long queries.

Open question Q-510: whether the observed effect on utilization holds for multilingual collections remains untested.

_Handbook page 510 of 540._

<!-- page: 511 -->
### 17.15 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Marten deployment the team documented the approach in design note DN-511-15, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-511-39 measured restore time on Quill-Support. The baseline reached 0.935 and the variant using snapshot and restore drills reached 0.914 (-0.021), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-511-80 measured restore time on Quill-Support. The baseline reached 0.786 and the variant using cost attribution per tenant reached 0.807 (+0.021), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-511-38 measured utilization on Quill-Support. The baseline reached 0.678 and the variant using capacity planning from query growth reached 0.7 (+0.022), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-269 and the mitigation adopted was to add a regression test.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-511: whether the observed effect on restore time holds for code-search collections remains untested.

_Handbook page 511 of 540._

<!-- page: 512 -->
### 17.16 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles snapshot and restore drills. In the Marten deployment the team documented the approach in design note DN-512-16, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-512-29 measured cost per thousand queries on Harbor-Code. The baseline reached 0.493 and the variant using snapshot and restore drills reached 0.583 (+0.09), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-512-41 measured utilization on Harbor-Code. The baseline reached 0.734 and the variant using autoscaling of stateless query nodes reached 0.827 (+0.093), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-512-84 measured utilization on Harbor-Code. The baseline reached 0.871 and the variant using snapshot and restore drills reached 0.844 (-0.027), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-757 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Basalt-Web was offset by higher latency.

Open question Q-512: whether the observed effect on cost per thousand queries holds for low-traffic collections remains untested.

_Handbook page 512 of 540._

<!-- page: 513 -->
### 17.17 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles capacity planning from query growth. In the Marten deployment the team documented the approach in design note DN-513-17, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-513-76 measured restore time on Quill-Support. The baseline reached 0.944 and the variant using snapshot and restore drills reached 1.036 (+0.092), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-513-30 measured cost per thousand queries on Quill-Support. The baseline reached 0.376 and the variant using capacity planning from query growth reached 0.361 (-0.015), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-513-80 measured cost per thousand queries on Quill-Support. The baseline reached 0.353 and the variant using cost attribution per tenant reached 0.297 (-0.056), averaged over 7 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-586 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Tundra-Legal was offset by higher latency.

Open question Q-513: whether the observed effect on utilization holds for code-search collections remains untested.

_Handbook page 513 of 540._

<!-- page: 514 -->
### 17.18 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Kestrel deployment the team documented the approach in design note DN-514-18, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-514-14 measured utilization on Harbor-Code. The baseline reached 0.474 and the variant using capacity planning from query growth reached 0.537 (+0.063), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-514-16 measured restore time on Harbor-Code. The baseline reached 0.597 and the variant using autoscaling of stateless query nodes reached 0.643 (+0.046), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-514-82 measured cost per thousand queries on Harbor-Code. The baseline reached 0.798 and the variant using capacity planning from query growth reached 0.892 (+0.094), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-813 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Lumen-40M was small.

_Handbook page 514 of 540._

<!-- page: 515 -->
### 17.19 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Osprey deployment the team documented the approach in design note DN-515-19, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-515-58 measured restore time on Basalt-Web. The baseline reached 0.378 and the variant using snapshot and restore drills reached 0.357 (-0.021), averaged over 5 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-515-14 measured cost per thousand queries on Basalt-Web. The baseline reached 0.823 and the variant using cost attribution per tenant reached 0.896 (+0.073), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-720 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-515: whether the observed effect on utilization holds for low-traffic collections remains untested.

_Handbook page 515 of 540._

<!-- page: 516 -->
### 17.20 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Heron deployment the team documented the approach in design note DN-516-20, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-516-35 measured utilization on Orchid-QA. The baseline reached 0.931 and the variant using autoscaling of stateless query nodes reached 0.956 (+0.025), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-516-15 measured utilization on Orchid-QA. The baseline reached 0.547 and the variant using autoscaling of stateless query nodes reached 0.567 (+0.02), averaged over 3 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-516-42 measured restore time on Orchid-QA. The baseline reached 0.818 and the variant using capacity planning from query growth reached 0.932 (+0.114), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-380 and the mitigation adopted was to cap the configuration.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-516: whether the observed effect on restore time holds for code-search collections remains untested.

_Handbook page 516 of 540._

<!-- page: 517 -->
### 17.21 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles cost attribution per tenant. In the Kestrel deployment the team documented the approach in design note DN-517-21, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-517-69 measured utilization on Basalt-Web. The baseline reached 0.751 and the variant using cost attribution per tenant reached 0.853 (+0.102), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-517-88 measured restore time on Basalt-Web. The baseline reached 0.353 and the variant using autoscaling of stateless query nodes reached 0.429 (+0.076), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-517-18 measured restore time on Basalt-Web. The baseline reached 0.6 and the variant using cost attribution per tenant reached 0.651 (+0.051), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-711 and the mitigation adopted was to monitor utilization.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Saffron-News was small.

Open question Q-517: whether the observed effect on cost per thousand queries holds for enterprise collections remains untested.

_Handbook page 517 of 540._

<!-- page: 518 -->
### 17.22 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles capacity planning from query growth. In the Heron deployment the team documented the approach in design note DN-518-22, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-518-78 measured cost per thousand queries on Basalt-Web. The baseline reached 0.8 and the variant using cost attribution per tenant reached 0.865 (+0.065), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-518-68 measured cost per thousand queries on Basalt-Web. The baseline reached 0.311 and the variant using cost attribution per tenant reached 0.377 (+0.066), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-518-58 measured utilization on Basalt-Web. The baseline reached 0.405 and the variant using capacity planning from query growth reached 0.45 (+0.045), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-139 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Quill-Support was small.

_Handbook page 518 of 540._

<!-- page: 519 -->
### 17.23 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Marten deployment the team documented the approach in design note DN-519-23, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-519-19 measured restore time on Tundra-Legal. The baseline reached 0.77 and the variant using autoscaling of stateless query nodes reached 0.852 (+0.082), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-519-21 measured cost per thousand queries on Tundra-Legal. The baseline reached 0.642 and the variant using capacity planning from query growth reached 0.674 (+0.032), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-242 and the mitigation adopted was to add a regression test.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while autoscaling of stateless query nodes remains opt-in because its benefit on Harbor-Code was offset by higher latency.

_Handbook page 519 of 540._

<!-- page: 520 -->
### 17.24 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles snapshot and restore drills. In the Kestrel deployment the team documented the approach in design note DN-520-24, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-520-62 measured utilization on Basalt-Web. The baseline reached 0.349 and the variant using capacity planning from query growth reached 0.29 (-0.059), averaged over 7 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-520-71 measured restore time on Basalt-Web. The baseline reached 0.939 and the variant using cost attribution per tenant reached 0.906 (-0.033), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-520-11 measured cost per thousand queries on Basalt-Web. The baseline reached 0.368 and the variant using cost attribution per tenant reached 0.481 (+0.113), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-953 and the mitigation adopted was to cap the configuration.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 520 of 540._

<!-- page: 521 -->
### 17.25 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Osprey deployment the team documented the approach in design note DN-521-25, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-521-17 measured utilization on Lumen-40M. The baseline reached 0.753 and the variant using autoscaling of stateless query nodes reached 0.696 (-0.057), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-521-44 measured cost per thousand queries on Lumen-40M. The baseline reached 0.815 and the variant using autoscaling of stateless query nodes reached 0.928 (+0.113), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-817 and the mitigation adopted was to monitor utilization.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Quill-Support was offset by higher latency.

_Handbook page 521 of 540._

<!-- page: 522 -->
### 17.26 Operations and cost — autoscaling of stateless query nodes

This section examines how the operations runbook handles snapshot and restore drills. In the Marten deployment the team documented the approach in design note DN-522-26, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-522-96 measured cost per thousand queries on Saffron-News. The baseline reached 0.411 and the variant using autoscaling of stateless query nodes reached 0.455 (+0.044), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-522-36 measured restore time on Saffron-News. The baseline reached 0.872 and the variant using autoscaling of stateless query nodes reached 0.868 (-0.004), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-522-34 measured utilization on Saffron-News. The baseline reached 0.912 and the variant using autoscaling of stateless query nodes reached 1.029 (+0.117), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-840 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Lumen-40M was offset by higher latency.

Open question Q-522: whether the observed effect on restore time holds for multilingual collections remains untested.

_Handbook page 522 of 540._

<!-- page: 523 -->
### 17.27 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Osprey deployment the team documented the approach in design note DN-523-27, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-523-73 measured utilization on Orchid-QA. The baseline reached 0.586 and the variant using autoscaling of stateless query nodes reached 0.539 (-0.047), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-523-63 measured cost per thousand queries on Orchid-QA. The baseline reached 0.713 and the variant using snapshot and restore drills reached 0.7 (-0.013), averaged over 7 runs with 500 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-268 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: capacity planning from query growth is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Tundra-Legal was limited to long queries.

Open question Q-523: whether the observed effect on utilization holds for code-search collections remains untested.

_Handbook page 523 of 540._

<!-- page: 524 -->
### 17.28 Operations and cost — capacity planning from query growth

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Kestrel deployment the team documented the approach in design note DN-524-28, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-524-51 measured cost per thousand queries on Lumen-40M. The baseline reached 0.561 and the variant using autoscaling of stateless query nodes reached 0.523 (-0.038), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-524-62 measured restore time on Lumen-40M. The baseline reached 0.324 and the variant using snapshot and restore drills reached 0.403 (+0.079), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-524-50 measured utilization on Lumen-40M. The baseline reached 0.533 and the variant using cost attribution per tenant reached 0.581 (+0.048), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Snapshots of large indexes take hours. Operators reported this in incident review IR-723 and the mitigation adopted was to monitor utilization.

Approach in practice: snapshot and restore drills is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Quill-Support was small.

Open question Q-524: whether the observed effect on utilization holds for multilingual collections remains untested.

_Handbook page 524 of 540._

<!-- page: 525 -->
### 17.29 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles cost attribution per tenant. In the Kestrel deployment the team documented the approach in design note DN-525-29, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-525-70 measured restore time on Quill-Support. The baseline reached 0.383 and the variant using snapshot and restore drills reached 0.46 (+0.077), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-525-46 measured restore time on Quill-Support. The baseline reached 0.603 and the variant using autoscaling of stateless query nodes reached 0.684 (+0.081), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-525-16 measured utilization on Quill-Support. The baseline reached 0.898 and the variant using autoscaling of stateless query nodes reached 0.967 (+0.069), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-294 and the mitigation adopted was to cap the configuration.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while capacity planning from query growth remains opt-in because its benefit on Basalt-Web was small.

_Handbook page 525 of 540._

<!-- page: 526 -->
### 17.30 Operations and cost — snapshot and restore drills

This section examines how the operations runbook handles snapshot and restore drills. In the Marten deployment the team documented the approach in design note DN-526-30, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-526-40 measured cost per thousand queries on Saffron-News. The baseline reached 0.538 and the variant using capacity planning from query growth reached 0.525 (-0.013), averaged over 7 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-526-54 measured cost per thousand queries on Saffron-News. The baseline reached 0.893 and the variant using capacity planning from query growth reached 0.997 (+0.104), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Autoscaling cannot add shards without reindexing. Operators reported this in incident review IR-118 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: autoscaling of stateless query nodes is enabled by default for new indexes, while snapshot and restore drills remains opt-in because its benefit on Lumen-40M was inconsistent.

_Handbook page 526 of 540._

<!-- page: 527 -->
### 17.31 Operations and cost — cost attribution per tenant

This section examines how the operations runbook handles autoscaling of stateless query nodes. In the Marten deployment the team documented the approach in design note DN-527-31, which describes the trade-off between cost per thousand queries and restore time and records the decision taken after review.

Experiment E-527-53 measured cost per thousand queries on Lumen-40M. The baseline reached 0.585 and the variant using capacity planning from query growth reached 0.701 (+0.116), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-527-68 measured utilization on Lumen-40M. The baseline reached 0.377 and the variant using cost attribution per tenant reached 0.439 (+0.062), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Cost attribution ignores shared cache benefits. Operators reported this in incident review IR-962 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: cost attribution per tenant is enabled by default for new indexes, while cost attribution per tenant remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 527 of 540._

<!-- page: 528 -->

## Chapter 18: Roadmap and governance

### 18.1 Roadmap and governance — ownership registry for evaluation suites

This section examines how the governance board handles ownership registry for evaluation suites. In the Osprey deployment the team documented the approach in design note DN-528-1, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-528-22 measured release cadence on Harbor-Code. The baseline reached 0.524 and the variant using quarterly relevance reviews reached 0.51 (-0.014), averaged over 5 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-528-47 measured review coverage on Harbor-Code. The baseline reached 0.68 and the variant using release trains with index freezes reached 0.771 (+0.091), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-528-40 measured release cadence on Harbor-Code. The baseline reached 0.421 and the variant using release trains with index freezes reached 0.49 (+0.069), averaged over 3 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Ownership changes leave suites unmaintained. Operators reported this in incident review IR-141 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: quarterly relevance reviews is enabled by default for new indexes, while release trains with index freezes remains opt-in because its benefit on Saffron-News was offset by higher latency.

Open question Q-528: whether the observed effect on open regressions holds for code-search collections remains untested.

_Handbook page 528 of 540._

<!-- page: 529 -->
### 18.2 Roadmap and governance — release trains with index freezes

This section examines how the governance board handles quarterly relevance reviews. In the Marten deployment the team documented the approach in design note DN-529-2, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-529-55 measured open regressions on Quill-Support. The baseline reached 0.733 and the variant using quarterly relevance reviews reached 0.667 (-0.066), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-529-73 measured open regressions on Quill-Support. The baseline reached 0.589 and the variant using release trains with index freezes reached 0.602 (+0.013), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-529-80 measured release cadence on Quill-Support. The baseline reached 0.923 and the variant using release trains with index freezes reached 0.901 (-0.022), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Ownership changes leave suites unmaintained. Operators reported this in incident review IR-536 and the mitigation adopted was to cap the configuration.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while ownership registry for evaluation suites remains opt-in because its benefit on Basalt-Web was inconsistent.

_Handbook page 529 of 540._

<!-- page: 530 -->
### 18.3 Roadmap and governance — quarterly relevance reviews

This section examines how the governance board handles ownership registry for evaluation suites. In the Osprey deployment the team documented the approach in design note DN-530-3, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-530-26 measured open regressions on Saffron-News. The baseline reached 0.602 and the variant using ownership registry for evaluation suites reached 0.527 (-0.075), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-530-16 measured release cadence on Saffron-News. The baseline reached 0.918 and the variant using ownership registry for evaluation suites reached 0.89 (-0.028), averaged over 3 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Ownership changes leave suites unmaintained. Operators reported this in incident review IR-956 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while quarterly relevance reviews remains opt-in because its benefit on Harbor-Code was inconsistent.

_Handbook page 530 of 540._

<!-- page: 531 -->
### 18.4 Roadmap and governance — quarterly relevance reviews

This section examines how the governance board handles deprecation policy for ranking features. In the Kestrel deployment the team documented the approach in design note DN-531-4, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-531-98 measured release cadence on Quill-Support. The baseline reached 0.312 and the variant using deprecation policy for ranking features reached 0.348 (+0.036), averaged over 3 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-531-59 measured open regressions on Quill-Support. The baseline reached 0.925 and the variant using deprecation policy for ranking features reached 1.019 (+0.094), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-531-67 measured review coverage on Quill-Support. The baseline reached 0.629 and the variant using deprecation policy for ranking features reached 0.549 (-0.08), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-547 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while release trains with index freezes remains opt-in because its benefit on Orchid-QA was small.

Open question Q-531: whether the observed effect on release cadence holds for enterprise collections remains untested.

> KEY FACT K5: The index freeze for release 9.4 is scheduled for 14 March 2027.

_Handbook page 531 of 540._

<!-- page: 532 -->
### 18.5 Roadmap and governance — deprecation policy for ranking features

This section examines how the governance board handles ownership registry for evaluation suites. In the Kestrel deployment the team documented the approach in design note DN-532-5, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-532-63 measured open regressions on Tundra-Legal. The baseline reached 0.457 and the variant using quarterly relevance reviews reached 0.533 (+0.076), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-532-66 measured open regressions on Tundra-Legal. The baseline reached 0.463 and the variant using quarterly relevance reviews reached 0.391 (-0.072), averaged over 7 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Ownership changes leave suites unmaintained. Operators reported this in incident review IR-270 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while quarterly relevance reviews remains opt-in because its benefit on Tundra-Legal was inconsistent.

Open question Q-532: whether the observed effect on open regressions holds for multilingual collections remains untested.

_Handbook page 532 of 540._

<!-- page: 533 -->
### 18.6 Roadmap and governance — quarterly relevance reviews

This section examines how the governance board handles ownership registry for evaluation suites. In the Heron deployment the team documented the approach in design note DN-533-6, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-533-11 measured review coverage on Basalt-Web. The baseline reached 0.839 and the variant using quarterly relevance reviews reached 0.766 (-0.073), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-533-51 measured release cadence on Basalt-Web. The baseline reached 0.589 and the variant using ownership registry for evaluation suites reached 0.638 (+0.049), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-533-63 measured open regressions on Basalt-Web. The baseline reached 0.758 and the variant using quarterly relevance reviews reached 0.788 (+0.03), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-170 and the mitigation adopted was to add a regression test.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while release trains with index freezes remains opt-in because its benefit on Orchid-QA was offset by higher latency.

_Handbook page 533 of 540._

<!-- page: 534 -->
### 18.7 Roadmap and governance — ownership registry for evaluation suites

This section examines how the governance board handles deprecation policy for ranking features. In the Kestrel deployment the team documented the approach in design note DN-534-7, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-534-83 measured open regressions on Orchid-QA. The baseline reached 0.751 and the variant using quarterly relevance reviews reached 0.672 (-0.079), averaged over 5 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-534-79 measured open regressions on Orchid-QA. The baseline reached 0.445 and the variant using release trains with index freezes reached 0.529 (+0.084), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-534-90 measured release cadence on Orchid-QA. The baseline reached 0.926 and the variant using ownership registry for evaluation suites reached 0.855 (-0.071), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-926 and the mitigation adopted was to cap the configuration.

Approach in practice: deprecation policy for ranking features is enabled by default for new indexes, while deprecation policy for ranking features remains opt-in because its benefit on Quill-Support was inconsistent.

Open question Q-534: whether the observed effect on review coverage holds for multilingual collections remains untested.

_Handbook page 534 of 540._

<!-- page: 535 -->
### 18.8 Roadmap and governance — quarterly relevance reviews

This section examines how the governance board handles release trains with index freezes. In the Marten deployment the team documented the approach in design note DN-535-8, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-535-57 measured open regressions on Lumen-40M. The baseline reached 0.511 and the variant using release trains with index freezes reached 0.591 (+0.08), averaged over 5 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-535-63 measured release cadence on Lumen-40M. The baseline reached 0.584 and the variant using quarterly relevance reviews reached 0.596 (+0.012), averaged over 3 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Freezes delay urgent ranking fixes. Operators reported this in incident review IR-685 and the mitigation adopted was to schedule periodic rebuilds.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while ownership registry for evaluation suites remains opt-in because its benefit on Harbor-Code was limited to long queries.

_Handbook page 535 of 540._

<!-- page: 536 -->
### 18.9 Roadmap and governance — ownership registry for evaluation suites

This section examines how the governance board handles quarterly relevance reviews. In the Kestrel deployment the team documented the approach in design note DN-536-9, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-536-64 measured review coverage on Lumen-40M. The baseline reached 0.532 and the variant using quarterly relevance reviews reached 0.457 (-0.075), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-536-72 measured open regressions on Lumen-40M. The baseline reached 0.567 and the variant using ownership registry for evaluation suites reached 0.644 (+0.077), averaged over 7 runs with 1850 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-536-77 measured review coverage on Lumen-40M. The baseline reached 0.735 and the variant using ownership registry for evaluation suites reached 0.757 (+0.022), averaged over 3 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-441 and the mitigation adopted was to monitor review coverage.

Approach in practice: quarterly relevance reviews is enabled by default for new indexes, while release trains with index freezes remains opt-in because its benefit on Tundra-Legal was limited to long queries.

_Handbook page 536 of 540._

<!-- page: 537 -->
### 18.10 Roadmap and governance — release trains with index freezes

This section examines how the governance board handles release trains with index freezes. In the Heron deployment the team documented the approach in design note DN-537-10, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-537-13 measured release cadence on Saffron-News. The baseline reached 0.308 and the variant using quarterly relevance reviews reached 0.33 (+0.022), averaged over 7 runs with 1000 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-537-58 measured open regressions on Saffron-News. The baseline reached 0.781 and the variant using ownership registry for evaluation suites reached 0.833 (+0.052), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-149 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: release trains with index freezes is enabled by default for new indexes, while deprecation policy for ranking features remains opt-in because its benefit on Quill-Support was small.

_Handbook page 537 of 540._

<!-- page: 538 -->
### 18.11 Roadmap and governance — ownership registry for evaluation suites

This section examines how the governance board handles quarterly relevance reviews. In the Osprey deployment the team documented the approach in design note DN-538-11, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-538-75 measured open regressions on Orchid-QA. The baseline reached 0.301 and the variant using ownership registry for evaluation suites reached 0.417 (+0.116), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-538-84 measured release cadence on Orchid-QA. The baseline reached 0.844 and the variant using release trains with index freezes reached 0.918 (+0.074), averaged over 3 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Freezes delay urgent ranking fixes. Operators reported this in incident review IR-752 and the mitigation adopted was to cap the configuration.

Approach in practice: ownership registry for evaluation suites is enabled by default for new indexes, while release trains with index freezes remains opt-in because its benefit on Basalt-Web was limited to long queries.

Open question Q-538: whether the observed effect on review coverage holds for enterprise collections remains untested.

> KEY FACT K6: The relevance evaluation suite is owned by the Search Quality Guild (on-call alias sqg-oncall).

_Handbook page 538 of 540._

<!-- page: 539 -->
### 18.12 Roadmap and governance — quarterly relevance reviews

This section examines how the governance board handles deprecation policy for ranking features. In the Kestrel deployment the team documented the approach in design note DN-539-12, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-539-93 measured release cadence on Lumen-40M. The baseline reached 0.402 and the variant using deprecation policy for ranking features reached 0.403 (+0.001), averaged over 5 runs with 1850 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-539-27 measured open regressions on Lumen-40M. The baseline reached 0.483 and the variant using deprecation policy for ranking features reached 0.58 (+0.097), averaged over 5 runs with 500 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Experiment E-539-11 measured open regressions on Lumen-40M. The baseline reached 0.663 and the variant using ownership registry for evaluation suites reached 0.697 (+0.034), averaged over 5 runs with 200 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Freezes delay urgent ranking fixes. Operators reported this in incident review IR-869 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: ownership registry for evaluation suites is enabled by default for new indexes, while deprecation policy for ranking features remains opt-in because its benefit on Quill-Support was small.

_Handbook page 539 of 540._

<!-- page: 540 -->
### 18.13 Roadmap and governance — release trains with index freezes

This section examines how the governance board handles deprecation policy for ranking features. In the Marten deployment the team documented the approach in design note DN-540-13, which describes the trade-off between release cadence and open regressions and records the decision taken after review.

Experiment E-540-12 measured review coverage on Harbor-Code. The baseline reached 0.535 and the variant using quarterly relevance reviews reached 0.512 (-0.023), averaged over 7 runs with 200 judged queries. The authors note that the difference was not statistically significant at p < 0.05.

Experiment E-540-45 measured open regressions on Harbor-Code. The baseline reached 0.9 and the variant using quarterly relevance reviews reached 0.997 (+0.097), averaged over 3 runs with 1000 judged queries. The authors note that the difference was statistically significant at p < 0.05.

Limitation: Deprecated features linger in old indexes. Operators reported this in incident review IR-719 and the mitigation adopted was to document the behaviour in the runbook.

Approach in practice: ownership registry for evaluation suites is enabled by default for new indexes, while ownership registry for evaluation suites remains opt-in because its benefit on Basalt-Web was limited to long queries.

_Handbook page 540 of 540._
