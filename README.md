# Malloc Tutorial

A step-by-step learning project for understanding memory allocator internals —
implemented first in Python, then rewritten in Rust.

Each step introduces one concept, asks you to implement a small piece yourself
(marked `TODO(human)` in the code), and verifies the invariants with `pytest`.

## What you'll build

By the end of the Python track you have a working free-list allocator with
splitting, bidirectional coalescing, three search strategies, and a heap
visualizer that shows fragmentation in real time:

```
-- 6 blocks allocated
   HHAFHHAFHHAFHHAFHHAFHHAF________
   allocated=48B  free=0B  largest_free=0B
   utilization=25%  external_frag=0.00

-- freed blocks 1, 3, 5 (alternating — worst-case fragmentation)
   HHAFHH.FHHAFHH.FHHAFHH.F________
   allocated=24B  free=24B  largest_free=8B
   utilization=12%  external_frag=0.67

-- freed block 4 (adjacent to 5 — forward coalesce triggers)
   HHAFHH.FHHAFHH.........FHHAAF___
   allocated=32B  free=80B  largest_free=72B
   utilization=14%  external_frag=0.10
```

Each character is one 8-byte word: `H` = header, `A` = allocated payload,
`.` = free payload, `F` = footer (boundary tag), `_` = unallocated.

## Learning Path

| Step | Topic |
|------|-------|
| 0 | Mental model: what is a heap? |
| 1 | Bump allocator |
| 2 | Alignment |
| 3 | Block headers (in-band metadata) |
| 4 | `free()` and the free list |
| 5 | Allocation strategies (first / next / best-fit) |
| 6 | Splitting |
| 7 | Coalescing (forward + bidirectional with boundary tags) |
| 8 | Fragmentation experiments |
| 9 | Visualization |
| 10+ | Rewrite each step in Rust |

## Setup

```bash
# Install dev dependency (run once)
uv add --dev pytest

# Run all tests
pytest -q

# Run the heap visualizer demo
python -m python_track.demo
```

## Project Layout

```
python_track/   Python implementation — built step by step
rust_track/     Rust port — module stubs ready, fill in after each Python step
tests/          Invariant tests — one file per step
docs/           Curriculum notes
```

## How to Use

Work through `docs/CURRICULUM.md` step by step. Each step explains the concept,
then directs you to a `TODO(human)` in the source. Implement it, run `pytest -q`,
and move on when all tests pass.
