"""Step 7 invariants: forward coalescing.

Forward coalescing merges a block with its FREE right-neighbour at free() time.
This means freeing in reverse allocation order is required to trigger merging:
free the last block first, then the one before it — each free() can then see
a free right-neighbour and coalesce.
"""
import pytest
from python_track.heap import Heap, HEADER_SIZE, FOOTER_SIZE
from python_track.allocator import FreeListAllocator


@pytest.fixture
def large_heap() -> Heap:
    return Heap(256)


@pytest.fixture
def al(large_heap: Heap) -> FreeListAllocator:
    return FreeListAllocator(large_heap)


def _walk_total(al: FreeListAllocator) -> int:
    offset, total = 0, 0
    while offset < al.next_free:
        size = al.heap.read_word(offset)
        total += HEADER_SIZE + size + FOOTER_SIZE
        offset += HEADER_SIZE + size + FOOTER_SIZE
    return total


def test_adjacent_free_blocks_merge(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    b = al.malloc(8)
    al.free(b)   # free right neighbour first
    al.free(a)   # now a's right neighbour (b) is free — forward coalesce triggers
    watermark = al.next_free
    result = al.malloc(16)
    assert result is not None
    assert al.next_free == watermark


def test_coalescing_enables_large_allocation(al: FreeListAllocator) -> None:
    ptrs = [al.malloc(8) for _ in range(3)]
    watermark = al.next_free
    for p in reversed(ptrs):   # free c, b, a — each free sees a free right neighbour
        al.free(p)
    # merged space: 3×8B payload + 2×HEADER_SIZE recovered = 56B
    result = al.malloc(8 + HEADER_SIZE + FOOTER_SIZE + 8 + HEADER_SIZE + FOOTER_SIZE + 8)
    assert result is not None
    assert al.next_free == watermark


def test_non_adjacent_blocks_do_not_merge(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    _b = al.malloc(8)   # kept allocated — separates a from c
    c = al.malloc(8)
    al.free(a)
    al.free(c)
    watermark = al.next_free
    # Neither free block is 16B; allocator must carve new space (no merge happened)
    result = al.malloc(16)
    assert result is not None
    assert al.next_free > watermark  # proves new space was carved, not reused


def test_walk_invariant_after_coalescing(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    al.malloc(8)
    al.free(a)
    assert _walk_total(al) == al.next_free


def test_backward_coalescing_merges_left_neighbour(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    b = al.malloc(8)
    al.free(a)   # free left block first
    al.free(b)   # free right block — backward coalescing should merge with a
    watermark = al.next_free
    result = al.malloc(16)
    assert result is not None
    assert al.next_free == watermark   # reused merged space, no new carve


def test_backward_coalescing_walk_invariant(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    b = al.malloc(8)
    al.free(a)
    al.free(b)
    assert _walk_total(al) == al.next_free


def test_no_adjacent_free_blocks_after_free(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    b = al.malloc(8)
    al.free(a)
    al.free(b)
    offset = 0
    prev_free = False
    while offset < al.next_free:
        size = al.heap.read_word(offset)
        used = al.heap.read_word(offset + HEADER_SIZE - 8)
        is_free = used == 0
        assert not (prev_free and is_free), "two adjacent free blocks found"
        prev_free = is_free
        offset += HEADER_SIZE + size + FOOTER_SIZE
