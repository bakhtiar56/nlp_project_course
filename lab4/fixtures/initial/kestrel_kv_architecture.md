# Kestrel KV: architecture notes

These notes describe Kestrel KV and how it stores data on disk.

## Overview
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The write path appends every mutation to the log before it is applied to the memory table.

## Write path
The write path appends every mutation to the log before it is applied to the memory table. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.

## Read path
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Page caches hold hot blocks; a miss costs one random read on the data device. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.
Known limitation (LIM-02): range scans over more than 10,000 keys cannot use the bloom filters and fall back to full file iteration.

## Compaction
The write path appends every mutation to the log before it is applied to the memory table. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Page caches hold hot blocks; a miss costs one random read on the data device. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
A B-tree node is split when it overflows, and the parent receives a new separator key. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Known limitation (LIM-01): Kestrel KV uses size-tiered compaction, so a full compaction temporarily needs up to twice the live data size in free disk space.
Kestrel KV relies on size-tiered compaction for all column families.

## Configuration
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.

## Monitoring
A B-tree node is split when it overflows, and the parent receives a new separator key. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.

## Failure handling
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Page caches hold hot blocks; a miss costs one random read on the data device.

## Operational notes
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Page caches hold hot blocks; a miss costs one random read on the data device.
The write path appends every mutation to the log before it is applied to the memory table. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
A B-tree node is split when it overflows, and the parent receives a new separator key. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Checksums are stored per block and verified on every read from disk. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
