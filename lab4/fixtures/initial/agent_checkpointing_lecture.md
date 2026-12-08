# Lecture: checkpointing long-running agents

Study notes on checkpointing long-running agents.

## Overview
Each saved snapshot records the schema version so that old checkpoints can be migrated. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
The recovery procedure compares the stored step number with the work queue before continuing. A checkpoint captures enough state to restart a computation without repeating completed work.
Operators can list, inspect and delete checkpoints with the administrative command line. The agent runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
The agent runtime writes a checkpoint after every completed step and keys it by thread identifier. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.

## What is saved
Operators can list, inspect and delete checkpoints with the administrative command line. A checkpoint captures enough state to restart a computation without repeating completed work.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Retention policies keep the last 4 checkpoints per thread and archive older ones.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Idempotent side effects allow a restarted worker to repeat the last action safely.

## Restore procedure
Idempotent side effects allow a restarted worker to repeat the last action safely. A checkpoint must be written atomically: readers either see the previous version or the new one.
The agent runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Retention policies keep the last 4 checkpoints per thread and archive older ones. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
A checkpoint captures enough state to restart a computation without repeating completed work. Each saved snapshot records the schema version so that old checkpoints can be migrated.
When a resumed agent finds a tool call without a result, it should mark the call as interrupted and re-check external state.

## Consistency
Operators can list, inspect and delete checkpoints with the administrative command line. A checkpoint must be written atomically: readers either see the previous version or the new one.
Retention policies keep the last 16 checkpoints per thread and archive older ones. A checkpoint captures enough state to restart a computation without repeating completed work.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Idempotent side effects allow a restarted worker to repeat the last action safely.
The agent runtime writes a checkpoint after every completed step and keys it by thread identifier. The agent runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.

## Storage backends
Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving. Idempotent side effects allow a restarted worker to repeat the last action safely.
Operators can list, inspect and delete checkpoints with the administrative command line. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
The agent runtime writes a checkpoint after every completed step and keys it by thread identifier. The agent runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
A checkpoint captures enough state to restart a computation without repeating completed work. Retention policies keep the last 64 checkpoints per thread and archive older ones.
Durable queues complement checkpoints by remembering which external requests were already sent. The recovery procedure compares the stored step number with the work queue before continuing.

## Operations
A checkpoint must be written atomically: readers either see the previous version or the new one. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. The recovery procedure compares the stored step number with the work queue before continuing.
Idempotent side effects allow a restarted worker to repeat the last action safely. Durable queues complement checkpoints by remembering which external requests were already sent.
Retention policies keep the last 64 checkpoints per thread and archive older ones. The agent runtime writes a checkpoint after every completed step and keys it by thread identifier.
Operators can list, inspect and delete checkpoints with the administrative command line. A checkpoint captures enough state to restart a computation without repeating completed work.

## Troubleshooting
The agent runtime writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint captures enough state to restart a computation without repeating completed work.
A checkpoint must be written atomically: readers either see the previous version or the new one. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Operators can list, inspect and delete checkpoints with the administrative command line. Retention policies keep the last 64 checkpoints per thread and archive older ones.
The agent runtime stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Idempotent side effects allow a restarted worker to repeat the last action safely. The recovery procedure compares the stored step number with the work queue before continuing.
