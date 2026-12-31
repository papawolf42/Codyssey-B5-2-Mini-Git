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


def shortest_path(commits, start, goal):
    """Return the shortest undirected path, or None if unreachable.

    Ties go to the smallest path in hash order; hashes must share one length.
    """
    graph = build_graph(commits, "both")
    distance = {goal: 0}

    queue = deque([goal])
    while queue:
        current = queue.popleft()

        for neighbor in graph[current]:
            if neighbor not in distance:
                distance[neighbor] = distance[current] + 1
                queue.append(neighbor)

    if start not in distance:
        return None

    path = [start]
    current = start
    while current != goal:
        closest = None
        for neighbor in graph[current]:
            if distance[neighbor] == distance[current] - 1:
                if closest is None or neighbor < closest:
                    closest = neighbor

        path.append(closest)
        current = closest

    return path


def find_ancestors(commits, start):
    """Return every ancestor of start, nearest first, excluding start."""
    parents = build_graph(commits, "parents")
    visited = {start}

    order = []
    queue = deque([start])
    while queue:
        current = queue.popleft()

        for parent in parents[current]:
            if parent not in visited:
                visited.add(parent)
                order.append(parent)
                queue.append(parent)

    return order
