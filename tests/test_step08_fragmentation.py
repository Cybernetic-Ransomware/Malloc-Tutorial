"""Step 8 invariants: fragmentation metrics."""
import pytest
from python_track.heap import Heap, HEADER_SIZE
from python_track.allocator import FreeListAllocator
from python_track.fragmentation import heap_stats, utilization, external_frag_ratio


@pytest.fixture
def al() -> FreeListAllocator:
    return FreeListAllocator(Heap(256))


def test_stats_all_allocated(al: FreeListAllocator) -> None:
    al.malloc(8)
    al.malloc(8)
    stats = heap_stats(al.heap, al.next_free)
    assert stats["free"] == 0
    assert stats["largest_free"] == 0
    assert stats["allocated"] == 16


def test_stats_after_free(al: FreeListAllocator) -> None:
    p = al.malloc(8)
    al.malloc(8)
    al.free(p)
    stats = heap_stats(al.heap, al.next_free)
    assert stats["free"] == 8
    assert stats["largest_free"] == 8


def test_utilization_empty() -> None:
    assert utilization(Heap(256), 0) == 0.0


def test_utilization_nonzero(al: FreeListAllocator) -> None:
    al.malloc(8)
    u = utilization(al.heap, al.next_free)
    assert 0.0 < u <= 1.0


def test_external_frag_no_free_blocks(al: FreeListAllocator) -> None:
    al.malloc(8)
    assert external_frag_ratio(al.heap, al.next_free) == 0.0


def test_external_frag_single_free_block(al: FreeListAllocator) -> None:
    p = al.malloc(16)
    al.free(p)
    assert external_frag_ratio(al.heap, al.next_free) == 0.0


def test_external_frag_scattered(al: FreeListAllocator) -> None:
    a = al.malloc(8)
    al.malloc(8)
    c = al.malloc(8)
    al.free(a)
    al.free(c)
    ratio = external_frag_ratio(al.heap, al.next_free)
    assert 0.0 < ratio < 1.0
