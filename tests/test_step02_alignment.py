"""Step 2 invariants: alignment correctness."""
import pytest
from python_track.heap import align_up, WORD_SIZE
from python_track.allocator import BumpAllocator


@pytest.mark.parametrize("size,expected", [
    (1, 8), (7, 8), (8, 8), (9, 16), (15, 16), (16, 16), (17, 24),
])
def test_align_up_known_values(size: int, expected: int) -> None:
    assert align_up(size) == expected


def test_align_up_result_always_multiple_of_word_size() -> None:
    for size in range(1, 65):
        result = align_up(size)
        assert result % WORD_SIZE == 0, (
            f"align_up({size})={result} is not a multiple of WORD_SIZE={WORD_SIZE}"
        )


def test_next_free_always_aligned_after_malloc(bump: BumpAllocator) -> None:
    for size in [1, 3, 7, 9, 13]:
        bump.malloc(size)
        assert bump.next_free % WORD_SIZE == 0, (
            f"next_free={bump.next_free} is not aligned after malloc({size})"
        )


def test_allocated_region_covers_requested_bytes(bump: BumpAllocator) -> None:
    size = 1
    offset = bump.malloc(size)
    assert offset is not None
    assert bump.next_free >= offset + size
