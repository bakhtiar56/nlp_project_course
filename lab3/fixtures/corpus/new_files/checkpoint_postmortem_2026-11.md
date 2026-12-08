# Postmortem: checkpoint restore failure (November 2026)

Study notes on checkpoint restore failure (november 2026).

## Overview
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Durable queues complement checkpoints by remembering which external requests were already sent. The recovery procedure compares the stored step number with the work queue before continuing.
Operators can list, inspect and delete checkpoints with the administrative command line. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
Retention policies keep the last 8 checkpoints per thread and archive older ones. A checkpoint captures enough state to restart a computation without repeating completed work.
The runtime writes a checkpoint after every completed step and keys it by thread identifier. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Idempotent side effects allow a restarted worker to repeat the last action safely. A checkpoint must be written atomically: readers either see the previous version or the new one.

## What is saved
Durable queues complement checkpoints by remembering which external requests were already sent. The runtime writes a checkpoint after every completed step and keys it by thread identifier.
Each saved snapshot records the schema version so that old checkpoints can be migrated. The recovery procedure compares the stored step number with the work queue before continuing.
Operators can list, inspect and delete checkpoints with the administrative command line. A checkpoint captures enough state to restart a computation without repeating completed work.

## Restore procedure
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. The recovery procedure compares the stored step number with the work queue before continuing.
Durable queues complement checkpoints by remembering which external requests were already sent. A checkpoint captures enough state to restart a computation without repeating completed work.
Operators can list, inspect and delete checkpoints with the administrative command line. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Idempotent side effects allow a restarted worker to repeat the last action safely. Retention policies keep the last 4 checkpoints per thread and archive older ones.
The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. The runtime writes a checkpoint after every completed step and keys it by thread identifier.

## Consistency
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Retention policies keep the last 16 checkpoints per thread and archive older ones.
The runtime writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint must be written atomically: readers either see the previous version or the new one.
Each saved snapshot records the schema version so that old checkpoints can be migrated. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Idempotent side effects allow a restarted worker to repeat the last action safely. Durable queues complement checkpoints by remembering which external requests were already sent.
A checkpoint captures enough state to restart a computation without repeating completed work. The recovery procedure compares the stored step number with the work queue before continuing.

## Storage backends
Retention policies keep the last 32 checkpoints per thread and archive older ones. Idempotent side effects allow a restarted worker to repeat the last action safely.
Each saved snapshot records the schema version so that old checkpoints can be migrated. Durable queues complement checkpoints by remembering which external requests were already sent.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. A checkpoint captures enough state to restart a computation without repeating completed work.
Operators can list, inspect and delete checkpoints with the administrative command line. The runtime writes a checkpoint after every completed step and keys it by thread identifier.
A checkpoint must be written atomically: readers either see the previous version or the new one. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.

## Operations
Idempotent side effects allow a restarted worker to repeat the last action safely. A checkpoint captures enough state to restart a computation without repeating completed work.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Durable queues complement checkpoints by remembering which external requests were already sent. Retention policies keep the last 32 checkpoints per thread and archive older ones.

## Troubleshooting
A checkpoint must be written atomically: readers either see the previous version or the new one. Retention policies keep the last 8 checkpoints per thread and archive older ones.
Operators can list, inspect and delete checkpoints with the administrative command line. The runtime writes a checkpoint after every completed step and keys it by thread identifier.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. A checkpoint captures enough state to restart a computation without repeating completed work.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Durable queues complement checkpoints by remembering which external requests were already sent.
The recovery procedure compares the stored step number with the work queue before continuing. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
The outage was caused by ERR-CKPT-5120, a checkpoint whose parent pointer referenced a pruned snapshot; restores now verify the parent chain before loading.
