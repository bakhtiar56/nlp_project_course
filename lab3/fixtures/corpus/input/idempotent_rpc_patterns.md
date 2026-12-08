# Idempotent RPC patterns

Study notes on idempotent rpc patterns.

## Model
Membership changes are applied in two phases to avoid two disjoint majorities. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Idempotency keys let a server recognise a retried request and return the original result. A replicated log is agreed on by a majority of nodes before an entry is considered committed.
Quorum reads and writes guarantee overlap when R + W is greater than N. Two-phase commit blocks if the coordinator fails after the prepare phase.
Network partitions can leave a minority side that is unable to make progress. Heartbeats from the leader reset the election timers on the followers.

## Replication
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Membership changes are applied in two phases to avoid two disjoint majorities.
Vector clocks detect concurrent updates that need to be reconciled. Quorum reads and writes guarantee overlap when R + W is greater than N.
Idempotency keys let a server recognise a retried request and return the original result. Network partitions can leave a minority side that is unable to make progress.

## Elections
Two-phase commit blocks if the coordinator fails after the prepare phase. A replicated log is agreed on by a majority of nodes before an entry is considered committed.
Quorum reads and writes guarantee overlap when R + W is greater than N. Network partitions can leave a minority side that is unable to make progress.
Log compaction replaces a prefix of the log with a snapshot of the state machine. The gateway retries failed RPCs with exponential backoff and jitter.

## Partitions
Heartbeats from the leader reset the election timers on the followers. Linearizable reads must either go through the leader or use a lease that bounds clock drift.
Vector clocks detect concurrent updates that need to be reconciled. Membership changes are applied in two phases to avoid two disjoint majorities.
Hinted handoff stores writes for an unavailable replica and replays them when it returns. Idempotency keys let a server recognise a retried request and return the original result.
Log compaction replaces a prefix of the log with a snapshot of the state machine. The gateway retries failed RPCs with exponential backoff and jitter.

## Client semantics
Membership changes are applied in two phases to avoid two disjoint majorities. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Vector clocks detect concurrent updates that need to be reconciled. Two-phase commit blocks if the coordinator fails after the prepare phase.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Linearizable reads must either go through the leader or use a lease that bounds clock drift.
Quorum reads and writes guarantee overlap when R + W is greater than N. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
Idempotency keys let a server recognise a retried request and return the original result. Network partitions can leave a minority side that is unable to make progress.
The gateway retries failed RPCs with exponential backoff and jitter. Heartbeats from the leader reset the election timers on the followers.

## Operations
Log compaction replaces a prefix of the log with a snapshot of the state machine. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
Vector clocks detect concurrent updates that need to be reconciled. Heartbeats from the leader reset the election timers on the followers.
Membership changes are applied in two phases to avoid two disjoint majorities. Two-phase commit blocks if the coordinator fails after the prepare phase.
Network partitions can leave a minority side that is unable to make progress. Linearizable reads must either go through the leader or use a lease that bounds clock drift.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Idempotency keys let a server recognise a retried request and return the original result.
Quorum reads and writes guarantee overlap when R + W is greater than N. The gateway retries failed RPCs with exponential backoff and jitter.
