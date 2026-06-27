"""Fragmentation + visualization demo (Steps 8-9).

Run with:  python -m python_track.demo
"""
from python_track.heap import Heap, HEADER_SIZE
from python_track.allocator import FreeListAllocator
from python_track.fragmentation import heap_stats, utilization, external_frag_ratio
from python_track.visualize import render_heap


def _report(label: str, al: FreeListAllocator) -> None:
    stats = heap_stats(al.heap, al.next_free)
    frag = external_frag_ratio(al.heap, al.next_free)
    util = utilization(al.heap, al.next_free)
    print(f"\n-- {label}")
    print(f"   {render_heap(al.heap, al.next_free, width=48)}")
    print(f"   allocated={stats['allocated']}B  free={stats['free']}B  "
          f"largest_free={stats['largest_free']}B")
    print(f"   utilization={util:.0%}  external_frag={frag:.2f}")


def run() -> None:
    heap = Heap(256)
    al = FreeListAllocator(heap)

    ptrs = [al.malloc(8) for _ in range(6)]
    _report("6 blocks allocated", al)

    al.free(ptrs[1])
    al.free(ptrs[3])
    al.free(ptrs[5])
    _report("freed blocks 1, 3, 5 (alternating — worst-case fragmentation)", al)

    result = al.malloc(16)
    status = f"offset {result}" if result is not None else "OOM"
    _report(f"malloc(16) after fragmentation -> {status}", al)

    al.free(ptrs[4])
    _report("freed block 4 (adjacent to 5 — forward coalesce triggers)", al)

    result2 = al.malloc(16)
    status2 = f"offset {result2}" if result2 is not None else "OOM"
    _report(f"malloc(16) after coalescing -> {status2}", al)


if __name__ == "__main__":
    run()
