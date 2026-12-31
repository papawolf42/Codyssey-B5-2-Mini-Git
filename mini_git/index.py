"""Inverted index for keyword and author commit lookups."""


class InvertedIndex:
    """Map normalized keywords and authors to lists of commit hashes."""

    def __init__(self):
        self.keywords: dict[str, list[str]] = {}
        self.authors: dict[str, list[str]] = {}

    def add(self, commit):
        """Index a commit by its message keywords and author name."""
        for word in set(commit.message.lower().split()):
            if word not in self.keywords:
                self.keywords[word] = []
            self.keywords[word].append(commit.hash)

        author_key = commit.author.lower()
        if author_key not in self.authors:
            self.authors[author_key] = []
        self.authors[author_key].append(commit.hash)

    def search_keyword(self, keywords):
        """Return commit hashes matching every word in keywords (case-insensitive).

        Caller must ensure keywords has at least one word.
        """
        matches = list(self.keywords.get(keywords[0].lower(), []))

        for word in keywords[1:]:
            hashes = set(self.keywords.get(word.lower(), []))
            matches = [h for h in matches if h in hashes]

        return matches

    def search_author(self, author):
        """Return commit hashes matching author (case-insensitive)."""
        return list(self.authors.get(author.lower(), []))
