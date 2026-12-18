import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from village import VILLAGE, build_edges
from kruskal import kruskal
from prim import prim
from analysis import failure_analysis
from benchmark import random_village


class TestMST(unittest.TestCase):
    def test_known_triangle(self):
        nodes = ["A", "B", "C"]
        edges = [(1, "A", "B"), (2, "B", "C"), (3, "A", "C")]
        _, k_total = kruskal(nodes, edges)
        _, p_total = prim(nodes, edges, start="A")
        self.assertEqual(k_total, 3)
        self.assertEqual(p_total, 3)

    def test_village_has_n_minus_1_edges(self):
        edges = build_edges(VILLAGE)
        k_mst, _ = kruskal(VILLAGE, edges)
        p_mst, _ = prim(VILLAGE, edges)
        self.assertEqual(len(k_mst), len(VILLAGE) - 1)
        self.assertEqual(len(p_mst), len(VILLAGE) - 1)

    def test_kruskal_equals_prim_on_village(self):
        edges = build_edges(VILLAGE)
        _, k_total = kruskal(VILLAGE, edges)
        _, p_total = prim(VILLAGE, edges)
        self.assertAlmostEqual(k_total, p_total, places=2)

    def test_kruskal_equals_prim_on_random_graphs(self):
        for seed in range(5):
            nodes = random_village(30, seed=seed)
            edges = build_edges(nodes, max_dist=10**6)  # fully connected
            _, k_total = kruskal(nodes, edges)
            _, p_total = prim(nodes, edges)
            self.assertAlmostEqual(k_total, p_total, places=2)

    def test_disconnected_graph(self):
        nodes = ["A", "B", "C", "D"]
        edges = [(1, "A", "B"), (1, "C", "D")]  # two separate islands
        k_mst, _ = kruskal(nodes, edges)
        self.assertLess(len(k_mst), len(nodes) - 1)

    def test_failure_of_bridge_disconnects(self):
        nodes = ["A", "B", "C"]
        edges = [(1, "A", "B"), (2, "B", "C")]  # path: both wires are bridges
        mst, total = kruskal(nodes, edges)
        report = failure_analysis(nodes, edges, mst, total)
        self.assertTrue(all(r["disconnected"] for r in report))

    def test_failure_with_backup_route_increases_cost(self):
        nodes = ["A", "B", "C"]
        edges = [(1, "A", "B"), (2, "B", "C"), (5, "A", "C")]
        mst, total = kruskal(nodes, edges)
        report = failure_analysis(nodes, edges, mst, total)
        # removing A-B forces the 5-cost wire: new total 7, increase 4
        r = next(x for x in report if set(x["edge"]) == {"A", "B"})
        self.assertFalse(r["disconnected"])
        self.assertEqual(r["increase"], 4)


if __name__ == "__main__":
    unittest.main()
    