"""Generate the Lab 3 corpus (deterministic, seed 2026).

    python fixtures/gen_corpus.py            -> fixtures/corpus/input/   (initial corpus, unsorted)
                                                fixtures/corpus/new_files/ (later batch for CLI ingestion)
                                                fixtures/expectations.json (control facts / expected sources)

The initial corpus = the 14 Lab 1 input files (copied unchanged) + 34 generated course/technical
documents in five topics (storage engines, checkpointing/recovery, search/IR, distributed systems,
ML/NLP). Generated documents are made from sentence banks, so they read like study notes rather than
literature; they exist to exercise ingestion, L0/L1/L2 navigation and the three search methods.

Control material (see expectations.json):
  * exact codes        ERR-CKPT-4471, wal.fsync_interval_ms, RFC-0042 (+ ERR-CKPT-5120 in new_files)
  * paraphrases        facts phrased without the words a user is likely to type
  * cross-document     two-hop facts (system X uses library Y; Y has limitation Z)
  * finite scope       every storage-engine document contains limitation mentions marked
                       "Known limitation (LIM-xx)"; three more are phrased without that marker
                       (semantic only). The 64-page manual has mentions on late pages.
  * unanswerable       the corpus never states a license for Kestrel KV.
"""
from __future__ import annotations

import json
import random
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB1_INPUT = HERE.parent.parent / "lab1" / "fixtures" / "initial_input"
LAB1_NEW = HERE.parent.parent / "lab1" / "fixtures" / "new_arrivals"
OUT = HERE / "corpus"
R = random.Random(2026)

# --------------------------------------------------------------------------- sentence banks
BANK = {
    "storage": [
        "{sys} keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches {n} MB.",
        "Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.",
        "Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.",
        "The write path appends every mutation to the log before it is applied to the memory table.",
        "Range scans merge iterators from the memory table and from every level that overlaps the requested key range.",
        "Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.",
        "Write amplification measures how many times a byte is rewritten between the first flush and the last level.",
        "Operators tune the level size multiplier; the default of {m} trades read cost against compaction work.",
        "Page caches hold hot blocks; a miss costs one random read on the data device.",
        "A B-tree node is split when it overflows, and the parent receives a new separator key.",
        "Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.",
        "Checksums are stored per block and verified on every read from disk.",
        "The manifest file lists the live sorted files; it is rewritten atomically after each compaction.",
        "Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.",
        "{sys} exposes counters for stalled writes, pending compaction bytes and cache hit ratio.",
        "Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.",
    ],
    "checkpoint": [
        "A checkpoint captures enough state to restart a computation without repeating completed work.",
        "{sys} writes a checkpoint after every completed step and keys it by thread identifier.",
        "Restoring a checkpoint replays the saved message history and reattaches pending tool calls.",
        "Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.",
        "A checkpoint must be written atomically: readers either see the previous version or the new one.",
        "Idempotent side effects allow a restarted worker to repeat the last action safely.",
        "The recovery procedure compares the stored step number with the work queue before continuing.",
        "Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.",
        "Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.",
        "{sys} stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.",
        "Each saved snapshot records the schema version so that old checkpoints can be migrated.",
        "Operators can list, inspect and delete checkpoints with the administrative command line.",
        "Durable queues complement checkpoints by remembering which external requests were already sent.",
        "Retention policies keep the last {n} checkpoints per thread and archive older ones.",
    ],
    "search": [
        "An inverted index maps each term to the documents that contain it.",
        "BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.",
        "Analyzers lowercase, tokenize and optionally stem terms before they are written to the index.",
        "Phrase queries need positional postings so that adjacent terms can be verified.",
        "Dense retrieval embeds queries and passages into the same vector space and compares them by cosine similarity.",
        "Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.",
        "Hybrid retrieval combines lexical and vector scores, for example with reciprocal rank fusion.",
        "Exact-match search for identifiers and error codes is better served by keyword fields than by embeddings.",
        "Query expansion adds related terms, which can improve recall but may hurt precision.",
        "Pagination with a stable sort and a search-after cursor avoids skipping or repeating results.",
        "Evaluation uses judged queries; precision at k only looks at the first k results.",
        "Chunking long documents into passages improves vector search but loses some document-level context.",
        "A navigational index stores document summaries and tables of contents next to the passages.",
        "Highlighting returns the matching fragment so the reader can verify why a result was returned.",
    ],
    "distributed": [
        "A replicated log is agreed on by a majority of nodes before an entry is considered committed.",
        "Heartbeats from the leader reset the election timers on the followers.",
        "Network partitions can leave a minority side that is unable to make progress.",
        "Linearizable reads must either go through the leader or use a lease that bounds clock drift.",
        "Membership changes are applied in two phases to avoid two disjoint majorities.",
        "Log compaction replaces a prefix of the log with a snapshot of the state machine.",
        "{sys} retries failed RPCs with exponential backoff and jitter.",
        "Quorum reads and writes guarantee overlap when R + W is greater than N.",
        "Hinted handoff stores writes for an unavailable replica and replays them when it returns.",
        "Vector clocks detect concurrent updates that need to be reconciled.",
        "Two-phase commit blocks if the coordinator fails after the prepare phase.",
        "Idempotency keys let a server recognise a retried request and return the original result.",
    ],
    "ml": [
        "Self-attention lets every token attend to every other token in the sequence.",
        "The transformer block combines multi-head attention, a feed-forward layer and residual connections.",
        "Tokenizers split text into subword units so that rare words are still representable.",
        "The context window limits how many tokens a model can process in one call.",
        "Fine-tuning adapts a pretrained model to a task with a smaller labelled dataset.",
        "Embeddings map text to dense vectors whose distances reflect semantic similarity.",
        "Learning-rate warmup avoids unstable updates at the start of training.",
        "Evaluation on a held-out split estimates how the model generalizes.",
        "Retrieval-augmented generation supplies retrieved passages as additional context.",
        "Prompt templates fix the instructions so that outputs are easier to parse.",
        "Beam search keeps several candidate sequences while greedy decoding keeps only one.",
        "Agents alternate between reasoning steps and tool calls until they can answer.",
    ],
}

SECTION_TITLES = {
    "storage": ["Overview", "Write path", "Read path", "Compaction", "Configuration", "Monitoring",
                "Failure handling", "Operational notes"],
    "checkpoint": ["Overview", "What is saved", "Restore procedure", "Consistency", "Storage backends",
                   "Operations", "Troubleshooting"],
    "search": ["Motivation", "Indexing", "Query processing", "Scoring", "Vector retrieval", "Evaluation",
               "Practical advice"],
    "distributed": ["Model", "Replication", "Elections", "Partitions", "Client semantics", "Operations"],
    "ml": ["Introduction", "Architecture", "Training", "Inference", "Evaluation", "Exercises"],
}


def para(topic: str, sysname: str, k: int) -> list[str]:
    sents = R.sample(BANK[topic], k=min(k, len(BANK[topic])))
    out = []
    for s in sents:
        s = s.format(sys=sysname, n=R.choice([4, 8, 16, 32, 64]), m=R.choice([8, 10, 12]))
        out.append(s[0].upper() + s[1:])
    # wrap into lines of 2 sentences
    return [" ".join(out[i:i + 2]) for i in range(0, len(out), 2)]


def md_doc(title: str, topic: str, sysname: str, n_sections: int, extra: dict[str, list[str]],
           intro: str, headings=True, lines_per=(3, 6)) -> str:
    titles = SECTION_TITLES[topic][:n_sections]
    out = [f"# {title}" if headings else title.upper(), "", intro, ""]
    for t in titles:
        out.append(f"## {t}" if headings else f"{t}:")
        out += para(topic, sysname, R.randint(*lines_per) * 2)
        out += extra.get(t, [])
        out.append("")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------- storage scope (finite)
# Every storage-engine document; each limitation is an expected exhaustive mention.
LIMITS: list[dict] = []


def lim(code: str, text: str, marked=True) -> str:
    LIMITS.append({"code": code, "text": text, "marked": marked})
    return f"Known limitation ({code}): {text}" if marked else text


STORAGE_DOCS = [
    ("kestrel_kv_architecture.md", "Kestrel KV: architecture notes", "Kestrel KV", {
        "Compaction": [lim("LIM-01", "Kestrel KV uses size-tiered compaction, so a full compaction temporarily needs up to twice the live data size in free disk space."),
                       "Kestrel KV relies on size-tiered compaction for all column families."],
        "Read path": [lim("LIM-02", "range scans over more than 10,000 keys cannot use the bloom filters and fall back to full file iteration.")],
    }),
    ("marlin_log_store.md", "Marlin Log Store design", "Marlin", {
        "Write path": ["The journal is flushed to stable media before a write is acknowledged, so acknowledged writes survive a sudden loss of power.",
                       "The fsync cadence is controlled by `wal.fsync_interval_ms = 250`; lower values reduce the window of unflushed group commits."],
        "Failure handling": [lim("LIM-03", "Marlin cannot recover a segment whose header checksum is corrupted; the segment must be restored from a replica.")],
        "Operational notes": [lim("LIM-04", "segment files larger than 2 GiB are rejected on 32-bit builds.")],
    }),
    ("btree_page_layout.md", "Lecture: B-tree page layout", "the textbook engine", {
        "Write path": [lim("LIM-05", "in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree.")],
        "Operational notes": ["One drawback worth noting is that sequential inserts of random UUID keys fragment the leaf pages and inflate the tree by about forty percent."],
    }),
    ("lsm_tuning_guide.txt", "LSM tuning guide", "the engine", {
        "Configuration": [lim("LIM-06", "raising the memtable size beyond 256 MB lengthens recovery because the whole log must be replayed.")],
        "Monitoring": [lim("LIM-07", "write stalls are reported only after 5 seconds, so short stalls are invisible in the dashboard.")],
    }),
    ("osprey_columnar_format.md", "Osprey columnar file format", "Osprey", {
        "Read path": [lim("LIM-08", "Osprey files cannot be appended to; every batch produces a new file.")],
        "Configuration": [lim("LIM-09", "dictionary encoding is disabled for columns with more than 65,536 distinct values.")],
    }),
    ("storage_review_meeting.txt", "Storage review meeting notes", "the storage team", {
        "Overview": ["Attendees reviewed the Kestrel KV and Marlin incidents from the last sprint."],
        "Failure handling": [lim("LIM-10", "the backup tool skips files opened with O_DIRECT, so those files are missing from snapshots.")],
        "Operational notes": ["A weakness that came up again: restores are single-threaded and a 2 TB node takes most of a day to rebuild."],
    }),
    ("heron_wal_benchmark.md", "WAL benchmark for Project Heron", "Heron", {
        "Write path": [lim("LIM-11", "group commit adds up to 3 ms latency at low load because the writer waits for a batch.")],
    }),
]

MANUAL_PAGES = 64
MANUAL_LIMITS = {   # page -> limitation (late pages included on purpose)
    7: ("LIM-12", "the compaction scheduler ignores per-tenant quotas."),
    23: ("LIM-13", "online schema changes are not supported for tables with secondary indexes."),
    41: ("LIM-14", "snapshot export throughput is capped at one stream per node."),
    57: ("LIM-15", "the repair command cannot run while a compaction is in progress on the same table."),
    62: ("LIM-16", "encryption at rest does not cover the write-ahead log."),
}
MANUAL_SEMANTIC = {49: "Be aware that the cache warmer only loads the first level, so cold reads stay slow for hours after a restart."}


def manual() -> str:
    out = ["# Kestrel KV Operations Manual", "",
           "This manual covers installation, configuration, monitoring and recovery of Kestrel KV clusters.", ""]
    chapters = ["Installation", "Configuration", "Storage layout", "Compaction", "Monitoring", "Backup and restore",
                "Repair", "Security"]
    for p in range(1, MANUAL_PAGES + 1):
        out.append(f"<!-- page: {p} -->")
        ch = (p - 1) // 8
        if (p - 1) % 8 == 0:
            out.append(f"## Chapter {ch + 1}: {chapters[ch]}")
            out.append("")
        out.append(f"### {chapters[ch]} {((p - 1) % 8) + 1}")
        out += para("storage", "Kestrel KV", 6)
        if p in MANUAL_LIMITS:
            code, text = MANUAL_LIMITS[p]
            out.append(lim(code, text))
        if p in MANUAL_SEMANTIC:
            LIMITS.append({"code": f"SEM-p{p}", "text": MANUAL_SEMANTIC[p], "marked": False})
            out.append(MANUAL_SEMANTIC[p])
        out += para("storage", "Kestrel KV", 4)
        out.append("")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------- other topics
OTHER_DOCS = [
    # checkpointing / recovery
    ("tern_snapshot_library.md", "Tern snapshot library", "checkpoint", "Tern", {
        "Consistency": ["Tern snapshots are taken only at step boundaries; if a worker crashes in the middle of a step, the partial step is lost and must be recomputed."],
    }),
    ("project_heron_overview.md", "Project Heron overview", "checkpoint", "Heron", {
        "Overview": ["Project Heron is a document-processing agent platform.",
                     "Project Heron persists agent state with the Tern snapshot library and stores its write-ahead log in Marlin."],
    }),
    ("agent_checkpointing_lecture.md", "Lecture: checkpointing long-running agents", "checkpoint", "the agent runtime", {
        "Restore procedure": ["When a resumed agent finds a tool call without a result, it should mark the call as interrupted and re-check external state."],
    }),
    ("checkpoint_troubleshooting.md", "Checkpoint troubleshooting guide", "checkpoint", "the runtime", {
        "Troubleshooting": ["Error ERR-CKPT-4471 means the stored checkpoint was written by a newer schema version than the running worker; upgrade the worker or run the migration tool before resuming."],
    }),
    ("distributed_snapshots_chandy_lamport.md", "Distributed snapshots (Chandy-Lamport)", "checkpoint", "the snapshot algorithm", {
        "Consistency": ["Markers sent on every channel guarantee a consistent cut without stopping the system."],
    }),
    ("stream_checkpoint_comparison.txt", "Comparison of stream checkpoint approaches", "checkpoint", "each framework", {
        "Overview": ["Aligned barriers give exactly-once state but add latency under backpressure; unaligned checkpoints store in-flight buffers instead."],
    }),
    # search / IR
    ("lecture05_bm25_deep_dive.md", "Lecture 5: BM25 deep dive", "search", "BM25", {}),
    ("lecture06_dense_retrieval.md", "Lecture 6: dense retrieval", "search", "the dual encoder", {}),
    ("hybrid_search_design_rfc.md", "RFC-0042: hybrid search for the course portal", "search", "the portal", {
        "Motivation": ["RFC-0042 proposes running keyword and vector retrieval side by side and merging them with reciprocal rank fusion (k = 60)."],
    }),
    ("navigational_index_notes.md", "Notes on navigational indexes", "search", "the navigator", {}),
    ("search_eval_lab_handout.txt", "Search evaluation lab handout", "search", "the lab", {}),
    ("es_mapping_cheatsheet.md", "Elasticsearch mapping cheat sheet", "search", "Elasticsearch", {
        "Practical advice": ["Use a keyword sub-field for identifiers such as error codes; analysed text fields split them into tokens."],
    }),
    # distributed systems
    ("raft_consensus_lecture.md", "Lecture: Raft consensus", "distributed", "Raft", {
        "Elections": ["When the current leader disappears, the remaining followers stop hearing from it and pick a successor within roughly two heartbeat intervals, so the cluster keeps serving requests."],
    }),
    ("quorum_replication_notes.md", "Quorum replication notes", "distributed", "the store", {}),
    ("partition_tolerance_casebook.txt", "Partition tolerance casebook", "distributed", "the service", {}),
    ("idempotent_rpc_patterns.md", "Idempotent RPC patterns", "distributed", "the gateway", {}),
    ("two_phase_commit_pitfalls.md", "Two-phase commit pitfalls", "distributed", "the coordinator", {}),
    # ML / NLP
    ("lecture09_tokenization.md", "Lecture 9: tokenization", "ml", "the tokenizer", {}),
    ("lecture10_context_windows.md", "Lecture 10: context windows and long inputs", "ml", "the model", {
        "Inference": ["Compaction summarizes old turns so that a long conversation fits into the context window again."],
    }),
    ("rag_project_brief.md", "Project brief: retrieval-augmented course assistant", "ml", "the assistant", {}),
    ("finetuning_lab_notes.txt", "Fine-tuning lab notes", "ml", "the classifier", {}),
    ("agent_tool_use_lecture.md", "Lecture: agents and tool use", "ml", "the agent", {}),
]

NEW_FILES = [
    ("lecture08_vector_search.md", "Lecture 8: vector search in practice", "search", "the vector index", {
        "Vector retrieval": ["HNSW parameter m controls graph degree; ef_search controls the size of the candidate list at query time."],
    }),
    ("checkpoint_postmortem_2026-11.md", "Postmortem: checkpoint restore failure (November 2026)", "checkpoint", "the runtime", {
        "Troubleshooting": ["The outage was caused by ERR-CKPT-5120, a checkpoint whose parent pointer referenced a pruned snapshot; restores now verify the parent chain before loading."],
    }),
]


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    inp, new = OUT / "input", OUT / "new_files"
    # Lab 1 corpus (unchanged; keeps its sub-folders and the empty file)
    for f in sorted(LAB1_INPUT.rglob("*")):
        if f.is_file():
            write(inp / f.relative_to(LAB1_INPUT), f.read_text(encoding="utf-8"))
    for f in sorted(LAB1_NEW.glob("*")):
        write(new / f.name, f.read_text(encoding="utf-8"))
    for name, title, sysname, extra in STORAGE_DOCS:
        txt = name.endswith(".txt")
        write(inp / name, md_doc(title, "storage", sysname, 8, extra,
                                 f"These notes describe {sysname} and how it stores data on disk.",
                                 headings=not txt))
    write(inp / "kestrel_ops_manual.md", manual())
    for name, title, topic, sysname, extra in OTHER_DOCS:
        txt = name.endswith(".txt")
        write(inp / name, md_doc(title, topic, sysname, len(SECTION_TITLES[topic]), extra,
                                 f"Study notes on {title.split(':')[-1].strip().lower()}.", headings=not txt))
    for name, title, topic, sysname, extra in NEW_FILES:
        write(new / name, md_doc(title, topic, sysname, len(SECTION_TITLES[topic]), extra,
                                 f"Study notes on {title.split(':')[-1].strip().lower()}."))

    # locate every expected mention (path + line) for the expectations file
    def find(text: str, root: Path):
        hits = []
        for f in sorted(root.rglob("*")):
            if f.is_file():
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    if text in line:
                        page = None
                        for j in range(i, 0, -1):
                            ln = f.read_text(encoding="utf-8").splitlines()[j - 1]
                            if ln.startswith("<!-- page:"):
                                page = int(ln.split(":")[1].split("-")[0])
                                break
                        hits.append({"file": f.relative_to(root).as_posix(), "line": i, "page": page})
        return hits

    # the two un-marked storage-doc drawbacks
    for name, _t, _s, extra in STORAGE_DOCS:
        for lines in extra.values():
            for ln in lines:
                if ln.startswith(("One drawback", "A weakness")):
                    LIMITS.append({"code": "SEM-" + name.split(".")[0], "text": ln, "marked": False})
    for item in LIMITS:
        item["locations"] = find(item["text"], inp)
        assert item["locations"], item
    storage_files = sorted({n for n, *_ in STORAGE_DOCS} | {"kestrel_ops_manual.md"})
    exp = {
        "seed": 2026,
        "exhaustive_scope": {
            "description": "storage-engine documents (the folder the ingestion agent creates for them, "
                           "e.g. data/storage)",
            "files": storage_files,
            "marked_mentions": sum(1 for x in LIMITS if x["marked"]),
            "unmarked_mentions": sum(1 for x in LIMITS if not x["marked"]),
            "mentions": LIMITS,
        },
        "control_facts": [
            {"id": "exact-code", "query": "What does ERR-CKPT-4471 mean?", "expect_file": "checkpoint_troubleshooting.md",
             "expect_text": "ERR-CKPT-4471"},
            {"id": "exact-config", "query": "wal.fsync_interval_ms", "expect_file": "marlin_log_store.md",
             "expect_text": "wal.fsync_interval_ms = 250"},
            {"id": "exact-rfc", "query": "RFC-0042", "expect_file": "hybrid_search_design_rfc.md", "expect_text": "RFC-0042"},
            {"id": "paraphrase-durability", "query": "Do confirmed writes persist if the machine unexpectedly shuts down?",
             "expect_file": "marlin_log_store.md", "expect_text": "survive a sudden loss of power"},
            {"id": "paraphrase-leader", "query": "What happens when the primary node dies?",
             "expect_file": "raft_consensus_lecture.md", "expect_text": "pick a successor"},
            {"id": "cross-doc-heron", "query": "What happens to Project Heron's agent state if a worker crashes mid-step?",
             "expect_files": ["project_heron_overview.md", "tern_snapshot_library.md"],
             "expect_text": ["Tern snapshot library", "the partial step is lost"]},
            {"id": "cross-doc-kestrel", "query": "How much free disk does Kestrel KV need during a full compaction?",
             "expect_files": ["kestrel_kv_architecture.md"], "expect_text": ["twice the live data size"]},
            {"id": "unanswerable", "query": "Under which license is Kestrel KV released?", "expect": "insufficient evidence"},
            {"id": "new-file-code", "query": "ERR-CKPT-5120", "expect_file": "checkpoint_postmortem_2026-11.md",
             "expect_text": "ERR-CKPT-5120", "after": "new_files ingestion"},
        ],
    }
    for f in exp["control_facts"]:
        files = f.get("expect_files") or ([f["expect_file"]] if "expect_file" in f else [])
        texts = f["expect_text"] if isinstance(f.get("expect_text"), list) else ([f["expect_text"]] if "expect_text" in f else [])
        for t in texts:
            assert any(t in (inp / fn).read_text(encoding="utf-8") if (inp / fn).exists()
                       else t in (new / fn).read_text(encoding="utf-8") for fn in files), (f["id"], t)
    (HERE / "expectations.json").write_text(json.dumps(exp, indent=2) + "\n", encoding="utf-8")
    n_in = sum(1 for f in inp.rglob("*") if f.is_file())
    n_new = sum(1 for f in new.rglob("*") if f.is_file())
    print(f"input: {n_in} files, new_files: {n_new} files, limitation mentions: {len(LIMITS)} "
          f"({exp['exhaustive_scope']['marked_mentions']} marked)")


if __name__ == "__main__":
    main()
