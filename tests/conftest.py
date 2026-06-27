import pytest
from python_track.heap import Heap
from python_track.allocator import BumpAllocator


@pytest.fixture
def small_heap() -> Heap:
    """64-byte heap for tight allocation tests."""
    return Heap(64)


@pytest.fixture
def bump(small_heap: Heap) -> BumpAllocator:
    """Fresh BumpAllocator on a 64-byte heap."""
    return BumpAllocator(small_heap)
