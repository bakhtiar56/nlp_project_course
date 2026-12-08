# Marlin Log Store design

These notes describe Marlin and how it stores data on disk.

## Overview
The write path appends every mutation to the log before it is applied to the memory table. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Marlin exposes counters for stalled writes, pending compaction bytes and cache hit ratio. A B-tree node is split when it overflows, and the parent receives a new separator key.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Page caches hold hot blocks; a miss costs one random read on the data device.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.

## Write path
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Page caches hold hot blocks; a miss costs one random read on the data device. The write path appends every mutation to the log before it is applied to the memory table.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
The journal is flushed to stable media before a write is acknowledged, so acknowledged writes survive a sudden loss of power.
The fsync cadence is controlled by `wal.fsync_interval_ms = 250`; lower values reduce the window of unflushed group commits.

## Read path
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Marlin exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.

## Compaction
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
A B-tree node is split when it overflows, and the parent receives a new separator key. Checksums are stored per block and verified on every read from disk.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Page caches hold hot blocks; a miss costs one random read on the data device.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. The write path appends every mutation to the log before it is applied to the memory table.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.

## Configuration
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Marlin keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
A B-tree node is split when it overflows, and the parent receives a new separator key. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.

## Monitoring
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Marlin exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Marlin keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.

## Failure handling
Checksums are stored per block and verified on every read from disk. A B-tree node is split when it overflows, and the parent receives a new separator key.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Marlin keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Known limitation (LIM-03): Marlin cannot recover a segment whose header checksum is corrupted; the segment must be restored from a replica.

## Operational notes
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The write path appends every mutation to the log before it is applied to the memory table.
Marlin keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 8 MB. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Page caches hold hot blocks; a miss costs one random read on the data device.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Known limitation (LIM-04): segment files larger than 2 GiB are rejected on 32-bit builds.
