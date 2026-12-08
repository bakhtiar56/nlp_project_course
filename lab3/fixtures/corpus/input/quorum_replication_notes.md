# Quorum replication notes

Study notes on quorum replication notes.

## Model
Two-phase commit blocks if the coordinator fails after the prepare phase. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
The store retries failed RPCs with exponential backoff and jitter. Heartbeats from the leader reset the election timers on the followers.
Log compaction replaces a prefix of the log with a snapshot of the state machine. Membership changes are applied in two phases to avoid two disjoint majorities.
Vector clocks detect concurrent updates that need to be reconciled. Idempotency keys let a server recognise a retried request and return the original result.
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Quorum reads and writes guarantee overlap when R + W is greater than N.

## Replication
Membership changes are applied in two phases to avoid two disjoint majorities. Two-phase commit blocks if the coordinator fails after the prepare phase.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Idempotency keys let a server recognise a retried request and return the original result.
Network partitions can leave a minority side that is unable to make progress. Heartbeats from the leader reset the election timers on the followers.

## Elections
Two-phase commit blocks if the coordinator fails after the prepare phase. Network partitions can leave a minority side that is unable to make progress.
Quorum reads and writes guarantee overlap when R + W is greater than N. Membership changes are applied in two phases to avoid two disjoint majorities.
Vector clocks detect concurrent updates that need to be reconciled. Idempotency keys let a server recognise a retried request and return the original result.
The store retries failed RPCs with exponential backoff and jitter. Log compaction replaces a prefix of the log with a snapshot of the state machine.

## Partitions
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Two-phase commit blocks if the coordinator fails after the prepare phase.
Hinted handoff stores writes for an unavailable replica and replays them when it returns. The store retries failed RPCs with exponential backoff and jitter.
Heartbeats from the leader reset the election timers on the followers. Network partitions can leave a minority side that is unable to make progress.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Membership changes are applied in two phases to avoid two disjoint majorities.
Idempotency keys let a server recognise a retried request and return the original result. Log compaction replaces a prefix of the log with a snapshot of the state machine.

## Client semantics
Hinted handoff stores writes for an unavailable replica and replays them when it returns. Vector clocks detect concurrent updates that need to be reconciled.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Two-phase commit blocks if the coordinator fails after the prepare phase.
Heartbeats from the leader reset the election timers on the followers. Quorum reads and writes guarantee overlap when R + W is greater than N.
Network partitions can leave a minority side that is unable to make progress. Membership changes are applied in two phases to avoid two disjoint majorities.

## Operations
Idempotency keys let a server recognise a retried request and return the original result. Network partitions can leave a minority side that is unable to make progress.
Heartbeats from the leader reset the election timers on the followers. Vector clocks detect concurrent updates that need to be reconciled.
Quorum reads and writes guarantee overlap when R + W is greater than N. Log compaction replaces a prefix of the log with a snapshot of the state machine.
