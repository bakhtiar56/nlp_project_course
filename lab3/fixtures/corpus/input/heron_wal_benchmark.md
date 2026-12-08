# WAL benchmark for Project Heron

These notes describe Heron and how it stores data on disk.

## Overview
The write path appends every mutation to the log before it is applied to the memory table. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Heron exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

## Write path
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Heron exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Known limitation (LIM-11): group commit adds up to 3 ms latency at low load because the writer waits for a batch.

## Read path
Page caches hold hot blocks; a miss costs one random read on the data device. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Heron exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The write path appends every mutation to the log before it is applied to the memory table.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Checksums are stored per block and verified on every read from disk.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. A B-tree node is split when it overflows, and the parent receives a new separator key.

## Compaction
A B-tree node is split when it overflows, and the parent receives a new separator key. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The write path appends every mutation to the log before it is applied to the memory table. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Heron exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Page caches hold hot blocks; a miss costs one random read on the data device.

## Configuration
Heron exposes counters for stalled writes, pending compaction bytes and cache hit ratio. A B-tree node is split when it overflows, and the parent receives a new separator key.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Heron keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Checksums are stored per block and verified on every read from disk. Page caches hold hot blocks; a miss costs one random read on the data device.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.

## Monitoring
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Heron keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.
Checksums are stored per block and verified on every read from disk. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. Page caches hold hot blocks; a miss costs one random read on the data device.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.

## Failure handling
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Page caches hold hot blocks; a miss costs one random read on the data device.
Checksums are stored per block and verified on every read from disk. Heron keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. A B-tree node is split when it overflows, and the parent receives a new separator key.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. The write path appends every mutation to the log before it is applied to the memory table.

## Operational notes
Page caches hold hot blocks; a miss costs one random read on the data device. Checksums are stored per block and verified on every read from disk.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
The write path appends every mutation to the log before it is applied to the memory table. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
