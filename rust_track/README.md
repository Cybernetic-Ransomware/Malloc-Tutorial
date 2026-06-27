# Rust Track

This track mirrors the Python curriculum step by step.

Work through the Python track first — each Python step maps to one module stub
in `src/lib.rs`.  After completing and testing a Python step, return here and
implement the corresponding Rust module.

## Prerequisites

- Rust toolchain: https://rustup.rs
- Run tests: `cargo test` (from this directory)
- Build: `cargo build`

## Learning notes

- Prefer safe Rust as long as possible.  Introduce `unsafe` only where the
  design genuinely requires it (raw pointer arithmetic in the bump allocator).
- The optional final milestone: make the allocator implement
  `std::alloc::GlobalAlloc` so it backs a real Rust program.
