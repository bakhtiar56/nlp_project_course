# Checkpoint troubleshooting guide

Study notes on checkpoint troubleshooting guide.

## Overview
Operators can list, inspect and delete checkpoints with the administrative command line. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Retention policies keep the last 32 checkpoints per thread and archive older ones.
Idempotent side effects allow a restarted worker to repeat the last action safely. Durable queues complement checkpoints by remembering which external requests were already sent.

## What is saved
Operators can list, inspect and delete checkpoints with the administrative command line. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
The recovery procedure compares the stored step number with the work queue before continuing. Idempotent side effects allow a restarted worker to repeat the last action safely.
A checkpoint must be written atomically: readers either see the previous version or the new one. Retention policies keep the last 8 checkpoints per thread and archive older ones.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. A checkpoint captures enough state to restart a computation without repeating completed work.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Each saved snapshot records the schema version so that old checkpoints can be migrated.

## Restore procedure
Operators can list, inspect and delete checkpoints with the administrative command line. The recovery procedure compares the stored step number with the work queue before continuing.
A checkpoint must be written atomically: readers either see the previous version or the new one. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Idempotent side effects allow a restarted worker to repeat the last action safely. A checkpoint captures enough state to restart a computation without repeating completed work.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Durable queues complement checkpoints by remembering which external requests were already sent.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. The runtime writes a checkpoint after every completed step and keys it by thread identifier.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Each saved snapshot records the schema version so that old checkpoints can be migrated.

## Consistency
The recovery procedure compares the stored step number with the work queue before continuing. Operators can list, inspect and delete checkpoints with the administrative command line.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. The runtime writes a checkpoint after every completed step and keys it by thread identifier.
Durable queues complement checkpoints by remembering which external requests were already sent. The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Each saved snapshot records the schema version so that old checkpoints can be migrated. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.

## Storage backends
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Idempotent side effects allow a restarted worker to repeat the last action safely.
The runtime writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint must be written atomically: readers either see the previous version or the new one.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.

## Operations
Durable queues complement checkpoints by remembering which external requests were already sent. A checkpoint must be written atomically: readers either see the previous version or the new one.
Retention policies keep the last 4 checkpoints per thread and archive older ones. Operators can list, inspect and delete checkpoints with the administrative command line.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. The recovery procedure compares the stored step number with the work queue before continuing.
A checkpoint captures enough state to restart a computation without repeating completed work. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Each saved snapshot records the schema version so that old checkpoints can be migrated.
The runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. The runtime writes a checkpoint after every completed step and keys it by thread identifier.

## Troubleshooting
A checkpoint captures enough state to restart a computation without repeating completed work. Idempotent side effects allow a restarted worker to repeat the last action safely.
Durable queues complement checkpoints by remembering which external requests were already sent. A checkpoint must be written atomically: readers either see the previous version or the new one.
Operators can list, inspect and delete checkpoints with the administrative command line. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. The recovery procedure compares the stored step number with the work queue before continuing.
Retention policies keep the last 64 checkpoints per thread and archive older ones. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Error ERR-CKPT-4471 means the stored checkpoint was written by a newer schema version than the running worker; upgrade the worker or run the migration tool before resuming.
