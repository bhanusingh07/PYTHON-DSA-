"""Manual Hash Table implementation using Separate Chaining.

Time Complexity:
    - put(key, value): O(1) average, O(n) worst case (all keys collide or during resize)
    - get(key):        O(1) average, O(n) worst case
    - remove(key):     O(1) average, O(n) worst case
    - contains(key):   O(1) average, O(n) worst case
    - keys/values:     O(n + capacity)

Space Complexity:
    - O(n + capacity) for n stored entries across capacity buckets.
"""


class _HashNode:
    """Linked-list node stored inside a hash table bucket."""

    def __init__(self, key, value, next_node=None):
        self.key = key
        self.value = value
        self.next = next_node


class HashTable:
    """Dictionary-like hash table built manually with separate chaining and resizing."""

    def __init__(self, initial_capacity=16, load_factor_threshold=0.75):
        if initial_capacity <= 0:
            raise ValueError("initial_capacity must be a positive integer.")
        self._capacity = initial_capacity
        self._load_factor_threshold = load_factor_threshold
        self._buckets = [None] * self._capacity
        self._size = 0

    def _hash(self, key):
        """Compute a deterministic bucket index using polynomial rolling hash for strings."""
        text = str(key)
        hash_value = 0
        prime = 31
        for ch in text:
            hash_value = (hash_value * prime + ord(ch)) % self._capacity
        return hash_value

    def _rehash(self, new_capacity):
        """Resize bucket array and re-insert all entries in O(n + capacity) time."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [None] * self._capacity
        self._size = 0

        for head in old_buckets:
            current = head
            while current is not None:
                self.put(current.key, current.value)
                current = current.next

    def put(self, key, value):
        """Insert a new key-value pair or update an existing key."""
        if key is None:
            raise ValueError("HashTable key cannot be None.")

        if (self._size + 1) / self._capacity > self._load_factor_threshold:
            self._rehash(self._capacity * 2)

        index = self._hash(key)
        current = self._buckets[index]
        while current is not None:
            if current.key == key:
                current.value = value
                return
            current = current.next

        new_node = _HashNode(key, value, self._buckets[index])
        self._buckets[index] = new_node
        self._size += 1

    def get(self, key, default=None):
        """Retrieve value for key, or return default if not present."""
        if key is None:
            return default
        index = self._hash(key)
        current = self._buckets[index]
        while current is not None:
            if current.key == key:
                return current.value
            current = current.next
        return default

    def remove(self, key):
        """Delete key and return its value; raise KeyError if not found."""
        index = self._hash(key)
        current = self._buckets[index]
        prev = None
        while current is not None:
            if current.key == key:
                if prev is None:
                    self._buckets[index] = current.next
                else:
                    prev.next = current.next
                self._size -= 1
                return current.value
            prev = current
            current = current.next
        raise KeyError(f"Key not found: {key}")

    def contains(self, key):
        """Return True if key exists in the hash table."""
        if key is None:
            return False
        index = self._hash(key)
        current = self._buckets[index]
        while current is not None:
            if current.key == key:
                return True
            current = current.next
        return False

    def clear(self):
        """Remove all entries from the hash table."""
        self._buckets = [None] * self._capacity
        self._size = 0

    def keys(self):
        """Return a list of all stored keys."""
        result = []
        for head in self._buckets:
            current = head
            while current is not None:
                result.append(current.key)
                current = current.next
        return result

    def values(self):
        """Return a list of all stored values."""
        result = []
        for head in self._buckets:
            current = head
            while current is not None:
                result.append(current.value)
                current = current.next
        return result

    def items(self):
        """Return a list of (key, value) tuples."""
        result = []
        for head in self._buckets:
            current = head
            while current is not None:
                result.append((current.key, current.value))
                current = current.next
        return result

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self.contains(key)

    def __iter__(self):
        return iter(self.keys())
