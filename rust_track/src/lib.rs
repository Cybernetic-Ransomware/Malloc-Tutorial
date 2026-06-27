// Rust track — mirrors the Python curriculum step by step.
// Complete each Python step first, then implement the matching module here.

// Step 1: Bump allocator
pub mod bump {
    // TODO: implement BumpAllocator<const N: usize> with a [u8; N] backing array.
    // You will need a next_free: usize field and unsafe pointer arithmetic.
}

// Step 2: Alignment
pub mod alignment {
    // TODO: implement align_up(size: usize, align: usize) -> usize
    // Hint: (size + align - 1) & !(align - 1)
}

// Step 3: Block headers
pub mod block {
    // TODO: define a BlockHeader struct { size: usize, used: bool }
    // and lay it out in-band before each user payload.
}

// Step 4: Free list
pub mod free_list {
    // TODO: implement FreeListAllocator with malloc and free.
    // Store next-pointer inside the free block's payload bytes.
}

// Step 5: Allocation strategies
pub mod strategies {
    // TODO: define a Strategy trait and implement FirstFit, NextFit, BestFit.
}

// Step 6: Splitting
pub mod splitting {
    // TODO: split a free block when it is larger than the requested size.
}

// Step 7: Coalescing
pub mod coalescing {
    // TODO: merge adjacent free blocks on every free().
}

// Step 8: Fragmentation
pub mod fragmentation {
    // TODO: compute utilization and external fragmentation metrics.
}

// Step 9: Visualization
pub mod visualize {
    // TODO: format a heap snapshot as an ASCII map.
}
