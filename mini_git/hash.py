"""Commit hash display helper."""


def short_hash(commit_hash, length=6):
    """Return the first length characters of commit_hash."""
    return commit_hash[:length]
