"""Step 1 invariants: bump allocator correctness."""
from python_track.allocator import BumpAllocator


def test_first_allocation_starts_at_zero(bump: BumpAllocator) -> None:
    offset = bump.malloc(8)
    assert offset == 0


def test_next_free_advances_by_size(bump: BumpAllocator) -> None:
    bump.malloc(8)
    assert bump.next_free == 8
    bump.malloc(16)
    assert bump.next_free == 24


def test_allocations_do_not_overlap(bump: BumpAllocator) -> None:
    sizes = [8, 16, 8]
    allocations: list[tuple[int, int]] = []
    for size in sizes:
        off = bump.malloc(size)
        assert off is not None, f"Unexpected OOM for size={size}"
        allocations.append((off, size))

    for i, (a_off, a_size) in enumerate(allocations):
        for j, (b_off, b_size) in enumerate(allocations):
            if i >= j:
                continue
            overlap = not (a_off + a_size <= b_off or b_off + b_size <= a_off)
            assert not overlap, (
                f"Allocation {i} [{a_off}, {a_off + a_size}) overlaps "
                f"allocation {j} [{b_off}, {b_off + b_size})"
            )


def test_returns_none_when_out_of_memory(bump: BumpAllocator) -> None:
    result = bump.malloc(100)  # 100 > 64-byte heap capacity
    assert result is None


def test_fills_heap_to_exact_capacity(bump: BumpAllocator) -> None:
    cap = bump.heap.capacity
    offset = bump.malloc(cap)
    assert offset == 0
    assert bump.next_free == cap
    assert bump.malloc(1) is None  # one byte over capacity must fail
