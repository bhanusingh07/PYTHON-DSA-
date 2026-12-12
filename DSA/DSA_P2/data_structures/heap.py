"""Manual Binary Heap implementations (MinHeap & MaxHeap) without heapq.

Time Complexity:
    - push(item):    O(log n)
    - pop():         O(log n)
    - peek():        O(1)
    - heapify():     O(n)
    - remove_where(): O(n)

Space Complexity:
    - O(n) for storing n elements in a complete binary tree array.
"""


class _BinaryHeap:
    """Shared array-backed binary heap parameterized by comparator orientation."""

    def __init__(self, key=None, is_max=False):
        self._data = []
        self._key = key if key is not None else (lambda x: x)
        self._is_max = is_max

    def _has_higher_priority(self, i, j):
        """Return True if index i should appear above index j in the heap."""
        key_i = self._key(self._data[i])
        key_j = self._key(self._data[j])
        if self._is_max:
            return key_i > key_j
        return key_i < key_j

    def _sift_up(self, index):
        """Restore heap property upward from index in O(log n) time."""
        while index > 0:
            parent = (index - 1) // 2
            if self._has_higher_priority(index, parent):
                self._data[index], self._data[parent] = self._data[parent], self._data[index]
                index = parent
            else:
                break

    def _sift_down(self, index):
        """Restore heap property downward from index in O(log n) time."""
        n = len(self._data)
        while True:
            best = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < n and self._has_higher_priority(left, best):
                best = left
            if right < n and self._has_higher_priority(right, best):
                best = right

            if best != index:
                self._data[index], self._data[best] = self._data[best], self._data[index]
                index = best
            else:
                break

    def push(self, item):
        """Insert an element into the heap in O(log n) time."""
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        """Remove and return the root element in O(log n) time; raise IndexError if empty."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty heap.")
        root = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return root

    def peek(self):
        """Return the root element without removing it in O(1) time."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty heap.")
        return self._data[0]

    def heapify(self):
        """Rebuild the heap bottom-up in O(n) time."""
        n = len(self._data)
        for idx in range(n // 2 - 1, -1, -1):
            self._sift_down(idx)

    def remove_where(self, predicate):
        """Remove the first matching element and restore heap invariant in O(n) time."""
        for idx, item in enumerate(self._data):
            if predicate(item):
                last = self._data.pop()
                if idx < len(self._data):
                    self._data[idx] = last
                    self.heapify()
                return item
        return None

    def is_empty(self):
        """Return True if the heap contains no items."""
        return len(self._data) == 0

    def size(self):
        """Return the number of items in the heap."""
        return len(self._data)

    def clear(self):
        """Remove all items from the heap."""
        self._data = []

    def to_list(self):
        """Return a shallow copy of internal heap elements."""
        return list(self._data)

    def __len__(self):
        return len(self._data)


class MinHeap(_BinaryHeap):
    """Min-Heap used for identifying lowest-stock items needing replenishment."""

    def __init__(self, key=None):
        super().__init__(key=key, is_max=False)


class MaxHeap(_BinaryHeap):
    """Max-Heap used for extracting top-selling products efficiently."""

    def __init__(self, key=None):
        super().__init__(key=key, is_max=True)
