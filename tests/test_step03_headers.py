"""Step 3 invariants: in-band block headers."""
import pytest
from python_track.heap import HEADER_SIZE, OFFSET_USED, Heap
from python_track.allocator import HeaderBumpAllocator


@pytest.fixture
def hbump(small_heap: Heap) -> HeaderBumpAllocator:
    return HeaderBumpAllocator(small_heap)


def test_malloc_returns_offset_past_header(hbump: HeaderBumpAllocator) -> None:
    offset = hbump.malloc(8)
    assert offset == HEADER_SIZE


def test_header_stores_aligned_payload_size(hbump: HeaderBumpAllocator) -> None:
    hbump.malloc(1)
    stored = hbump.heap.read_word(0)
    assert stored == 8  # align_up(1) == 8


def test_header_marks_block_as_used(hbump: HeaderBumpAllocator) -> None:
    hbump.malloc(8)
    assert hbump.heap.read_word(0 + OFFSET_USED) == 1


def test_free_marks_block_as_not_used(hbump: HeaderBumpAllocator) -> None:
    user_ptr = hbump.malloc(8)
    hbump.free(user_ptr)
    assert hbump.heap.read_word(0 + OFFSET_USED) == 0


def test_double_free_raises(hbump: HeaderBumpAllocator) -> None:
    user_ptr = hbump.malloc(8)
    hbump.free(user_ptr)
    with pytest.raises(ValueError):
        hbump.free(user_ptr)


def test_walking_headers_covers_exact_used_region(hbump: HeaderBumpAllocator) -> None:
    hbump.malloc(8)
    hbump.malloc(16)
    offset = 0
    while offset < hbump.next_free:
        size = hbump.heap.read_word(offset)
        offset += HEADER_SIZE + size
    assert offset == hbump.next_free
