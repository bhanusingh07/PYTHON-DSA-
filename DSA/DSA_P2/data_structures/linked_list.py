"""Manual Singly Linked List implementation for order & stock movement history.

Time Complexity:
    - append(data):   O(1) using tail pointer
    - prepend(data):  O(1)
    - pop_last():     O(n)
    - find(pred):     O(n)
    - delete(pred):   O(n)
    - to_list():      O(n)

Space Complexity:
    - O(n) where n is the number of historical records.
"""


class ListNode:
    """Node in a singly linked list."""

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node


class SinglyLinkedList:
    """Singly linked list maintaining chronological order and stock movement history."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def append(self, data):
        """Append a record to the tail of the linked list in O(1) time."""
        node = ListNode(data)
        if self._head is None:
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def prepend(self, data):
        """Insert a record at the head of the linked list in O(1) time."""
        node = ListNode(data, self._head)
        self._head = node
        if self._tail is None:
            self._tail = node
        self._size += 1

    def pop_last(self):
        """Remove and return the last record in O(n) time; raise IndexError if empty."""
        if self._head is None:
            raise IndexError("Cannot pop from an empty linked list.")
        if self._head is self._tail:
            data = self._head.data
            self._head = None
            self._tail = None
            self._size = 0
            return data

        current = self._head
        while current.next is not self._tail:
            current = current.next
        data = self._tail.data
        current.next = None
        self._tail = current
        self._size -= 1
        return data

    def find(self, predicate):
        """Return the first record matching predicate(data), or None."""
        current = self._head
        while current is not None:
            if predicate(current.data):
                return current.data
            current = current.next
        return None

    def delete(self, predicate):
        """Delete the first record matching predicate(data); return True if removed."""
        current = self._head
        prev = None
        while current is not None:
            if predicate(current.data):
                if prev is None:
                    self._head = current.next
                else:
                    prev.next = current.next
                if current is self._tail:
                    self._tail = prev
                self._size -= 1
                return True
            prev = current
            current = current.next
        return False

    def clear(self):
        """Remove all nodes from the linked list."""
        self._head = None
        self._tail = None
        self._size = 0

    def is_empty(self):
        """Return True if the linked list is empty."""
        return self._size == 0

    def size(self):
        """Return the number of nodes in the linked list."""
        return self._size

    def to_list(self):
        """Return all stored records from head to tail."""
        result = []
        current = self._head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size

    def __iter__(self):
        current = self._head
        while current is not None:
            yield current.data
            current = current.next
