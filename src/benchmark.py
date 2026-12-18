import random
import time
from kruskal import kruskal
from prim import prim
from village import build_edges


def random_village(n, seed=42, size=None):
    """Generate n houses at random coordinates, plus a Transformer."""
    random.seed(seed)
    size = size or int(n ** 0.5 * 60)
    nodes = {"Transformer": (size // 2, size // 2)}
    for i in range(1, n + 1):
        nodes[f"H{i}"] = (random.randint(0, size), random.randint(0, size))
    return nodes


def time_it(fn, *args, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        result = fn(*args)
        best = min(best, time.perf_counter() - t)
    return result, best


def run_benchmark(sizes=(10, 50, 100, 300, 600)):
    print(f"{'Houses':>7}{'Edges':>8}{'Kruskal (ms)':>15}{'Prim (ms)':>12}{'Same cost':>11}")
    print("-" * 53)
    for n in sizes:
        nodes = random_village(n)
        edges = build_edges(nodes, max_dist=int(n ** 0.5 * 60))
        (k_mst, k_total), k_time = time_it(kruskal, nodes, edges)
        (p_mst, p_total), p_time = time_it(prim, nodes, edges)
        same = abs(k_total - p_total) < 0.01
        print(f"{n:>7}{len(edges):>8}{k_time*1000:>15.2f}{p_time*1000:>12.2f}{str(same):>11}")


if __name__ == "__main__":
    run_benchmark()