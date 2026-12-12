"""Manual Linear Search and Binary Search implementations.

Time & Space Complexity:
    - linear_search:
        Time:  O(n) worst/average, O(1) best
        Space: O(k) for k returned matches
    - binary_search:
        Time:  O(log n) worst/average, O(1) best (input must be sorted by key)
        Space: O(1) iterative search
    - binary_search_all:
        Time:  O(log n + k) where k is the number of matches
        Space: O(k)
"""


def linear_search(items, target=None, key=None, predicate=None):
    """Scan items linearly and return a list of all matching records."""
    if items is None:
        raise ValueError("Input sequence cannot be None.")

    matches = []
    for item in items:
        if predicate is not None:
            if predicate(item):
                matches.append(item)
        else:
            val = key(item) if key is not None else item
            if val == target:
                matches.append(item)
    return matches


def binary_search(sorted_items, target, key=None):
    """Iterative binary search on sorted_items; returns index or -1."""
    if sorted_items is None:
        raise ValueError("Input sequence cannot be None.")

    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = key(sorted_items[mid]) if key is not None else sorted_items[mid]
        if mid_val == target:
            return mid
        if mid_val < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def binary_search_all(sorted_items, target, key=None):
    """Return all elements matching target in sorted_items using lower bound binary search."""
    if sorted_items is None:
        raise ValueError("Input sequence cannot be None.")
    if not sorted_items:
        return []

    left_idx = _lower_bound(sorted_items, target, key=key)
    if left_idx >= len(sorted_items):
        return []

    first_val = key(sorted_items[left_idx]) if key is not None else sorted_items[left_idx]
    if first_val != target:
        return []

    matches = []
    idx = left_idx
    n = len(sorted_items)
    while idx < n:
        val = key(sorted_items[idx]) if key is not None else sorted_items[idx]
        if val != target:
            break
        matches.append(sorted_items[idx])
        idx += 1
    return matches


def _lower_bound(sorted_items, target, key=None):
    """Return the first index where key(item) >= target."""
    low = 0
    high = len(sorted_items)
    while low < high:
        mid = (low + high) // 2
        mid_val = key(sorted_items[mid]) if key is not None else sorted_items[mid]
        if mid_val < target:
            low = mid + 1
        else:
            high = mid
    return low
