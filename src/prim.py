import heapq


def prim(nodes, edges, start="Transformer"):
    """Return (mst_edges, total_cost) using a min-heap.
    If the graph is disconnected, only the part reachable
    from `start` is covered."""
    adj = {n: [] for n in nodes}
    for cost, u, v in edges:
        adj[u].append((cost, v))
        adj[v].append((cost, u))

    visited = {start}
    heap = [(cost, start, v) for cost, v in adj[start]]
    heapq.heapify(heap)
    mst, total = [], 0

    while heap and len(visited) < len(nodes):
        cost, u, v = heapq.heappop(heap)
        if v in visited:
            continue
        visited.add(v)
        mst.append((cost, u, v))
        total += cost
        for c, w in adj[v]:
            if w not in visited:
                heapq.heappush(heap, (c, v, w))

    return mst, round(total, 2)