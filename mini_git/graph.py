"""Graph traversal and topological sort utilities for commits."""


def build_graph(commits, direction):
    """Return an adjacency dict following 'children', 'parents', or 'both'."""
    if direction not in ("children", "parents", "both"):
        raise ValueError(f"Unknown direction: {direction!r}")

    graph = {commit_hash: [] for commit_hash in commits}

    for commit_hash, commit in commits.items():
        for parent in commit.parents:
            if parent not in commits:
                continue

            if direction in ("children", "both"):
                graph[parent].append(commit_hash)

            if direction in ("parents", "both"):
                graph[commit_hash].append(parent)

    return graph
