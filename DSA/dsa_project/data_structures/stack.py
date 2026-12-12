"""Manual Stack (LIFO) implementation using linked nodes.

Time Complexity:
    - push(item): O(1)
    - pop():      O(1)
    - peek():     O(1)
    - is_empty(): O(1)
    - size():     O(1)
    - to_list():  O(n)

Space Complexity:
    - O(n) where n is the number of items on the stack.
"""


class _StackNode:
    """Node representing an element in the linked stack."""

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node


class Stack:
    """LIFO Stack implemented manually for tracking recent actions and undo."""

    def __init__(self, max_size=None):
        if max_size is not None and max_size <= 0:
            raise ValueError("max_size must be positive when specified.")
        self._top = None
        self._size = 0
        self._max_size = max_size

    def push(self, item):
        """Push an item onto the top of the stack in O(1) time."""
        self._top = _StackNode(item, self._top)
        self._size += 1

        # If bounded, trim the oldest element at the bottom in O(max_size)
        if self._max_size is not None and self._size > self._max_size:
            current = self._top
            steps = 0
            while current is not None and steps < self._max_size - 1:
                current = current.next
                steps += 1
            if current is not None:
                current.next = None
            self._size = self._max_size

    def pop(self):
        """Remove and return the top item; raise IndexError if stack is empty."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack.")
        value = self._top.data
        self._top = self._top.next
        self._size -= 1
        return value

    def peek(self):
        """Return the top item without removing it; raise IndexError if empty."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty stack.")
        return self._top.data

    def is_empty(self):
        """Return True if the stack has no elements."""
        return self._size == 0

    def size(self):
        """Return the number of elements currently in the stack."""
        return self._size

    def clear(self):
        """Remove all elements from the stack."""
        self._top = None
        self._size = 0

    def to_list(self):
        """Return elements from top to bottom as a Python list."""
        result = []
        current = self._top
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size
