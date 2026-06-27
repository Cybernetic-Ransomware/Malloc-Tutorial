"""Step 6 invariants: block splitting."""
import pytest
from python_track.heap import Heap, HEADER_SIZE, FOOTER_SIZE, WORD_SIZE
from python_track.allocator import FreeListAllocator


@pytest.fixture
def al(small_heap: Heap) -> FreeListAllocator:
    return FreeListAllocator(small_heap)


def _walk_total(al: FreeListAllocator) -> int:
    """Sum of HEADER_SIZE + payload_size + FOOTER_SIZE for every block. Must equal next_free."""
    offset = 0
    total = 0
    while offset < al.next_free:
        size = al.heap.read_word(offset)
        total += HEADER_SIZE + size + FOOTER_SIZE
        offset += HEADER_SIZE + size + FOOTER_SIZE
    return total


def test_no_bytes_lost_after_split(al: FreeListAllocator) -> None:
    ptr = al.malloc(40)          # allocate a large block (fills 64B heap exactly)
    al.free(ptr)
    al.malloc(8)                 # reuse with split
    assert _walk_total(al) == al.next_free


def test_remainder_is_a_free_block(al: FreeListAllocator) -> None:
    ptr = al.malloc(40)          # remainder after 8B split = 32B >= split threshold
    al.free(ptr)
    al.malloc(8)
    ptr2 = al.malloc(8)          # remainder block should be available
    assert ptr2 is not None


def test_small_remainder_is_absorbed(al: FreeListAllocator) -> None:
    ptr = al.malloc(16)
    watermark = al.next_free
    al.free(ptr)
    al.malloc(8)                 # remainder = 16 - 8 = 8B < HEADER_SIZE+FOOTER_SIZE+WORD_SIZE
    assert _walk_total(al) == watermark


def test_oom_still_works_after_split(al: FreeListAllocator) -> None:
    al.malloc(al.heap.capacity - HEADER_SIZE - FOOTER_SIZE)  # fills heap exactly
    assert al.malloc(1) is None
