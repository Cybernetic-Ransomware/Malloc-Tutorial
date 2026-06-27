import struct

WORD_SIZE = 8    # bytes — natural alignment unit
HEADER_SIZE = 2 * WORD_SIZE  # size field (8B) + used field (8B)
FOOTER_SIZE = WORD_SIZE      # boundary tag: one word storing payload size

OFFSET_USED = WORD_SIZE  # offset within header: 1 = allocated, 0 = free


def align_up(size: int) -> int:
    """Round size up to the nearest multiple of WORD_SIZE.
    """
    if (r := size % WORD_SIZE) != 0:
        return size - r + WORD_SIZE
    return size


class Heap:
    """Fixed-size simulated heap backed by a single bytearray.

    All allocator logic works in terms of *offsets* into this buffer, which
    correspond to addresses in a real allocator.
    """

    def __init__(self, capacity: int) -> None:
        self._data = bytearray(capacity)

    @property
    def capacity(self) -> int:
        return len(self._data)

    def read_byte(self, offset: int) -> int:
        return self._data[offset]

    def write_byte(self, offset: int, value: int) -> None:
        self._data[offset] = value & 0xFF

    def read_word(self, offset: int) -> int:
        """Read WORD_SIZE bytes as an unsigned integer (little-endian)."""
        return struct.unpack_from("<Q", self._data, offset)[0]

    def write_word(self, offset: int, value: int) -> None:
        """Write WORD_SIZE bytes as an unsigned integer (little-endian)."""
        struct.pack_into("<Q", self._data, offset, value)

    def slice(self, offset: int, size: int) -> memoryview:
        """Live memoryview into the buffer — useful for reading user data."""
        return memoryview(self._data)[offset : offset + size]

    def raw(self) -> bytearray:
        return self._data
