"""Manual Merge Sort and Quick Sort implementations (no Python sort() / sorted()).

Time & Space Complexity:
    - merge_sort:
        Time:  O(n log n) worst, average, and best cases (guaranteed)
        Space: O(n) auxiliary space for merging + O(log n) recursion stack
        Stable: Yes
    - quick_sort:
        Time:  O(n log n) average/best, O(n^2) worst case (mitigated by median-of-three pivot)
        Space: O(n) when returning a new sorted copy (or O(log n) average recursion depth)
        Stable: No
"""


def _extract_key(item, key):
    """Apply optional key extractor to an item."""
    return key(item) if key is not None else item


def _comes_before(left_key, right_key, reverse):
    """Compare two extracted keys according to ascending or descending order."""
    if reverse:
        return left_key > right_key
    return left_key < right_key


def merge_sort(items, key=None, reverse=False):
    """Sort a sequence stably using top-down Merge Sort and return a new list."""
    if items is None:
        raise ValueError("Input sequence cannot be None.")

    arr = list(items)
    n = len(arr)
    if n <= 1:
        return arr

    mid = n // 2
    left_half = merge_sort(arr[:mid], key=key, reverse=reverse)
    right_half = merge_sort(arr[mid:], key=key, reverse=reverse)
    return _merge(left_half, right_half, key=key, reverse=reverse)


def _merge(left, right, key=None, reverse=False):
    """Merge two sorted sublists into a single sorted list preserving stability."""
    merged = []
    i = 0
    j = 0
    len_left = len(left)
    len_right = len(right)

    while i < len_left and j < len_right:
        left_key = _extract_key(left[i], key)
        right_key = _extract_key(right[j], key)
        # Prefer left element on tie (not _comes_before(right, left)) to preserve stability
        if _comes_before(right_key, left_key, reverse):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1

    while i < len_left:
        merged.append(left[i])
        i += 1

    while j < len_right:
        merged.append(right[j])
        j += 1

    return merged


def quick_sort(items, key=None, reverse=False):
    """Sort a sequence using Quick Sort with median-of-three pivot selection."""
    if items is None:
        raise ValueError("Input sequence cannot be None.")

    arr = list(items)
    if len(arr) <= 1:
        return arr

    _quick_sort_inplace(arr, 0, len(arr) - 1, key=key, reverse=reverse)
    return arr


def _median_of_three_index(arr, low, high, key=None, reverse=False):
    """Select median of (low, mid, high) index to reduce worst-case pivot risk."""
    mid = (low + high) // 2
    a_val = _extract_key(arr[low], key)
    b_val = _extract_key(arr[mid], key)
    c_val = _extract_key(arr[high], key)

    # Order indices using _comes_before so the middle element becomes pivot
    if _comes_before(b_val, a_val, reverse):
        arr[low], arr[mid] = arr[mid], arr[low]
        a_val, b_val = b_val, a_val
    if _comes_before(c_val, a_val, reverse):
        arr[low], arr[high] = arr[high], arr[low]
        a_val, c_val = c_val, a_val
    if _comes_before(c_val, b_val, reverse):
        arr[mid], arr[high] = arr[high], arr[mid]
    return mid


def _partition(arr, low, high, key=None, reverse=False):
    """Lomuto partition around the median-of-three pivot."""
    pivot_idx = _median_of_three_index(arr, low, high, key=key, reverse=reverse)
    arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
    pivot_key = _extract_key(arr[high], key)

    store_idx = low
    for current_idx in range(low, high):
        current_key = _extract_key(arr[current_idx], key)
        if _comes_before(current_key, pivot_key, reverse):
            arr[store_idx], arr[current_idx] = arr[current_idx], arr[store_idx]
            store_idx += 1

    arr[store_idx], arr[high] = arr[high], arr[store_idx]
    return store_idx


def _quick_sort_inplace(arr, low, high, key=None, reverse=False):
    """Recursively sort subarray arr[low..high] using tail-call elimination on larger side."""
    while low < high:
        pivot_index = _partition(arr, low, high, key=key, reverse=reverse)
        # Recurse on smaller partition first to keep recursion stack O(log n)
        if pivot_index - low < high - pivot_index:
            _quick_sort_inplace(arr, low, pivot_index - 1, key=key, reverse=reverse)
            low = pivot_index + 1
        else:
            _quick_sort_inplace(arr, pivot_index + 1, high, key=key, reverse=reverse)
            high = pivot_index - 1
