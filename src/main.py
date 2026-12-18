from village import VILLAGE, build_edges
from kruskal import kruskal
from prim import prim

edges = build_edges(VILLAGE)

k_mst, k_total = kruskal(VILLAGE, edges)
p_mst, p_total = prim(VILLAGE, edges)

print(f"Possible wires: {len(edges)}\n")

print(f"Kruskal: {len(k_mst)} wires, total cost {k_total}")
for cost, u, v in k_mst:
    print(f"  {u} - {v}: {cost}")

print(f"\nPrim:    {len(p_mst)} wires, total cost {p_total}")
for cost, u, v in p_mst:
    print(f"  {u} - {v}: {cost}")

print("\nSame total cost?", k_total == p_total)

from analysis import failure_analysis, print_failure_report

print("\n--- Edge failure analysis ---")
report = failure_analysis(VILLAGE, edges, k_mst, k_total)
print_failure_report(report)