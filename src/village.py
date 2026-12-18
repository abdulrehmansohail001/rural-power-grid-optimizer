import math

RATE_PER_METER = 1.5  # cost units per meter of wire

# name -> (x, y) in meters. The transformer is the power source.
VILLAGE = {
    "Transformer": (0, 0),
    "H1": (40, 15),
    "H2": (70, -20),
    "H3": (30, 60),
    "H4": (90, 40),
    "H5": (-30, 45),
    "H6": (-55, -10),
    "H7": (20, -55),
    "H8": (110, -10),
    "H9": (60, 85),
    "H10": (-60, 70),
}


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def build_edges(nodes, max_dist=90, rate=RATE_PER_METER):
    """Return a list of (cost, u, v) for every pair within max_dist."""
    names = list(nodes)
    edges = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            d = distance(nodes[names[i]], nodes[names[j]])
            if d <= max_dist:
                edges.append((round(d * rate, 2), names[i], names[j]))
    return edges