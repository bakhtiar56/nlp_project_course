# Two-phase commit pitfalls

Study notes on two-phase commit pitfalls.

## Model
Idempotency keys let a server recognise a retried request and return the original result. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
The coordinator retries failed RPCs with exponential backoff and jitter. A replicated log is agreed on by a majority of nodes before an entry is considered committed.
Quorum reads and writes guarantee overlap when R + W is greater than N. Two-phase commit blocks if the coordinator fails after the prepare phase.
Network partitions can leave a minority side that is unable to make progress. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Vector clocks detect concurrent updates that need to be reconciled. Membership changes are applied in two phases to avoid two disjoint majorities.

## Replication
Quorum reads and writes guarantee overlap when R + W is greater than N. Heartbeats from the leader reset the election timers on the followers.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Network partitions can leave a minority side that is unable to make progress. Membership changes are applied in two phases to avoid two disjoint majorities.

## Elections
Vector clocks detect concurrent updates that need to be reconciled. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Membership changes are applied in two phases to avoid two disjoint majorities.
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Heartbeats from the leader reset the election timers on the followers.
Two-phase commit blocks if the coordinator fails after the prepare phase. Quorum reads and writes guarantee overlap when R + W is greater than N.
Log compaction replaces a prefix of the log with a snapshot of the state machine. The coordinator retries failed RPCs with exponential backoff and jitter.
Idempotency keys let a server recognise a retried request and return the original result. Network partitions can leave a minority side that is unable to make progress.

## Partitions
Idempotency keys let a server recognise a retried request and return the original result. The coordinator retries failed RPCs with exponential backoff and jitter.
Network partitions can leave a minority side that is unable to make progress. Membership changes are applied in two phases to avoid two disjoint majorities.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. Quorum reads and writes guarantee overlap when R + W is greater than N.
Hinted handoff stores writes for an unavailable replica and replays them when it returns. Log compaction replaces a prefix of the log with a snapshot of the state machine.
Linearizable reads must either go through the leader or use a lease that bounds clock drift. Heartbeats from the leader reset the election timers on the followers.

## Client semantics
Heartbeats from the leader reset the election timers on the followers. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
Log compaction replaces a prefix of the log with a snapshot of the state machine. Two-phase commit blocks if the coordinator fails after the prepare phase.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. The coordinator retries failed RPCs with exponential backoff and jitter.

## Operations
Two-phase commit blocks if the coordinator fails after the prepare phase. Idempotency keys let a server recognise a retried request and return the original result.
Membership changes are applied in two phases to avoid two disjoint majorities. Hinted handoff stores writes for an unavailable replica and replays them when it returns.
A replicated log is agreed on by a majority of nodes before an entry is considered committed. The coordinator retries failed RPCs with exponential backoff and jitter.
Heartbeats from the leader reset the election timers on the followers. Quorum reads and writes guarantee overlap when R + W is greater than N.
Vector clocks detect concurrent updates that need to be reconciled. Network partitions can leave a minority side that is unable to make progress.
