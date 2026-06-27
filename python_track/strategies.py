"""Allocation strategies for Step 5.

Each strategy is a function with the signature:
    (heap, next_free, aligned_size) -> int | None

Returns the header_offset of the chosen free block, or None.
"""
from python_track.heap import Heap, HEADER_SIZE, FOOTER_SIZE, OFFSET_USED


def first_fit(heap: Heap, next_free: int, aligned_size: int) -> int | None:
    """Return the header_offset of the first free block >= aligned_size."""
    offset = 0
    while offset < next_free:
        size = heap.read_word(offset)
        used = heap.read_word(offset + OFFSET_USED)
        if not used and size >= aligned_size:
            return offset
        offset += HEADER_SIZE + size + FOOTER_SIZE
    return None


def best_fit(heap: Heap, next_free: int, aligned_size: int) -> int | None:
    """Return the header_offset of the smallest free block >= aligned_size.
    """
    offset = 0
    best_candidate_index = None
    best_candidate_size = None

    while offset < next_free:
        size = heap.read_word(offset)
        used = heap.read_word(offset + OFFSET_USED)
        if used:
            offset += HEADER_SIZE + size + FOOTER_SIZE
            continue

        if size == aligned_size:
            return offset

        elif size > aligned_size:
            if best_candidate_index is None or size < best_candidate_size:
                best_candidate_index = offset
                best_candidate_size = size

        offset += HEADER_SIZE + size + FOOTER_SIZE

    return best_candidate_index


class NextFit:
    """Next-fit strategy for Step 5.

    Like first_fit but resumes from where the previous search stopped,
    wrapping around to the start if needed. Reduces clustering at the
    beginning of the heap at the cost of worse locality.
    """

    def __init__(self) -> None:
        self._rover = 0

    def __call__(self, heap: Heap, next_free: int, aligned_size: int) -> int | None:
        """Return the header_offset of the next free block >= aligned_size.

        Scans from _rover forward, wrapping around once if needed.
        Updates _rover to the chosen block on success.
        """
        origin_rover = self._rover

        offset = self._rover
        while offset < next_free:
            size = heap.read_word(offset)
            used = heap.read_word(offset + OFFSET_USED)
            if not used and size >= aligned_size:
                self._rover = offset + HEADER_SIZE + size + FOOTER_SIZE
                return offset
            offset += HEADER_SIZE + size + FOOTER_SIZE

        offset = 0
        while offset < origin_rover:
            size = heap.read_word(offset)
            used = heap.read_word(offset + OFFSET_USED)
            if not used and size >= aligned_size:
                self._rover = offset + HEADER_SIZE + size + FOOTER_SIZE
                return offset
            offset += HEADER_SIZE + size + FOOTER_SIZE

        return None
