# Distributed snapshots (Chandy-Lamport)

Study notes on distributed snapshots (chandy-lamport).

## Overview
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. The recovery procedure compares the stored step number with the work queue before continuing.
A checkpoint must be written atomically: readers either see the previous version or the new one. A checkpoint captures enough state to restart a computation without repeating completed work.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Durable queues complement checkpoints by remembering which external requests were already sent.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Operators can list, inspect and delete checkpoints with the administrative command line. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.

## What is saved
The snapshot algorithm stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Idempotent side effects allow a restarted worker to repeat the last action safely.
The snapshot algorithm writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint captures enough state to restart a computation without repeating completed work.
Each saved snapshot records the schema version so that old checkpoints can be migrated. Durable queues complement checkpoints by remembering which external requests were already sent.
A checkpoint must be written atomically: readers either see the previous version or the new one. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
The recovery procedure compares the stored step number with the work queue before continuing. Operators can list, inspect and delete checkpoints with the administrative command line.

## Restore procedure
The recovery procedure compares the stored step number with the work queue before continuing. Each saved snapshot records the schema version so that old checkpoints can be migrated.
The snapshot algorithm stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
Retention policies keep the last 32 checkpoints per thread and archive older ones. A checkpoint captures enough state to restart a computation without repeating completed work.
A checkpoint must be written atomically: readers either see the previous version or the new one. Durable queues complement checkpoints by remembering which external requests were already sent.
Idempotent side effects allow a restarted worker to repeat the last action safely. Operators can list, inspect and delete checkpoints with the administrative command line.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.

## Consistency
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Operators can list, inspect and delete checkpoints with the administrative command line.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
The snapshot algorithm writes a checkpoint after every completed step and keys it by thread identifier. Durable queues complement checkpoints by remembering which external requests were already sent.
Markers sent on every channel guarantee a consistent cut without stopping the system.

## Storage backends
A checkpoint captures enough state to restart a computation without repeating completed work. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Each saved snapshot records the schema version so that old checkpoints can be migrated. The recovery procedure compares the stored step number with the work queue before continuing.
A checkpoint must be written atomically: readers either see the previous version or the new one. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Retention policies keep the last 8 checkpoints per thread and archive older ones.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Durable queues complement checkpoints by remembering which external requests were already sent.
Idempotent side effects allow a restarted worker to repeat the last action safely. The snapshot algorithm writes a checkpoint after every completed step and keys it by thread identifier.

## Operations
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. A checkpoint must be written atomically: readers either see the previous version or the new one.
Each saved snapshot records the schema version so that old checkpoints can be migrated. Retention policies keep the last 8 checkpoints per thread and archive older ones.
The snapshot algorithm writes a checkpoint after every completed step and keys it by thread identifier. The recovery procedure compares the stored step number with the work queue before continuing.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Durable queues complement checkpoints by remembering which external requests were already sent.
The snapshot algorithm stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. A checkpoint captures enough state to restart a computation without repeating completed work.

## Troubleshooting
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Operators can list, inspect and delete checkpoints with the administrative command line.
A checkpoint must be written atomically: readers either see the previous version or the new one. The recovery procedure compares the stored step number with the work queue before continuing.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. The snapshot algorithm writes a checkpoint after every completed step and keys it by thread identifier.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. A checkpoint captures enough state to restart a computation without repeating completed work.
