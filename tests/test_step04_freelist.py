"""Step 4 invariants: free list allocator reuses freed blocks."""
import pytest
from python_track.heap import Heap
from python_track.allocator import FreeListAllocator


@pytest.fixture
def fl(small_heap: Heap) -> FreeListAllocator:
    return FreeListAllocator(small_heap)


def test_freed_block_is_reused(fl: FreeListAllocator) -> None:
    ptr = fl.malloc(8)
    watermark = fl.next_free
    fl.free(ptr)
    ptr2 = fl.malloc(8)
    assert fl.next_free == watermark  # next_free must not have advanced


def test_reused_offset_matches_original(fl: FreeListAllocator) -> None:
    ptr = fl.malloc(8)
    fl.free(ptr)
    assert fl.malloc(8) == ptr


def test_falls_back_to_bump_when_no_free_block(fl: FreeListAllocator) -> None:
    ptr1 = fl.malloc(8)
    watermark = fl.next_free
    ptr2 = fl.malloc(8)
    assert fl.next_free > watermark  # new block carved, not reused


def test_smaller_request_fits_in_larger_free_block(fl: FreeListAllocator) -> None:
    ptr = fl.malloc(16)
    fl.free(ptr)
    ptr2 = fl.malloc(8)   # 8 <= 16, should reuse the freed 16-byte block
    assert ptr2 == ptr


def test_larger_request_does_not_fit_in_smaller_free_block() -> None:
    fl = FreeListAllocator(Heap(128))
    ptr = fl.malloc(8)
    watermark = fl.next_free
    fl.free(ptr)
    fl.malloc(16)  # 16 > 8, must carve new
    assert fl.next_free > watermark


def test_double_free_raises(fl: FreeListAllocator) -> None:
    ptr = fl.malloc(8)
    fl.free(ptr)
    with pytest.raises(ValueError):
        fl.free(ptr)


def test_oom_returns_none(fl: FreeListAllocator) -> None:
    assert fl.malloc(1000) is None
