# Tern snapshot library

Study notes on tern snapshot library.

## Overview
A checkpoint captures enough state to restart a computation without repeating completed work. Retention policies keep the last 64 checkpoints per thread and archive older ones.
Idempotent side effects allow a restarted worker to repeat the last action safely. Durable queues complement checkpoints by remembering which external requests were already sent.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Tern stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.

## What is saved
Tern stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Operators can list, inspect and delete checkpoints with the administrative command line.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. A checkpoint captures enough state to restart a computation without repeating completed work.
The recovery procedure compares the stored step number with the work queue before continuing. Idempotent side effects allow a restarted worker to repeat the last action safely.

## Restore procedure
A checkpoint captures enough state to restart a computation without repeating completed work. Operators can list, inspect and delete checkpoints with the administrative command line.
A checkpoint must be written atomically: readers either see the previous version or the new one. Idempotent side effects allow a restarted worker to repeat the last action safely.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Tern stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Tern writes a checkpoint after every completed step and keys it by thread identifier. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.

## Consistency
Operators can list, inspect and delete checkpoints with the administrative command line. The recovery procedure compares the stored step number with the work queue before continuing.
Durable queues complement checkpoints by remembering which external requests were already sent. Retention policies keep the last 8 checkpoints per thread and archive older ones.
Tern writes a checkpoint after every completed step and keys it by thread identifier. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Tern snapshots are taken only at step boundaries; if a worker crashes in the middle of a step, the partial step is lost and must be recomputed.

## Storage backends
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Operators can list, inspect and delete checkpoints with the administrative command line. A checkpoint captures enough state to restart a computation without repeating completed work.
Tern writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint must be written atomically: readers either see the previous version or the new one.

## Operations
Each saved snapshot records the schema version so that old checkpoints can be migrated. Retention policies keep the last 8 checkpoints per thread and archive older ones.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Tern writes a checkpoint after every completed step and keys it by thread identifier.
Durable queues complement checkpoints by remembering which external requests were already sent. A checkpoint must be written atomically: readers either see the previous version or the new one.
The recovery procedure compares the stored step number with the work queue before continuing. Idempotent side effects allow a restarted worker to repeat the last action safely.

## Troubleshooting
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Idempotent side effects allow a restarted worker to repeat the last action safely.
Tern writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint captures enough state to restart a computation without repeating completed work.
Each saved snapshot records the schema version so that old checkpoints can be migrated. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
A checkpoint must be written atomically: readers either see the previous version or the new one. Durable queues complement checkpoints by remembering which external requests were already sent.
