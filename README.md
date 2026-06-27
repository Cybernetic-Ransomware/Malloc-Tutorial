# Malloc Tutorial

A step-by-step learning project for understanding memory allocator behavior —
first implemented in Python, then rewritten in Rust.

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
| 7 | Coalescing |
| 8 | Fragmentation experiments |
| 9 | Visualization |
| 10+ | Rewrite each step in Rust |

## Setup

```bash
# Install Python dev dependency (run once)
uv add --dev pytest

# Run all tests
pytest -q

# Run Step 1 demo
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

Each step is introduced with an explanation, then you implement a small piece
yourself (marked `TODO(human)` in the code), and run `pytest -q` to verify the
invariants hold before moving on.

See `docs/CURRICULUM.md` for the full list of steps, invariants, and goals.
