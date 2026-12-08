# Lecture: B-tree page layout

These notes describe the textbook engine and how it stores data on disk.

## Overview
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Page caches hold hot blocks; a miss costs one random read on the data device. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Checksums are stored per block and verified on every read from disk. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

## Write path
A B-tree node is split when it overflows, and the parent receives a new separator key. The write path appends every mutation to the log before it is applied to the memory table.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. The textbook engine keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Checksums are stored per block and verified on every read from disk.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The textbook engine exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Known limitation (LIM-05): in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree.

## Read path
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Checksums are stored per block and verified on every read from disk. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.

## Compaction
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
The write path appends every mutation to the log before it is applied to the memory table. Checksums are stored per block and verified on every read from disk.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. The textbook engine keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
A B-tree node is split when it overflows, and the parent receives a new separator key. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
The textbook engine exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

## Configuration
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
The textbook engine exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Checksums are stored per block and verified on every read from disk.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.

## Monitoring
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. The textbook engine exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.

## Failure handling
The textbook engine exposes counters for stalled writes, pending compaction bytes and cache hit ratio. The write path appends every mutation to the log before it is applied to the memory table.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Checksums are stored per block and verified on every read from disk.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. A B-tree node is split when it overflows, and the parent receives a new separator key.

## Operational notes
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Page caches hold hot blocks; a miss costs one random read on the data device.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. The write path appends every mutation to the log before it is applied to the memory table.
One drawback worth noting is that sequential inserts of random UUID keys fragment the leaf pages and inflate the tree by about forty percent.
