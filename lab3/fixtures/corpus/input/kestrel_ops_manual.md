# Kestrel KV Operations Manual

This manual covers installation, configuration, monitoring and recovery of Kestrel KV clusters.

<!-- page: 1 -->
## Chapter 1: Installation

### Installation 1
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Page caches hold hot blocks; a miss costs one random read on the data device. The write path appends every mutation to the log before it is applied to the memory table.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. The write path appends every mutation to the log before it is applied to the memory table.

<!-- page: 2 -->
### Installation 2
Write amplification measures how many times a byte is rewritten between the first flush and the last level. The write path appends every mutation to the log before it is applied to the memory table.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Page caches hold hot blocks; a miss costs one random read on the data device. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.

<!-- page: 3 -->
### Installation 3
A B-tree node is split when it overflows, and the parent receives a new separator key. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Page caches hold hot blocks; a miss costs one random read on the data device. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB.

<!-- page: 4 -->
### Installation 4
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.
Checksums are stored per block and verified on every read from disk. A B-tree node is split when it overflows, and the parent receives a new separator key.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The write path appends every mutation to the log before it is applied to the memory table.

<!-- page: 5 -->
### Installation 5
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 6 -->
### Installation 6
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Checksums are stored per block and verified on every read from disk.
Page caches hold hot blocks; a miss costs one random read on the data device. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 7 -->
### Installation 7
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Checksums are stored per block and verified on every read from disk. The write path appends every mutation to the log before it is applied to the memory table.
Known limitation (LIM-12): the compaction scheduler ignores per-tenant quotas.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 8 -->
### Installation 8
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Checksums are stored per block and verified on every read from disk. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The write path appends every mutation to the log before it is applied to the memory table.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.

<!-- page: 9 -->
## Chapter 2: Configuration

### Configuration 1
A B-tree node is split when it overflows, and the parent receives a new separator key. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
A B-tree node is split when it overflows, and the parent receives a new separator key. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 10 -->
### Configuration 2
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 8 MB. Checksums are stored per block and verified on every read from disk.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
The write path appends every mutation to the log before it is applied to the memory table. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.

<!-- page: 11 -->
### Configuration 3
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Checksums are stored per block and verified on every read from disk. Page caches hold hot blocks; a miss costs one random read on the data device.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB.
The write path appends every mutation to the log before it is applied to the memory table. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 12 -->
### Configuration 4
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
The write path appends every mutation to the log before it is applied to the memory table. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 13 -->
### Configuration 5
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. A B-tree node is split when it overflows, and the parent receives a new separator key.
Checksums are stored per block and verified on every read from disk. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. The write path appends every mutation to the log before it is applied to the memory table.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 14 -->
### Configuration 6
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Checksums are stored per block and verified on every read from disk.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 15 -->
### Configuration 7
Page caches hold hot blocks; a miss costs one random read on the data device. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB.
Page caches hold hot blocks; a miss costs one random read on the data device. Checksums are stored per block and verified on every read from disk.

<!-- page: 16 -->
### Configuration 8
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Page caches hold hot blocks; a miss costs one random read on the data device. The write path appends every mutation to the log before it is applied to the memory table.
Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 17 -->
## Chapter 3: Storage layout

### Storage layout 1
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. A B-tree node is split when it overflows, and the parent receives a new separator key.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Page caches hold hot blocks; a miss costs one random read on the data device. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 18 -->
### Storage layout 2
Checksums are stored per block and verified on every read from disk. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 19 -->
### Storage layout 3
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Checksums are stored per block and verified on every read from disk.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 20 -->
### Storage layout 4
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The write path appends every mutation to the log before it is applied to the memory table.
The write path appends every mutation to the log before it is applied to the memory table. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 21 -->
### Storage layout 5
Page caches hold hot blocks; a miss costs one random read on the data device. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. The write path appends every mutation to the log before it is applied to the memory table.
Checksums are stored per block and verified on every read from disk. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.

<!-- page: 22 -->
### Storage layout 6
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. The write path appends every mutation to the log before it is applied to the memory table.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Page caches hold hot blocks; a miss costs one random read on the data device. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 23 -->
### Storage layout 7
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Checksums are stored per block and verified on every read from disk.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Known limitation (LIM-13): online schema changes are not supported for tables with secondary indexes.
Checksums are stored per block and verified on every read from disk. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 24 -->
### Storage layout 8
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.
The write path appends every mutation to the log before it is applied to the memory table. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.

<!-- page: 25 -->
## Chapter 4: Compaction

### Compaction 1
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Page caches hold hot blocks; a miss costs one random read on the data device. The write path appends every mutation to the log before it is applied to the memory table.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
A B-tree node is split when it overflows, and the parent receives a new separator key. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 8 MB. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.

<!-- page: 26 -->
### Compaction 2
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB.
A B-tree node is split when it overflows, and the parent receives a new separator key. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Page caches hold hot blocks; a miss costs one random read on the data device. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB.

<!-- page: 27 -->
### Compaction 3
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 28 -->
### Compaction 4
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. The write path appends every mutation to the log before it is applied to the memory table.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. A B-tree node is split when it overflows, and the parent receives a new separator key.

<!-- page: 29 -->
### Compaction 5
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
The write path appends every mutation to the log before it is applied to the memory table. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Page caches hold hot blocks; a miss costs one random read on the data device.
The write path appends every mutation to the log before it is applied to the memory table. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.

<!-- page: 30 -->
### Compaction 6
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. A B-tree node is split when it overflows, and the parent receives a new separator key.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 31 -->
### Compaction 7
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Checksums are stored per block and verified on every read from disk. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB.
A B-tree node is split when it overflows, and the parent receives a new separator key. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Checksums are stored per block and verified on every read from disk. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.

<!-- page: 32 -->
### Compaction 8
The write path appends every mutation to the log before it is applied to the memory table. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Page caches hold hot blocks; a miss costs one random read on the data device.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 8 MB.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. A B-tree node is split when it overflows, and the parent receives a new separator key.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.

<!-- page: 33 -->
## Chapter 5: Monitoring

### Monitoring 1
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Checksums are stored per block and verified on every read from disk.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. A B-tree node is split when it overflows, and the parent receives a new separator key.

<!-- page: 34 -->
### Monitoring 2
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
A B-tree node is split when it overflows, and the parent receives a new separator key. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The write path appends every mutation to the log before it is applied to the memory table.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

<!-- page: 35 -->
### Monitoring 3
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
A B-tree node is split when it overflows, and the parent receives a new separator key. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Page caches hold hot blocks; a miss costs one random read on the data device.
Page caches hold hot blocks; a miss costs one random read on the data device. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

<!-- page: 36 -->
### Monitoring 4
Checksums are stored per block and verified on every read from disk. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. The write path appends every mutation to the log before it is applied to the memory table.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
The write path appends every mutation to the log before it is applied to the memory table. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 37 -->
### Monitoring 5
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Checksums are stored per block and verified on every read from disk.
Page caches hold hot blocks; a miss costs one random read on the data device. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

<!-- page: 38 -->
### Monitoring 6
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The write path appends every mutation to the log before it is applied to the memory table.
A B-tree node is split when it overflows, and the parent receives a new separator key. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Checksums are stored per block and verified on every read from disk. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 39 -->
### Monitoring 7
Page caches hold hot blocks; a miss costs one random read on the data device. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.

<!-- page: 40 -->
### Monitoring 8
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Page caches hold hot blocks; a miss costs one random read on the data device.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Checksums are stored per block and verified on every read from disk.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 16 MB. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 41 -->
## Chapter 6: Backup and restore

### Backup and restore 1
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Page caches hold hot blocks; a miss costs one random read on the data device. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Known limitation (LIM-14): snapshot export throughput is capped at one stream per node.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
A B-tree node is split when it overflows, and the parent receives a new separator key. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.

<!-- page: 42 -->
### Backup and restore 2
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
A B-tree node is split when it overflows, and the parent receives a new separator key. The write path appends every mutation to the log before it is applied to the memory table.

<!-- page: 43 -->
### Backup and restore 3
The write path appends every mutation to the log before it is applied to the memory table. Checksums are stored per block and verified on every read from disk.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
A B-tree node is split when it overflows, and the parent receives a new separator key. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 44 -->
### Backup and restore 4
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Page caches hold hot blocks; a miss costs one random read on the data device. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Page caches hold hot blocks; a miss costs one random read on the data device.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 45 -->
### Backup and restore 5
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Page caches hold hot blocks; a miss costs one random read on the data device. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 46 -->
### Backup and restore 6
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Checksums are stored per block and verified on every read from disk. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB.
Checksums are stored per block and verified on every read from disk. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.

<!-- page: 47 -->
### Backup and restore 7
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Page caches hold hot blocks; a miss costs one random read on the data device. The write path appends every mutation to the log before it is applied to the memory table.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. The write path appends every mutation to the log before it is applied to the memory table.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 48 -->
### Backup and restore 8
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
A B-tree node is split when it overflows, and the parent receives a new separator key. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB. Checksums are stored per block and verified on every read from disk.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.

<!-- page: 49 -->
## Chapter 7: Repair

### Repair 1
A B-tree node is split when it overflows, and the parent receives a new separator key. Page caches hold hot blocks; a miss costs one random read on the data device.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. The write path appends every mutation to the log before it is applied to the memory table.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.
Be aware that the cache warmer only loads the first level, so cold reads stay slow for hours after a restart.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Checksums are stored per block and verified on every read from disk.
A B-tree node is split when it overflows, and the parent receives a new separator key. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 50 -->
### Repair 2
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. The write path appends every mutation to the log before it is applied to the memory table.
Checksums are stored per block and verified on every read from disk. Page caches hold hot blocks; a miss costs one random read on the data device.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Page caches hold hot blocks; a miss costs one random read on the data device.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

<!-- page: 51 -->
### Repair 3
The write path appends every mutation to the log before it is applied to the memory table. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. Page caches hold hot blocks; a miss costs one random read on the data device.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB. A B-tree node is split when it overflows, and the parent receives a new separator key.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 52 -->
### Repair 4
Page caches hold hot blocks; a miss costs one random read on the data device. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. The write path appends every mutation to the log before it is applied to the memory table.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.

<!-- page: 53 -->
### Repair 5
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Checksums are stored per block and verified on every read from disk. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Page caches hold hot blocks; a miss costs one random read on the data device.
The write path appends every mutation to the log before it is applied to the memory table. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 54 -->
### Repair 6
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Page caches hold hot blocks; a miss costs one random read on the data device.
The write path appends every mutation to the log before it is applied to the memory table. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work.

<!-- page: 55 -->
### Repair 7
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Checksums are stored per block and verified on every read from disk.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB. The write path appends every mutation to the log before it is applied to the memory table.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.

<!-- page: 56 -->
### Repair 8
Write amplification measures how many times a byte is rewritten between the first flush and the last level. The write path appends every mutation to the log before it is applied to the memory table.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The write path appends every mutation to the log before it is applied to the memory table. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Page caches hold hot blocks; a miss costs one random read on the data device. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.

<!-- page: 57 -->
## Chapter 8: Security

### Security 1
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 4 MB. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Checksums are stored per block and verified on every read from disk. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. A B-tree node is split when it overflows, and the parent receives a new separator key.
Known limitation (LIM-15): the repair command cannot run while a compaction is in progress on the same table.
A B-tree node is split when it overflows, and the parent receives a new separator key. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Checksums are stored per block and verified on every read from disk. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.

<!-- page: 58 -->
### Security 2
Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Operators tune the level size multiplier; the default of 10 trades read cost against compaction work. Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Checksums are stored per block and verified on every read from disk.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB.

<!-- page: 59 -->
### Security 3
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. A B-tree node is split when it overflows, and the parent receives a new separator key.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. The write path appends every mutation to the log before it is applied to the memory table.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it.
Page caches hold hot blocks; a miss costs one random read on the data device. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
A B-tree node is split when it overflows, and the parent receives a new separator key. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.

<!-- page: 60 -->
### Security 4
Write amplification measures how many times a byte is rewritten between the first flush and the last level. The manifest file lists the live sorted files; it is rewritten atomically after each compaction.
Checksums are stored per block and verified on every read from disk. Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio.
Operators tune the level size multiplier; the default of 8 trades read cost against compaction work. A B-tree node is split when it overflows, and the parent receives a new separator key.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Page caches hold hot blocks; a miss costs one random read on the data device.

<!-- page: 61 -->
### Security 5
Checksums are stored per block and verified on every read from disk. Read amplification grows with the number of levels a lookup has to consult before it finds the newest version.
Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 8 MB. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
The write path appends every mutation to the log before it is applied to the memory table. A B-tree node is split when it overflows, and the parent receives a new separator key.
Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. The write path appends every mutation to the log before it is applied to the memory table.
Page caches hold hot blocks; a miss costs one random read on the data device. Write amplification measures how many times a byte is rewritten between the first flush and the last level.

<!-- page: 62 -->
### Security 6
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Page caches hold hot blocks; a miss costs one random read on the data device.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Operators tune the level size multiplier; the default of 10 trades read cost against compaction work.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Known limitation (LIM-16): encryption at rest does not cover the write-ahead log.
Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Write amplification measures how many times a byte is rewritten between the first flush and the last level.
Checksums are stored per block and verified on every read from disk. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.

<!-- page: 63 -->
### Security 7
Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level. Range scans merge iterators from the memory table and from every level that overlaps the requested key range.
Read amplification grows with the number of levels a lookup has to consult before it finds the newest version. Checksums are stored per block and verified on every read from disk.
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. A B-tree node is split when it overflows, and the parent receives a new separator key.
Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
A B-tree node is split when it overflows, and the parent receives a new separator key. Operators tune the level size multiplier; the default of 8 trades read cost against compaction work.

<!-- page: 64 -->
### Security 8
Kestrel KV exposes counters for stalled writes, pending compaction bytes and cache hit ratio. Background compaction merges overlapping files, discards shadowed versions and drops tombstones older than the grace period.
The manifest file lists the live sorted files; it is rewritten atomically after each compaction. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.
Write amplification measures how many times a byte is rewritten between the first flush and the last level. Page caches hold hot blocks; a miss costs one random read on the data device.
Page caches hold hot blocks; a miss costs one random read on the data device. Bulk loading bypasses the memory table and writes pre-sorted files directly into the last level.
Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 32 MB.
