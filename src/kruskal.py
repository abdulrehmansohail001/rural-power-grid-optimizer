class DisjointSet:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal(nodes, edges):
    """Return (mst_edges, total_cost). If the graph is disconnected,
    mst_edges will have fewer than len(nodes) - 1 edges."""
    ds = DisjointSet(nodes)
    mst, total = [], 0
    for cost, u, v in sorted(edges):
        if ds.union(u, v):
            mst.append((cost, u, v))
            total += cost
    return mst, round(total, 2)