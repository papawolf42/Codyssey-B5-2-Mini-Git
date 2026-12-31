"""Sorting utilities implemented without the standard sort API."""


def merge_sort(items, key):
    """Return a new list in ascending key order; equal keys keep their order."""
    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2

    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)

    return _merge(left, right, key)


def _merge(left, right, key):
    """Merge two sorted lists into one, taking from left first on ties."""
    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged
