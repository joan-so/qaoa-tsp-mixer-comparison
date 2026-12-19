"""Elementary swaps of positions in tours with city zero fixed."""
from collections import deque
from itertools import combinations, permutations
from statistics import mean


def swap(route, i, j):
    result = list(route)
    result[i], result[j] = result[j], result[i]
    return tuple(result)


def route_graph(n, local=False):
    if n < 3:
        raise ValueError("Calen almenys tres ciutats")
    positions = range(1, n)
    pairs = [(i, j) for i, j in combinations(positions, 2) if not local or j == i + 1]
    routes = ((0,) + tail for tail in permutations(positions))
    return {r: tuple(swap(r, i, j) for i, j in pairs) for r in routes}


def distances(graph, start):
    steps = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for other in graph[node]:
            if other not in steps:
                steps[other] = steps[node] + 1
                queue.append(other)
    if len(steps) != len(graph):
        raise ValueError("Graf desconnectat")
    return steps


def edges(graph):
    return [(u, v) for u, neighbors in graph.items() for v in neighbors if u < v]


def metrics(graph):
    paths = [d for u in graph for v, d in distances(graph, u).items() if u != v]
    degrees = {len(neighbors) for neighbors in graph.values()}
    if len(degrees) != 1:
        raise ValueError("S’esperava un graf regular")
    return dict(nodes=len(graph), edges=len(edges(graph)), degree=degrees.pop(),
                diameter=max(paths), mean_distance=mean(paths))
