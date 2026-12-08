# Osprey columnar file format

These notes describe Osprey and how it stores data on disk.

## Overview
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
The write path appends every mutation to the log before it is applied to the memory table. Checksums are stored per block and verified on every read from disk.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Osprey keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
A B-tree node is split when it overflows, and the parent receives a new separator key. Page caches hold hot blocks; a miss costs one random read on the data device.

## Write path
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Checksums are stored per block and verified on every read from disk. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Page caches hold hot blocks; a miss costs one random read on the data device. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. The write path appends every mutation to the log before it is applied to the memory table.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. A B-tree node is split when it overflows, and the parent receives a new separator key.

## Read path
Osprey keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Page caches hold hot blocks; a miss costs one random read on the data device.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Known limitation (LIM-08): Osprey files cannot be appended to; every batch produces a new file.

## Compaction
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. The write path appends every mutation to the log before it is applied to the memory table.
Page caches hold hot blocks; a miss costs one random read on the data device. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Osprey keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

## Configuration
Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The write path appends every mutation to the log before it is applied to the memory table. Page caches hold hot blocks; a miss costs one random read on the data device.
Known limitation (LIM-09): dictionary encoding is disabled for columns with more than 65,536 distinct values.

## Monitoring
Write amplification measures how many times a byte is rewritten between the first flush and the last level. A B-tree node is split when it overflows, and the parent receives a new separator key.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Page caches hold hot blocks; a miss costs one random read on the data device.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

## Failure handling
Checksums are stored per block and verified on every read from disk. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Page caches hold hot blocks; a miss costs one random read on the data device. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.

## Operational notes
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Checksums are stored per block and verified on every read from disk. Page caches hold hot blocks; a miss costs one random read on the data device.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
The write path appends every mutation to the log before it is applied to the memory table. Osprey exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
