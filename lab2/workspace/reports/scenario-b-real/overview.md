# Overview — scenario-b-real

**Goal:** Research state-storage approaches for LLM agents. Find sources yourself, study them, compare limitations and write an evidence-backed overview. Stay within budget and state what remains unverified.

## Introduction: State-Storage Approaches for LLM Agents

# State-Storage Approaches for LLM Agents: Evidence-Backed Overview

## Scope and Method

This overview compares state-storage (memory/checkpoint) approaches for LLM agents, drawing on evidence from five fetched web pages:

1. **LangGraph Checkpointers** (docs.langchain.com) — official LangChain documentation on checkpointers [E002, E003]
2. **LangGraph Persistence** (docs.langchain.com) — official LangChain documentation on the persistence layer [E001, E004, E005, E006]
3. **Amazon DynamoDB as a LangGraph checkpoint store** (docs.aws.amazon.com) — AWS documentation on DynamoDBSaver [E007, E008, E009]
4. **LangChain blog: How to build memory into AI agents** (www.langchain.com) — LangChain blog on memory [E010, E011, E012]
5. **MachineLearningMastery: The AI Agent Memory Stack** (machinelearningmastery.com) — article on memory design patterns [E013, E014, E015, E016, E017, E018]

All claims are cited to specific line ranges in the fetched documents (data/web/). Search snippets were not used as evidence.

## What State Storage Is For

LLMs do not retain information between calls; each run works only with the text provided in that request [E013]. Memory is durable context that an agent can retrieve across runs to guide its behavior — including facts, preferences, past interactions, instructions, skills, examples, and learned patterns [E010]. Short-term memory is context available during the current task; long-term memory persists beyond the current run [E011].

LangGraph's persistence layer gives agents short-term memory through checkpointers and long-term memory through stores [E004]. Checkpointers save graph state as checkpoints at each step, enabling persistence, human-in-the-loop, and fault-tolerant execution [E002]. A checkpointer saves a snapshot of graph state at each super-step, organized into threads; enables human-in-the-loop workflows, time travel debugging, fault-tolerant execution, and conversational memory [E003]. Persistence lets LangGraph applications keep useful information beyond a single graph run — matters when an agent needs to continue a conversation, resume after an interruption, recover from a failure, or remember information [E005].

## Approaches Compared

| Approach | Source | Key Capabilities | Key Limitations |
|---|---|---|---|
| In-memory checkpointers (MemorySaver/InMemorySaver) | LangGraph docs [E001] | Simple, fast, no setup | All checkpoints lost on process restart |
| Persistent checkpointers (e.g., DynamoDBSaver) | AWS docs [E007, E008, E009] | Durable, serverless, scales, S3 offloading, TTL | Requires DynamoDB table with composite primary key; IAM permissions needed |
| Vector-store memory | MLM [E015] | Semantic similarity retrieval | Retrieves semantically similar but not necessarily relevant info; obscures fact relationships |
| Free-form summarization | MLM [E016] | Compresses memory | Can remove specific details/constraints/numbers; may preserve incorrect statements as verified |
| Unbounded memory growth | MLM [E017] | Simple accumulation | Irrelevant entries compete with useful ones; reduces retrieval quality; increases storage/maintenance costs |
| Trusting every write equally | MLM [E018] | Simple write model | Risk of memory poisoning — untrusted/adversarial content stored and treated as reliable |
| Shared memory across agents | MLM [E014] | Multi-agent collaboration | Concurrent updates can create conflicts |
| Stale context from cached runtime | LangChain blog [E012] | Caching for performance | Memory commits need a refresh path; otherwise system runs with stale context |

## What Remains Unverified

- The DynamoDB page was only partially read (lines 1–250 of 317); remaining content (lines 250–317) may contain additional limitations or configuration details not yet captured.
- The checkpointers page was only partially read (lines 1–235 of 828); remaining content may describe additional checkpointer implementations (e.g., PostgresSaver, SqliteSaver) and their specific trade-offs.
- The LangChain blog page was fully read (107 lines) but only lines 40–87 were cited; other sections may contain additional relevant claims.
- No independent third-party benchmarks or production case studies comparing these approaches side by side were found within the search budget.
- The MLM page was fully read (264 lines); all relevant sections were captured.

## State-Storage Approaches for LLM Agents

This overview compares state-storage (checkpoint/persistence) approaches for LLM agents, focusing on LangGraph checkpointers and related patterns. Evidence is drawn from five fetched pages: LangGraph checkpointers docs, LangGraph persistence docs, AWS DynamoDB checkpoint store docs, LangChain memory blog, and MachineLearningMastery AI agent memory stack.

## Approaches Covered

| Approach | Source | Best For |
|---|---|---|
| InMemorySaver / MemorySaver | LangGraph checkpointers docs | Experimentation only |
| SqliteSaver | LangGraph checkpointers docs | Local/development workflows |
| PostgresSaver | LangGraph checkpointers docs | Production deployments |
| MongoDBSaver | LangGraph checkpointers docs | Production deployments |
| CosmosDBSaver | LangGraph checkpointers docs | Production with Azure |
| DynamoDB checkpointer | AWS docs | Serverless production on AWS |
| Vector store memory | MLM memory stack | Semantic retrieval over past interactions |
| Summarization memory | MLM memory stack | Context compression |

## Key Facts (Pinned)

- **E002**: LangGraph checkpointers save graph state as checkpoints at each step, enabling persistence, human-in-the-loop, and fault-tolerant execution (checkpointers L49).
- **E003**: A checkpointer saves a snapshot of graph state at each super-step, organized into threads; enables human-in-the-loop workflows, time travel debugging, fault-tolerant execution, and conversational memory (checkpointers L53).
- **E004**: LangGraph's persistence layer gives agents short-term memory through checkpointers and long-term memory through stores (persistence L49).
- **E005**: Persistence lets LangGraph applications keep useful information beyond a single graph run (persistence L53).
- **E007**: LangGraph agents require persistent storage to maintain conversation state, enable human-in-the-loop workflows, support fault tolerance, and provide time-travel debugging (DynamoDB docs L22-28).
- **E008**: For production deployments, you can enable Time to Live, compression, and Amazon S3 offloading (DynamoDB docs L119).
- **E009**: The checkpoint saver requires a DynamoDB table with a composite primary key (DynamoDB docs L156).
- **E010**: Memory is durable context that an agent can retrieve across runs to guide its behavior (memory blog L47).
- **E011**: Short-term memory is context available during the current task; long-term memory persists beyond the current run (memory blog L49-51).
- **E013**: LLMs do not retain information between calls; each run works only with the text provided in that request (MLM L45).
- **E021**: Checkpointers can optionally encrypt all persisted state via EncryptedSerializer with AES key from LANGGRAPH_AES_KEY environment variable (checkpointers L385-395).
- **E028**: InMemorySaver is for experimentation; included with langgraph-checkpoint (checkpointers L340).
- **E029**: SqliteSaver is ideal for experimentation and local workflows; needs separate install (checkpointers L342).
- **E030**: PostgresSaver is ideal for production; used in LangSmith; needs separate install (checkpointers L344).
- **E031**: CosmosDBSaver is ideal for production with Azure; supports sync and async with Microsoft Entra ID auth; needs separate install (checkpointers L348).

## Limitations Comparison Side by Side

# Limitations Comparison: State-Storage Approaches

The table below compares the limitations of each state-storage approach side by side, with evidence citations.

| Approach | Key Limitations | Evidence |
|---|---|---|
| **InMemorySaver / MemorySaver** | Stores checkpoints in RAM only; when the process restarts, all checkpoints are lost. No durability across restarts. | E001 (checkpointers L102-105) |
| **Durability mode "exit"** | Persists only at graph exit; intermediate state not saved; cannot recover from system failures mid-execution. A crash before the first durable checkpoint leaves the thread indistinguishable from never invoked. | E023 (checkpointers L309), E019 (checkpointers L122-125) |
| **Durability mode "async"** | Persists asynchronously while next step executes; small risk that checkpoints are not written if the process crashes during execution. | E024 (checkpointers L311) |
| **Durability mode "sync"** | Persists synchronously before next step starts; high durability at the cost of performance overhead. | E025 (checkpointers L313) |
| **Checkpoint accumulation** | Over long conversations, checkpoints accumulate; this can increase latency and storage costs. | E006 (persistence L111-114) |
| **DeltaChannel** | Stores only incremental deltas instead of full accumulated value; requires langgraph>=1.2; currently in beta; API may change in future releases. | E026-E027 (checkpointers L330-332) |
| **PostgresSaver** | thread_id stored in column with limited length; thread_id must be under 255 characters; use UUID or hash. | E022 (persistence L96-100) |
| **Default serializer (JsonPlusSerializer)** | Uses ormsgpack and JSON; not suitable for all object types; pickle fallback available for unsupported types like Pandas dataframes. | E020 (checkpointers L371-375) |
| **DynamoDB checkpointer** | Throttling (ProvisionedThroughputExceededException → on-demand billing or increased capacity); item size exceeded if checkpoints exceed 350 KB → enable S3 offloading; credential errors require valid AWS credentials with required permissions. | E032-E034 (DynamoDB docs L283-291) |
| **Vector store memory** | Embedding everything into one vector store retrieves semantically similar but not necessarily relevant information; makes relationships between facts difficult to represent. | E015 (MLM L135-136) |
| **Summarization memory** | Free-form summarization can remove specific details, constraints, or numbers that become important later; may preserve an incorrect statement as if it were verified. | E016 (MLM L138-139) |
| **Unbounded memory growth** | No maintenance causes irrelevant entries to compete with useful ones, reducing retrieval quality while increasing storage and maintenance costs. | E017 (MLM L141-142) |
| **Memory poisoning** | Trusting every write equally creates risk of memory poisoning, where untrusted or adversarial content is stored and later treated as reliable information. | E018 (MLM L144-145) |
| **Concurrent updates** | When multiple agents read and write the same memory, concurrent updates can create conflicts. | E014 (MLM L191) |
| **Runtime cache staleness** | If runtime caches prompts, tools, or skills, memory commits need a refresh path; otherwise the system may store the right update while continuing to run with stale context. | E012 (memory blog L87) |

## Side-by-Side Summary

**In-memory approaches** (InMemorySaver) are simplest but offer zero durability — all state is lost on process restart (E001). They are suitable only for experimentation (E028).

**Database-backed checkpointers** (SqliteSaver, PostgresSaver, MongoDBSaver, CosmosDBSaver, DynamoDB) provide durability but each has operational limits: PostgresSaver restricts thread_id to under 255 characters (E022); DynamoDB imposes a 350 KB item size limit requiring S3 offloading for larger checkpoints and is subject to throttling (E032-E034); all require separate installation and infrastructure management (E029-E031).

**Durability modes** trade off performance vs. safety: "exit" is fastest but risks losing intermediate state on crash (E023); "async" has a small risk of lost checkpoints on crash (E024); "sync" guarantees every checkpoint is written before continuing but adds performance overhead (E025).

**Memory-layer approaches** (vector stores, summarization) face semantic relevance, detail loss, unbounded growth, poisoning, and concurrency conflicts (E014-E018), plus cache staleness if runtime caches are not refreshed (E012).

## What Remains Unverified

The following items were not fully verified during this research:

1. **Checkpointers page lines 416-828**: The LangGraph checkpointers document has 828 lines total; only lines 1-415 were read. Sections beyond line 415 (e.g., additional checkpointer libraries, advanced serializer options, migration guidance) were not examined. Any claims about those sections are unverified.

2. **MongoDBSaver details**: Evidence E031 references CosmosDBSaver at line 348; MongoDBSaver was mentioned at line 341 but its specific limitations were not extracted in detail.

3. **DynamoDB S3 offloading specifics**: Evidence E008 mentions S3 offloading as a production option, and E033 mentions it for checkpoints exceeding 350 KB, but the exact configuration steps, cost implications, and performance impact of S3 offloading were not detailed in the fetched page.

4. **EncryptedSerializer in production**: Evidence E021 documents that encryption via EncryptedSerializer with LANGGRAPH_AES_KEY is available, but real-world key rotation, performance overhead, and compatibility with different checkpointer backends were not covered.

5. **Cross-backend comparison under load**: No benchmarking data was gathered comparing latency, throughput, or cost across InMemorySaver, SqliteSaver, PostgresSaver, MongoDBSaver, CosmosDBSaver, and DynamoDB under concurrent agent workloads.

6. **Memory poisoning mitigations**: Evidence E018 documents the risk of memory poisoning, but specific mitigation strategies (e.g., write validation, trust scoring, human review) were not detailed in the sources.

7. **LangSmith integration details**: Evidence E030 mentions PostgresSaver is used in LangSmith, but the specifics of that integration and any LangSmith-specific limitations were not explored.
