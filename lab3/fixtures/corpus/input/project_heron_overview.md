# Project Heron overview

Study notes on project heron overview.

## Overview
Operators can list, inspect and delete checkpoints with the administrative command line. Durable queues complement checkpoints by remembering which external requests were already sent.
Idempotent side effects allow a restarted worker to repeat the last action safely. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. The recovery procedure compares the stored step number with the work queue before continuing.
Heron writes a checkpoint after every completed step and keys it by thread identifier. A checkpoint must be written atomically: readers either see the previous version or the new one.
Project Heron is a document-processing agent platform.
Project Heron persists agent state with the Tern snapshot library and stores its write-ahead log in Marlin.

## What is saved
A checkpoint must be written atomically: readers either see the previous version or the new one. A checkpoint captures enough state to restart a computation without repeating completed work.
Heron writes a checkpoint after every completed step and keys it by thread identifier. Idempotent side effects allow a restarted worker to repeat the last action safely.
The recovery procedure compares the stored step number with the work queue before continuing. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Durable queues complement checkpoints by remembering which external requests were already sent.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.

## Restore procedure
A checkpoint must be written atomically: readers either see the previous version or the new one. A checkpoint captures enough state to restart a computation without repeating completed work.
Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. Retention policies keep the last 16 checkpoints per thread and archive older ones.
Operators can list, inspect and delete checkpoints with the administrative command line. Idempotent side effects allow a restarted worker to repeat the last action safely.

## Consistency
A checkpoint captures enough state to restart a computation without repeating completed work. A checkpoint must be written atomically: readers either see the previous version or the new one.
Retention policies keep the last 64 checkpoints per thread and archive older ones. Durable queues complement checkpoints by remembering which external requests were already sent.
Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Heron writes a checkpoint after every completed step and keys it by thread identifier.
Operators can list, inspect and delete checkpoints with the administrative command line. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.

## Storage backends
Restoring a checkpoint replays the saved message history and reattaches pending tool calls. A checkpoint captures enough state to restart a computation without repeating completed work.
Incremental checkpoints store only the delta since the previous snapshot, which keeps them small. A checkpoint must be written atomically: readers either see the previous version or the new one.
Durable queues complement checkpoints by remembering which external requests were already sent. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
The recovery procedure compares the stored step number with the work queue before continuing. Retention policies keep the last 4 checkpoints per thread and archive older ones.
Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. Checkpoint frequency is a trade-off between lost work after a crash and the overhead of saving.

## Operations
Idempotent side effects allow a restarted worker to repeat the last action safely. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
A checkpoint captures enough state to restart a computation without repeating completed work. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.
Operators can list, inspect and delete checkpoints with the administrative command line. Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts.
Heron writes a checkpoint after every completed step and keys it by thread identifier. Restoring a checkpoint replays the saved message history and reattaches pending tool calls.
Retention policies keep the last 64 checkpoints per thread and archive older ones. Each saved snapshot records the schema version so that old checkpoints can be migrated.
Durable queues complement checkpoints by remembering which external requests were already sent. The recovery procedure compares the stored step number with the work queue before continuing.

## Troubleshooting
Durable queues complement checkpoints by remembering which external requests were already sent. Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.
Heron writes a checkpoint after every completed step and keys it by thread identifier. Retention policies keep the last 16 checkpoints per thread and archive older ones.
Heron stores checkpoints in SQLite by default and can switch to a networked database for multiple hosts. A checkpoint captures enough state to restart a computation without repeating completed work.
