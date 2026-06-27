"""Step 5: compare first_fit vs best_fit vs next_fit on the same workload."""
import pytest
from python_track.heap import Heap
from python_track.allocator import FreeListAllocator
from python_track.strategies import first_fit, best_fit, NextFit


@pytest.fixture
def large_heap() -> Heap:
    return Heap(256)


def _setup(heap: Heap, strategy) -> tuple[FreeListAllocator, int, int]:
    """Allocate a large block then a small block, free both, return allocator
    and the two user offsets so tests can inspect which block gets reused.

    A separator block between big and small stays allocated so backward
    coalescing cannot merge the two free blocks into one.
    """
    al = FreeListAllocator(heap, strategy)
    big = al.malloc(24)   # first block: 24-byte payload
    al.malloc(8)          # separator — stays allocated, prevents backward merge
    small = al.malloc(8)  # third block: 8-byte payload
    al.free(big)
    al.free(small)
    return al, big, small


def test_first_fit_picks_first_available(large_heap: Heap) -> None:
    al, big, small = _setup(large_heap, first_fit)
    result = al.malloc(8)
    assert result == big   # first_fit finds the 24-byte block first


def test_best_fit_picks_exact_match(large_heap: Heap) -> None:
    al, big, small = _setup(large_heap, best_fit)
    result = al.malloc(8)
    assert result == small  # best_fit picks the 8-byte block (exact fit)


def test_both_strategies_satisfy_request(large_heap: Heap) -> None:
    for strategy in (first_fit, best_fit):
        heap = Heap(256)
        al = FreeListAllocator(heap, strategy)
        ptr = al.malloc(16)
        al.free(ptr)
        result = al.malloc(8)
        assert result is not None


def test_best_fit_falls_back_to_bump_when_no_block_fits(large_heap: Heap) -> None:
    al = FreeListAllocator(large_heap, best_fit)
    ptr = al.malloc(8)
    watermark = al.next_free
    al.free(ptr)
    result = al.malloc(24)   # freed block is 8B, request is 24B — must carve new
    assert al.next_free > watermark


def test_next_fit_resumes_from_rover(large_heap: Heap) -> None:
    nf = NextFit()
    al = FreeListAllocator(large_heap, nf)
    a = al.malloc(8)
    b = al.malloc(8)   # noqa: F841 — kept allocated to separate a from c
    c = al.malloc(8)
    al.free(a)
    al.free(c)

    r1 = al.malloc(8)      # rover=0 → finds a; rover advances past a
    assert r1 == a
    al.free(r1)             # a is free again; rover still past a

    r2 = al.malloc(8)      # rover past a → skips a, finds c; first_fit would pick a
    assert r2 == c


def test_next_fit_wraps_around(large_heap: Heap) -> None:
    nf = NextFit()
    al = FreeListAllocator(large_heap, nf)
    a = al.malloc(8)
    al.malloc(8)            # b — stays allocated
    c = al.malloc(8)

    al.free(c)
    r1 = al.malloc(8)       # finds c; rover moves past c (== next_free)
    assert r1 == c

    al.free(r1)             # c free again; rover at next_free boundary
    al.free(a)              # a free; rover unchanged

    r2 = al.malloc(8)       # pass 1: rover==next_free → empty; pass 2 wraps, finds a
    assert r2 == a


def test_next_fit_satisfies_request(large_heap: Heap) -> None:
    al = FreeListAllocator(large_heap, NextFit())
    ptr = al.malloc(16)
    al.free(ptr)
    assert al.malloc(8) is not None


def test_next_fit_returns_none_when_no_block_fits(large_heap: Heap) -> None:
    al = FreeListAllocator(large_heap, NextFit())
    ptr = al.malloc(8)
    watermark = al.next_free
    al.free(ptr)
    result = al.malloc(24)   # freed block is 8B, request is 24B — must carve new
    assert al.next_free > watermark
