import os
import matplotlib.pyplot as plt
from village import VILLAGE, build_edges
from kruskal import kruskal
from analysis import failure_analysis


def plot_network(nodes, edges, mst, critical=None, save_path=None):
    fig, ax = plt.subplots(figsize=(9, 7))

    # all possible wires (faint)
    for _, u, v in edges:
        (x1, y1), (x2, y2) = nodes[u], nodes[v]
        ax.plot([x1, x2], [y1, y2], color="lightgray", linewidth=0.8, zorder=1)

    # chosen wires
    for _, u, v in mst:
        (x1, y1), (x2, y2) = nodes[u], nodes[v]
        is_critical = critical and {u, v} == set(critical)
        ax.plot([x1, x2], [y1, y2],
                color="red" if is_critical else "royalblue",
                linewidth=3.5 if is_critical else 2, zorder=2)

    # houses and transformer
    for name, (x, y) in nodes.items():
        if name == "Transformer":
            ax.scatter(x, y, s=250, c="gold", edgecolors="black", marker="s", zorder=3)
        else:
            ax.scatter(x, y, s=120, c="white", edgecolors="black", zorder=3)
        ax.annotate(name, (x, y), textcoords="offset points", xytext=(8, 8), fontsize=9)

    ax.set_title("Village wiring plan (blue = MST, red = most critical wire)")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    edges = build_edges(VILLAGE)
    mst, total = kruskal(VILLAGE, edges)
    report = failure_analysis(VILLAGE, edges, mst, total)
    critical = report[0]["edge"]

    out = os.path.join(os.path.dirname(__file__), "..", "report", "network.png")
    plot_network(VILLAGE, edges, mst, critical=critical, save_path=out)