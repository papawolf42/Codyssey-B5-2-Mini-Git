"""Commit hash display helper and internal prefix index."""


def short_hash(commit_hash, length=6):
    """Return the first length characters of commit_hash."""
    return commit_hash[:length]


def _split_leaf(existing, new_hash, depth):
    """Build nested dicts for two hashes until their characters differ."""
    branch = {}
    current = branch

    while existing[depth] == new_hash[depth]:
        same_char = new_hash[depth]
        child = {}
        current[same_char] = child
        current = child
        depth += 1

    current[existing[depth]] = existing
    current[new_hash[depth]] = new_hash
    return branch


class _TruncIndex:
    """Index unique, fixed-length commit hashes for O(prefix) lookup (internal use)."""

    def __init__(self):
        self.root = {}

    def add(self, commit_hash):
        """Insert a unique commit hash, splitting only where prefixes overlap.

        Caller must ensure commit_hash is not already indexed.
        """
        current = self.root

        for depth, char in enumerate(commit_hash):
            if char not in current:
                current[char] = commit_hash
                return

            entry = current[char]
            if isinstance(entry, str):
                current[char] = _split_leaf(entry, commit_hash, depth + 1)
                return
            else:
                current = entry

    def resolve(self, prefix):
        """Return the full commit hash matching prefix, or raise ValueError.

        Caller must ensure prefix is non-empty.
        """
        target = prefix.lower()
        current = self.root

        for char in target:
            if isinstance(current, str):
                break

            if char not in current:
                raise ValueError(f"Unknown commit: {prefix}")

            current = current[char]

        if isinstance(current, dict):
            raise ValueError(f"Ambiguous commit: {prefix}")

        if current.startswith(target):
            return current

        raise ValueError(f"Unknown commit: {prefix}")
