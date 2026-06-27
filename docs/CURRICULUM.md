# Curriculum

Each step builds on the previous one.  Complete the Python implementation and
pass the invariant tests before moving to the next step.

---

## Step 0 — Mental Model

**Concept:** A heap is a flat byte buffer.  An allocator is bookkeeping code
that tracks which regions are in use.  `malloc` returns an *offset* into the
buffer (analogous to a real address).

**No code to write.**  Read `python_track/heap.py` and understand the `Heap`
class before continuing.

---

## Step 1 — Bump Allocator

**Concept:** Simplest possible allocator.  Keep one integer (`next_free`) that
marks the boundary between used and unused space.  Every `malloc` advances it
by `size` and returns the previous position.  There is no `free`.

**Invariants (tested by `tests/test_step01_bump.py`):**
- First allocation starts at offset 0.
- `next_free` advances by exactly `size` after each `malloc`.
- No two allocations occupy overlapping byte ranges.
- Returns `None` when the requested size exceeds remaining space.
- Filling the heap to exact capacity is valid; the next byte after is not.

**Experiment:** Run `python -m python_track.demo` and watch `next_free` grow.

---

## Step 2 — Alignment

**Concept:** CPUs read multi-byte values faster when they start at addresses
that are multiples of their size.  Allocators round every request up to a
multiple of `WORD_SIZE` (8 bytes).

**Invariants:**
- Returned offsets are always multiples of `WORD_SIZE`.
- Total bytes consumed is `align_up(size)`, not raw `size`.

---

## Step 3 — Block Headers

**Concept:** To support `free`, the allocator needs to remember the size of
each allocation.  The metadata lives *in-band* — a small header struct stored
in the heap immediately before the user data.

**Header layout (16 bytes):**
```
[ size: 8 bytes ][ used: 8 bytes ]
```

**Invariants:**
- Walking all headers from offset 0 covers the entire used region exactly.
- No byte is claimed by more than one header+payload pair.

---

## Step 4 — Free List

**Concept:** `free(offset)` marks a block's header as unused.  Finding a
free block on the next `malloc` requires searching the list.

**Two sub-steps:**
1. Implicit free list — traverse all headers to find a free block.
2. Explicit free list — maintain a linked list of free block offsets inside
   the free blocks themselves (store `next_ptr` in the payload area).

**Invariants:**
- A freed block can be re-allocated.
- Freeing the same offset twice raises an error.
- All reachable offsets form a valid chain with no cycles.

---

## Step 5 — Allocation Strategies

**Concept:** When multiple free blocks could satisfy a request, *which one do
you pick?*  The choice affects performance and fragmentation.

- **First-fit:** return the first block that is large enough.
- **Next-fit:** like first-fit but resume from where the last search stopped.
- **Best-fit:** return the smallest block that is still large enough.

**Invariants:** all strategies must satisfy the same correctness invariants as
the free list.  They differ only in *which* valid block they choose.

**Experiment:** run the same workload under all three strategies and compare
fragmentation metrics.

---

## Step 6 — Splitting

**Concept:** A free block that is significantly larger than the request wastes
space.  Split it into an allocated block (size = request) and a new free block
(size = remainder − header).

**Invariants:**
- Total bytes in all headers + payloads equals heap capacity.
- No bytes are lost or double-counted after a split.
- A remainder smaller than `sizeof(header) + 1` is not split (absorbed).

---

## Step 7 — Coalescing

**Concept:** After many `free` calls, the heap may have many small adjacent
free blocks that individually cannot satisfy a large request.  Coalescing merges
them on every `free`.

**Two sub-steps:**
1. Forward coalescing — merge with the *next* block if it is free.
2. Bidirectional coalescing — also merge with the *previous* block (requires a
   footer field or boundary tag).

**Invariants:**
- After every `free`, no two adjacent blocks are both free.
- Total free bytes before and after coalescing are equal.

---

## Step 8 — Fragmentation

**Concept:**
- *Internal fragmentation* — wasted bytes inside an allocated block
  (padding from alignment or splitting threshold).
- *External fragmentation* — free blocks exist but none is large enough to
  satisfy a request, even though total free bytes would suffice.

**Experiment:** design a workload (alternating allocations and frees of
different sizes) that maximises external fragmentation, then observe how
coalescing and strategy choice affect it.

**Metrics:**
- `utilization = allocated_bytes / heap_capacity`
- `external_frag = 1 - largest_free_block / total_free_bytes`

---

## Step 9 — Visualization

**Concept:** An ASCII map of the heap lets you *see* fragmentation as it
happens.  Each byte column represents a fixed number of heap bytes; blocks are
coloured by status (allocated / free / header).

**Output example:**
```
offset:  0        16       32       48       64
         [==ALLOC=][==FREE==][=ALLOC=][=FREE==]
         next_free=64  free=32B(2 blocks)  util=50%
```

---

## Rust Track

After completing each Python step, open `rust_track/src/lib.rs` and implement
the corresponding module.  The Rust port deepens understanding of:

- Ownership and lifetimes when handing out references into a buffer.
- `unsafe` and raw pointers for pointer arithmetic.
- The `std::alloc::GlobalAlloc` trait (optional final milestone).
