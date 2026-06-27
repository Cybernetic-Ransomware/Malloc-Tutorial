from python_track.heap import Heap, align_up, HEADER_SIZE, FOOTER_SIZE, OFFSET_USED, WORD_SIZE
from python_track.strategies import first_fit


class BumpAllocator:
    """Step 1: simplest possible allocator — bump a pointer, never free.

    The heap is a single flat buffer.  Every malloc() carves a chunk from the
    front of unused space by advancing one integer.  There is no free().
    """

    def __init__(self, heap: Heap) -> None:
        self._heap = heap
        self._next_free = 0

    def malloc(self, size: int) -> int | None:
        """Allocate `size` bytes. Return the starting offset, or None if OOM.
        """
        aligned = align_up(size)
        if self._heap.capacity - self._next_free < aligned:
            return None

        index = self._next_free
        self._next_free += aligned
        return index

    @property
    def next_free(self) -> int:
        return self._next_free

    @property
    def heap(self) -> Heap:
        return self._heap


class HeaderBumpAllocator:
    """Step 3: bump allocator with in-band block headers.

    Every allocation is preceded by a HEADER_SIZE header that stores
    the payload size and a used/free flag.  free() marks blocks unused
    but does not yet reuse them — that comes in Step 4.

    Memory layout per block:
        [ size: 8B | used: 8B ]  [ payload: align_up(size) bytes ]
                                  ^ user receives this offset
    """

    def __init__(self, heap: Heap) -> None:
        self._heap = heap
        self._next_free = 0

    def malloc(self, size: int) -> int | None:
        """Allocate size bytes. Return user offset (past the header), or None."""
        aligned = align_up(size)
        total = HEADER_SIZE + aligned
        if self._heap.capacity - self._next_free < total:
            return None

        header_offset = self._next_free
        self._heap.write_word(header_offset, aligned)
        self._heap.write_word(header_offset + OFFSET_USED, 1)
        self._next_free += total
        return header_offset + HEADER_SIZE

    def free(self, user_offset: int) -> None:
        """Mark the block at user_offset as free.
        """
        used_offset = user_offset - HEADER_SIZE + OFFSET_USED

        is_reserved = self._heap.read_word(used_offset)
        if not is_reserved:
            raise ValueError("double free")

        self._heap.write_word(used_offset, 0)

    @property
    def next_free(self) -> int:
        return self._next_free

    @property
    def heap(self) -> Heap:
        return self._heap


class FreeListAllocator:
    """Step 4+5: free-list allocator with pluggable search strategy.

    malloc() delegates free-block search to a strategy function.
    Default strategy: first_fit.  Pass best_fit or next_fit to compare.
    """

    def __init__(self, heap: Heap, strategy=None) -> None:
        self._heap = heap
        self._next_free = 0
        self._strategy = strategy if strategy is not None else first_fit

    def _write_block(self, header_offset: int, size: int, used: int) -> None:
        """Write header and footer for a block. Single source of truth for block layout."""
        self._heap.write_word(header_offset, size)
        self._heap.write_word(header_offset + OFFSET_USED, used)
        self._heap.write_word(header_offset + HEADER_SIZE + size, size)

    def _find_free_block(self, aligned_size: int) -> int | None:
        return self._strategy(self._heap, self._next_free, aligned_size)

    def _split_block(self, header_offset: int, aligned_size: int) -> int:
        """Use the free block at header_offset for aligned_size bytes."""
        block_size = self._heap.read_word(header_offset)
        block_remainder = block_size - aligned_size

        if block_remainder >= HEADER_SIZE + FOOTER_SIZE + WORD_SIZE:
            new_hdr = header_offset + HEADER_SIZE + aligned_size + FOOTER_SIZE
            self._write_block(new_hdr, block_remainder - HEADER_SIZE - FOOTER_SIZE, 0)
            self._write_block(header_offset, aligned_size, 1)
        else:
            self._heap.write_word(header_offset + OFFSET_USED, 1)

        return header_offset + HEADER_SIZE

    def malloc(self, size: int) -> int | None:
        """Allocate size bytes. Reuse a free block if possible, else carve new."""
        aligned = align_up(size)

        header_offset = self._find_free_block(aligned)
        if header_offset is not None:
            return self._split_block(header_offset, aligned)

        total = HEADER_SIZE + aligned + FOOTER_SIZE
        if self._heap.capacity - self._next_free < total:
            return None

        header_offset = self._next_free
        self._write_block(header_offset, aligned, 1)
        self._next_free += total
        return header_offset + HEADER_SIZE

    def _coalesce_forward(self, header_offset: int) -> None:
        """Merge the free block at header_offset with any following free blocks."""
        while True:
            block_size = self._heap.read_word(header_offset)
            next_hdr = header_offset + HEADER_SIZE + block_size + FOOTER_SIZE

            if next_hdr >= self._next_free:
                break

            if self._heap.read_word(next_hdr + OFFSET_USED) != 0:
                break

            next_size = self._heap.read_word(next_hdr)
            combined = block_size + HEADER_SIZE + FOOTER_SIZE + next_size
            self._write_block(header_offset, combined, 0)

    def _coalesce_backward(self, header_offset: int) -> int:
        """Merge the free block at header_offset with the preceding block if free.

        Returns the header_offset of the (possibly merged) result block.
        """
        if header_offset == 0:
            return header_offset

        prev_footer = header_offset - FOOTER_SIZE
        prev_size = self._heap.read_word(prev_footer)
        prev_hdr = header_offset - FOOTER_SIZE - prev_size - HEADER_SIZE

        if not self._heap.read_word(prev_hdr + OFFSET_USED):
            self._heap.read_word(prev_hdr + OFFSET_USED)
            merged_size = prev_size + HEADER_SIZE + FOOTER_SIZE + self._heap.read_word(header_offset)
            self._write_block(prev_hdr, merged_size, 0)
            return prev_hdr

        return header_offset

    def free(self, user_offset: int) -> None:
        """Mark the block at user_offset as free, then coalesce in both directions."""
        header_offset = user_offset - HEADER_SIZE
        if not self._heap.read_word(header_offset + OFFSET_USED):
            raise ValueError("double free")
        self._heap.write_word(header_offset + OFFSET_USED, 0)
        header_offset = self._coalesce_backward(header_offset)
        self._coalesce_forward(header_offset)

    @property
    def next_free(self) -> int:
        return self._next_free

    @property
    def heap(self) -> Heap:
        return self._heap
