"""Manual Min-Heap (Priority Queue) implementation without using heapq.

Priority Convention:
    Lower numerical priority values represent higher urgency:
        0 = Critical, 1 = Emergency, 2 = Urgent, 3 = Normal
    Tie-Breaking Rule:
        Items compare via key(item) (defaulting to the item itself). When storing
        (priority, arrival_seq, payload) or providing a key returning (priority, arrival_seq),
        equal priorities are served in FIFO arrival order.

Time Complexity:
    - push(item):    O(log n)
    - pop():         O(log n)
    - peek():        O(1)
    - heapify():     O(n)
    - remove_where(): O(n)

Space Complexity:
    - O(n) for storing n elements in a complete binary tree array.
"""


class MinHeap:
    """Array-backed binary Min-Heap for priority-based emergency patient triage."""

    def __init__(self, key=None):
        self._data = []
        self._key = key if key is not None else (lambda x: x)

    def _less(self, i, j):
        """Return True if element at index i has strictly higher priority than index j."""
        return self._key(self._data[i]) < self._key(self._data[j])

    def _sift_up(self, index):
        """Restore min-heap invariant upward from index in O(log n) time."""
        while index > 0:
            parent = (index - 1) // 2
            if self._less(index, parent):
                self._data[index], self._data[parent] = self._data[parent], self._data[index]
                index = parent
            else:
                break

    def _sift_down(self, index):
        """Restore min-heap invariant downward from index in O(log n) time."""
        n = len(self._data)
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < n and self._less(left, smallest):
                smallest = left
            if right < n and self._less(right, smallest):
                smallest = right

            if smallest != index:
                self._data[index], self._data[smallest] = self._data[smallest], self._data[index]
                index = smallest
            else:
                break

    def push(self, item):
        """Insert an item into the min-heap in O(log n) time."""
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        """Remove and return the highest-priority (smallest key) item in O(log n) time."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty priority queue.")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        """Return the highest-priority item without removing it in O(1) time."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty priority queue.")
        return self._data[0]

    def remove_where(self, predicate):
        """Remove the first item matching predicate(item) and re-heapify in O(n) time."""
        for idx, item in enumerate(self._data):
            if predicate(item):
                last = self._data.pop()
                if idx < len(self._data):
                    self._data[idx] = last
                    self.heapify()
                return item
        return None

    def heapify(self):
        """Restore heap invariant bottom-up across the entire array in O(n) time."""
        n = len(self._data)
        for idx in range(n // 2 - 1, -1, -1):
            self._sift_down(idx)

    def is_empty(self):
        """Return True if the heap is empty."""
        return len(self._data) == 0

    def size(self):
        """Return the number of items in the heap."""
        return len(self._data)

    def clear(self):
        """Remove all items from the heap."""
        self._data = []

    def to_list(self):
        """Return a shallow copy of the internal heap elements."""
        return list(self._data)

    def __len__(self):
        return len(self._data)
