"""MiniGit repository logic and Commit model."""

import functools
import hashlib
from datetime import datetime

from mini_git.graph import find_ancestors, shortest_path, topological_sort
from mini_git.hash import _TruncIndex, short_hash
from mini_git.index import InvertedIndex
from mini_git.sort import merge_sort


def _require_ready(func):
    """Ensure MiniGit is initialized before running a repository method."""

    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        if self.ready is False:
            raise ValueError("Repository not initialized. Run INIT <user_name> first.")
        return func(self, *args, **kwargs)

    return wrapper


def _require_not_empty(value, label):
    """Raise ValueError if value is empty or whitespace-only."""
    if value.strip() == "":
        raise ValueError(f"Invalid args: {label} cannot be empty")


def _format_search(commits):
    """Return search result text for commits."""
    if len(commits) == 0:
        return "No commits found."

    lines = [f"- {short_hash(c.hash)}: {c.message}" for c in commits]
    return f"Found {len(commits)} commit(s):\n\n" + "\n".join(lines)


class MiniGit:
    """As much Git as I could fit. But not bigGit."""

    def __init__(self):
        self.user = None
        self.email = None
        self.commits: dict[str, Commit] = {}
        self.hash_index = _TruncIndex()
        self.inverted_index = InvertedIndex()
        self.branches = {}
        self.head = None
        self.branch = None
        self.ready = False

    @_require_ready
    def commit(self, message):
        """Create a commit on the current branch and move HEAD to it."""
        _require_not_empty(message, "commit message")

        parents = [self.head] if self.head is not None else []

        return self._add_commit(message, parents)

    @_require_ready
    def merge(self, name):
        """Merge a branch into the current one with a two-parent commit."""
        _require_not_empty(name, "branch name")

        if name not in self.branches:
            raise ValueError(f"Unknown branch: {name}")

        if name == self.branch:
            raise ValueError("Cannot merge a branch into itself")

        target = self.branches[name]
        if target == self.head or target in find_ancestors(self.commits, self.head):
            return "Already up to date."

        return self._add_commit(f"Merge branch '{name}'", [self.head, target])

    def _add_commit(self, message, parents):
        """Store a new commit and move HEAD and the current branch to it."""
        while "Codyssey":
            commit = Commit(message, parents, self.user, self.email)
            if commit.hash not in self.commits:
                break

        self.commits[commit.hash] = commit
        self.hash_index.add(commit.hash)
        self.inverted_index.add(commit)
        self.head = commit.hash
        self.branches[self.branch] = commit.hash

        return f"[{self.branch} {short_hash(commit.hash)}] {message}"

    @_require_ready
    def create_branch(self, name):
        """Create a new branch pointing at the current HEAD commit."""
        _require_not_empty(name, "branch name")

        if self.head is None:
            raise ValueError("Cannot create branch before first commit")

        if name in self.branches:
            raise ValueError(f"Branch already exists: {name}")

        self.branches[name] = self.head

        return f"Created branch: {name}"

    @_require_ready
    def switch(self, name):
        """Switch the active branch and move HEAD to its tip commit."""
        _require_not_empty(name, "branch name")

        if name not in self.branches:
            raise ValueError(f"Unknown branch: {name}")

        self.branch = name
        self.head = self.branches[name]

        return f"Switched to branch: {self.branch}"

    @_require_ready
    def log(self, sort_by=None):
        """Return log text for all commits, parents first unless sort_by is given."""
        if sort_by is None:
            commits = [self.commits[h] for h in topological_sort(self.commits)]
        elif sort_by == "date":
            commits = merge_sort(list(self.commits.values()), lambda c: c.timestamp)
        elif sort_by == "author":
            commits = merge_sort(list(self.commits.values()), lambda c: c.author)
        else:
            raise ValueError("Invalid args: sort key must be date or author")

        if len(commits) == 0:
            return "No commits yet"

        lines = [
            f"commit {short_hash(c.hash)} ({c.author}, {c.timestamp:%Y-%m-%d %H:%M:%S})\n{c.message}"
            for c in commits
        ]
        return "\n".join(lines)

    @_require_ready
    def path(self, start, goal):
        """Return text for the shortest path between two commit hash prefixes."""
        _require_not_empty(start, "commit hash")
        _require_not_empty(goal, "commit hash")

        start_hash = self.hash_index.resolve(start)
        goal_hash = self.hash_index.resolve(goal)

        hashes = shortest_path(self.commits, start_hash, goal_hash)
        if hashes is None:
            return "No path"

        return "Path: " + " -> ".join([short_hash(h) for h in hashes])

    @_require_ready
    def ancestors(self, start):
        """Return text listing every ancestor of a commit, nearest first."""
        _require_not_empty(start, "commit hash")

        start_hash = self.hash_index.resolve(start)

        hashes = find_ancestors(self.commits, start_hash)
        if len(hashes) == 0:
            return "No ancestors"

        lines = [f"- {short_hash(h)}: {self.commits[h].message}" for h in hashes]
        return "\n".join(lines)

    @_require_ready
    def search_keyword(self, keywords):
        """Return search text for messages containing every word in keywords."""
        if len(keywords) == 0:
            raise ValueError("Invalid args: keyword cannot be empty")

        commits = [self.commits[h] for h in self.inverted_index.search_keyword(keywords)]
        return _format_search(commits)

    @_require_ready
    def search_author(self, author):
        """Return search text for commits created by author (case-insensitive)."""
        _require_not_empty(author, "author")
        commits = [self.commits[h] for h in self.inverted_index.search_author(author)]
        return _format_search(commits)

    def init(self, user_name):
        """Set a non-blank user, mark the repository ready, and keep existing history."""
        _require_not_empty(user_name, "user name")

        if self.branch is None:
            self.branch = "main"
            self.branches[self.branch] = None

        self.user = user_name
        self.ready = True

        return (
            "Initialized repository.\n"
            f"Current branch: {self.branch}\n"
            f"Current user: {self.user}"
        )

class Commit:
    """Store one commit's message, author, time, parents, and hash."""

    def __init__(self, message, parents, author, email):
        self.message = message
        self.author = author
        self.email = email
        self.timestamp = datetime.now()
        self.parents: list[str] | None = parents
        self.hash: str = self._cat_file()

    def _cat_file(self):
        """Generate a 64-character SHA-256 commit hash."""
        email = self.email if self.email is not None else ""
        potato = "\n".join([
            self.message,
            *self.parents,
            f"{self.author} <{email}> {self.timestamp}"
        ])
        return hashlib.sha256(potato.encode("utf-8")).hexdigest()
