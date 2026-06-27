"""Step 9 invariants: ASCII heap visualization."""
from python_track.heap import Heap, HEADER_SIZE, WORD_SIZE
from python_track.allocator import FreeListAllocator
from python_track.visualize import render_heap


def test_empty_heap_shows_only_underscores() -> None:
    h = Heap(32)
    result = render_heap(h, 0)
    assert set(result) == {"_"}
    assert len(result) == 32 // WORD_SIZE


def test_allocated_block_shows_H_and_A() -> None:
    h = Heap(64)
    al = FreeListAllocator(h)
    al.malloc(8)
    result = render_heap(al.heap, al.next_free)
    assert result.startswith("HHA")


def test_free_block_shows_dot() -> None:
    h = Heap(64)
    al = FreeListAllocator(h)
    p = al.malloc(8)
    al.free(p)
    result = render_heap(al.heap, al.next_free)
    assert result.startswith("HH.")


def test_length_matches_capacity() -> None:
    h = Heap(128)
    al = FreeListAllocator(h)
    al.malloc(8)
    result = render_heap(al.heap, al.next_free)
    assert len(result) == h.capacity // WORD_SIZE


def test_no_H_outside_headers() -> None:
    h = Heap(128)
    al = FreeListAllocator(h)
    al.malloc(16)
    result = render_heap(al.heap, al.next_free)
    payload = result[HEADER_SIZE // WORD_SIZE:]
    assert "H" not in payload
