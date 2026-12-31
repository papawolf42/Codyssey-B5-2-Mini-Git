"""Graph traversal and topological sort utilities for commits."""

from collections import deque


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


def topological_sort(commits):
    """Return commit hashes ordered with parents before children."""
    children = build_graph(commits, "children")
    in_degree = {commit_hash: 0 for commit_hash in commits}

    for child_hashes in children.values():
        for child_hash in child_hashes:
            in_degree[child_hash] += 1

    queue = deque()
    for commit_hash, degree in in_degree.items():
        if degree == 0:
            queue.append(commit_hash)

    order = []
    while queue:
        current = queue.popleft()
        order.append(current)

        for child_hash in children[current]:
            in_degree[child_hash] -= 1
            if in_degree[child_hash] == 0:
                queue.append(child_hash)

    if len(order) != len(commits):
        raise ValueError("Cycle detected in commit graph")

    return order
