"""Manual Queue (FIFO) implementation using a singly linked list with head/tail pointers.

Time Complexity:
    - enqueue(item):  O(1)
    - dequeue():      O(1)
    - peek():         O(1)
    - is_empty():     O(1)
    - size():         O(1)
    - to_list():      O(n)
    - remove_where(): O(n)

Space Complexity:
    - O(n) where n is the number of queued elements.
"""


class _QueueNode:
    """Node representing an item in the FIFO queue."""

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node


class Queue:
    """FIFO Queue implemented manually for normal patient waiting lines."""

    def __init__(self):
        self._front = None
        self._rear = None
        self._size = 0

    def enqueue(self, item):
        """Add an item to the rear of the queue in O(1) time."""
        node = _QueueNode(item)
        if self._rear is None:
            self._front = node
            self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self):
        """Remove and return the front item in O(1) time; raise IndexError if empty."""
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty queue.")
        value = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return value

    def peek(self):
        """Return the front item without removing it; raise IndexError if empty."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty queue.")
        return self._front.data

    def remove_where(self, predicate):
        """Remove the first item matching predicate(item) and return it, or None."""
        current = self._front
        prev = None
        while current is not None:
            if predicate(current.data):
                if prev is None:
                    self._front = current.next
                else:
                    prev.next = current.next
                if current is self._rear:
                    self._rear = prev
                self._size -= 1
                return current.data
            prev = current
            current = current.next
        return None

    def is_empty(self):
        """Return True if the queue has no elements."""
        return self._size == 0

    def size(self):
        """Return the number of items in the queue."""
        return self._size

    def clear(self):
        """Remove all items from the queue."""
        self._front = None
        self._rear = None
        self._size = 0

    def to_list(self):
        """Return queued items from front to rear as a list."""
        result = []
        current = self._front
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size
