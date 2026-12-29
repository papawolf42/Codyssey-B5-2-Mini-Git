"""MiniGit repository logic and Commit model."""

import hashlib
from datetime import datetime

from mini_git.hash import _TruncIndex


class MiniGit:
    def __init__(self):
        self.user = None
        self.email = None
        self.commits: dict[str, Commit] = {}
        self.hash_index = _TruncIndex()
        self.branches = {}
        self.head = None
        self.branch = "main"# default is main
        self.ready = False

    def commit(self, message):
        if self.ready is False:
            raise ValueError("Repository not initialized. Run INIT <user_name> first.")

        if message.strip() == "":
            raise ValueError("Invalid args: commit message cannot be empty")

        parents = [self.head] if self.head is not None else []

        while 42:
            commit = Commit(message, parents, self.user, self.email)
            if commit.hash not in self.commits:
                break

        self.commits[commit.hash] = commit
        self.hash_index.add(commit.hash)
        self.head = commit.hash
        self.branches[self.branch] = commit.hash

    def init(self, user_name):
        """Set a non-blank user, mark the repository ready, and keep existing history."""
        if user_name.strip() == "":
            raise ValueError("Invalid args: user name cannot be empty")

        self.user = user_name
        self.ready = True

class Commit:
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
