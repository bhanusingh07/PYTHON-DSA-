"""Manual Linear Search and Binary Search implementations.

Time & Space Complexity:
    - linear_search:
        Time:  O(n) worst/average, O(1) best
        Space: O(k) for k returned matches (O(1) for single match)
    - binary_search:
        Time:  O(log n) worst/average, O(1) best (requires sorted input)
        Space: O(1) iterative implementation
    - binary_search_all:
        Time:  O(log n + k) where k is the number of matching records
        Space: O(k)
"""


def linear_search(items, target=None, key=None, predicate=None):
    """Search a sequence linearly and return all matching items.

    Supports either a custom predicate(item) -> bool or matching key(item) == target.
    """
    if items is None:
        raise ValueError("Input sequence cannot be None.")

    matches = []
    for item in items:
        if predicate is not None:
            if predicate(item):
                matches.append(item)
        else:
            item_val = key(item) if key is not None else item
            if item_val == target:
                matches.append(item)
    return matches


def binary_search(sorted_items, target, key=None):
    """Perform iterative binary search on sorted_items; return matching index or -1."""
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
    """Return all items equal to target in a sorted sequence using binary search bounds."""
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
    """Find the leftmost index where key(item) >= target."""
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
