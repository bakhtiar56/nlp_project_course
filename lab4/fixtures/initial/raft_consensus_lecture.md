# Lecture: Raft consensus

Study notes on raft consensus.

## Model
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Two-phase commit blocks if the coordinator fails after the prepare phase.
Quorum reads and writes guarantee overlap when R + W is greater than N. Membership changes are applied in two phases to avoid two disjoint majorities.
Heartbeats from the leader reset the election timers on the followers. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
Log compaction replaces a prefix of the log with a snapshot of the state machine. Vector clocks detect concurrent updates that need to be reconciled.
Idempotency keys let a server recognise a retried request and return the original result. A replicated log is agreed on by a majority of nodes before an entry is considered committed.

## Replication
Vector clocks detect concurrent updates that need to be reconciled. Membership changes are applied in two phases to avoid two disjoint majorities.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Raft retries failed RPCs with exponential backoff and jitter.
Idempotency keys let a server recognise a retried request and return the original result. Two-phase commit blocks if the coordinator fails after the prepare phase.
Quorum reads and writes guarantee overlap when R + W is greater than N. Network partitions can leave a minority side that is unable to make progress.

## Elections
Network partitions can leave a minority side that is unable to make progress. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Raft retries failed RPCs with exponential backoff and jitter. Quorum reads and writes guarantee overlap when R + W is greater than N.
Hinted handoff stores writes for an unavailable replica and replays them when it returns. Linearizable reads must either go through the leader or use a lease that bounds clock drift.
Membership changes are applied in two phases to avoid two disjoint majorities. Idempotency keys let a server recognise a retried request and return the original result.
Heartbeats from the leader reset the election timers on the followers. Two-phase commit blocks if the coordinator fails after the prepare phase.
When the current leader disappears, the remaining followers stop hearing from it and pick a successor within roughly two heartbeat intervals, so the cluster keeps serving requests.

## Partitions
Idempotency keys let a server recognise a retried request and return the original result. Raft retries failed RPCs with exponential backoff and jitter.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Network partitions can leave a minority side that is unable to make progress. Heartbeats from the leader reset the election timers on the followers.
Quorum reads and writes guarantee overlap when R + W is greater than N. Two-phase commit blocks if the coordinator fails after the prepare phase.
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Hinted handoff stores writes for an unavailable replica and replays them when it returns.

## Client semantics
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Linearizable reads must either go through the leader or use a lease that bounds clock drift.
Two-phase commit blocks if the coordinator fails after the prepare phase. Idempotency keys let a server recognise a retried request and return the original result.
Vector clocks detect concurrent updates that need to be reconciled. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Heartbeats from the leader reset the election timers on the followers. Membership changes are applied in two phases to avoid two disjoint majorities.

## Operations
Heartbeats from the leader reset the election timers on the followers. Network partitions can leave a minority side that is unable to make progress.
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Two-phase commit blocks if the coordinator fails after the prepare phase. A replicated log is agreed on by a majority of nodes before an entry is considered committed.
