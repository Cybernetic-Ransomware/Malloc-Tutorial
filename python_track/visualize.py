"""Step 9: ASCII heap visualizer."""
from python_track.heap import Heap, HEADER_SIZE, FOOTER_SIZE, OFFSET_USED, WORD_SIZE


def render_heap(heap: Heap, next_free: int, width: int = 64) -> str:
    """Return an annotated ASCII map of the heap state.

    Each character represents one WORD_SIZE-byte word:
      H — header word (size field or used flag)
      A — allocated payload word
      . — free payload word
      _ — unallocated (past next_free watermark)

    Example output (width=32):
      HH.........HHAAAAAAAA______
    """
    chars: list[str] = []
    offset = 0
    while offset < next_free:
        size = heap.read_word(offset)
        used = heap.read_word(offset + OFFSET_USED)

        chars += ["H"] * (HEADER_SIZE // WORD_SIZE)
        chars += ["A" if used else "."] * (size // WORD_SIZE)
        chars += ["F"]

        offset += HEADER_SIZE + size + FOOTER_SIZE

    words_total = heap.capacity // WORD_SIZE
    words_committed = next_free // WORD_SIZE
    chars += ["_"] * (words_total - words_committed)

    line = "".join(chars)
    return "\n".join(line[i : i + width] for i in range(0, len(line), width))
