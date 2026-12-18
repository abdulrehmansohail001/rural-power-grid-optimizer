from kruskal import kruskal


def failure_analysis(nodes, edges, base_mst, base_total):
    """For each edge in the MST, remove it from the graph and recompute.
    Returns a list of dicts sorted by cost increase (most critical first)."""
    results = []
    for cost, u, v in base_mst:
        remaining = [e for e in edges if not (e[1] == u and e[2] == v)
                     and not (e[1] == v and e[2] == u)]
        new_mst, new_total = kruskal(nodes, remaining)
        disconnected = len(new_mst) < len(nodes) - 1
        results.append({
            "edge": (u, v),
            "old_cost": cost,
            "new_total": None if disconnected else new_total,
            "increase": None if disconnected else round(new_total - base_total, 2),
            "disconnected": disconnected,
        })
    # disconnected edges first, then by largest increase
    results.sort(key=lambda r: (not r["disconnected"], -(r["increase"] or 0)))
    return results


def print_failure_report(results):
    print(f"{'Failed wire':<22}{'Wire cost':>10}{'New total':>12}{'Increase':>10}")
    print("-" * 54)
    for r in results:
        name = f"{r['edge'][0]} - {r['edge'][1]}"
        if r["disconnected"]:
            print(f"{name:<22}{r['old_cost']:>10}{'DISCONNECTED':>22}")
        else:
            print(f"{name:<22}{r['old_cost']:>10}{r['new_total']:>12}{r['increase']:>10}")