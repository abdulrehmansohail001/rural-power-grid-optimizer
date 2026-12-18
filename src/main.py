from village import VILLAGE, build_edges
from kruskal import kruskal

edges = build_edges(VILLAGE)
mst, total = kruskal(VILLAGE, edges)

print(f"Possible wires: {len(edges)}")
print(f"Wires chosen:   {len(mst)} (need {len(VILLAGE) - 1})")
print(f"Total cost:     {total}")
for cost, u, v in mst:
    print(f"  {u} - {v}: {cost}")