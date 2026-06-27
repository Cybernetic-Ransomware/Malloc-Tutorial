"""Step 8: fragmentation metrics.

All functions take (heap, next_free) so they work with any allocator that
exposes those two values.
"""
from python_track.heap import Heap, HEADER_SIZE, FOOTER_SIZE, OFFSET_USED


def heap_stats(heap: Heap, next_free: int) -> dict[str, int]:
    """Walk all block headers and collect raw statistics."""
    allocated = 0
    free = 0
    largest_free = 0
    offset = 0
    while offset < next_free:
        size = heap.read_word(offset)
        if heap.read_word(offset + OFFSET_USED):
            allocated += size
        else:
            free += size
            if size > largest_free:
                largest_free = size
        offset += HEADER_SIZE + size + FOOTER_SIZE
    return {"allocated": allocated, "free": free, "largest_free": largest_free}


def utilization(heap: Heap, next_free: int) -> float:
    """Fraction of committed heap space that holds live data (0.0–1.0)."""
    if next_free == 0:
        return 0.0
    return heap_stats(heap, next_free)["allocated"] / next_free


def external_frag_ratio(heap: Heap, next_free: int) -> float:
    """External fragmentation ratio: 1 - largest_free_block / total_free_bytes.

    0.0 — all free bytes are in one contiguous block (no fragmentation).
    1.0 — free bytes are completely scattered (no block satisfies any request).
    Returns 0.0 when there are no free blocks.
    """
    stats = heap_stats(heap, next_free)
    if (free := stats["free"]) == 0:
        return 0.0
    return 1.0 - stats["largest_free"] / free
