import tkinter as tk
from tkinter import ttk, messagebox
from village import VILLAGE, build_edges
from kruskal import kruskal
from prim import prim

SCALE = 4              # pixels per meter
W, H = 720, 560
OX, OY = W // 2, H // 2


def to_px(p):
    return OX + p[0] * SCALE, OY - p[1] * SCALE


def to_m(x, y):
    return round((x - OX) / SCALE), round(-(y - OY) / SCALE)


class App:
    def __init__(self, root):
        root.title("Rural Power Grid Optimizer")
        self.nodes = dict(VILLAGE)
        self.failed = set()          # frozensets of failed wire endpoints
        self.mst = []
        self.candidates = []
        self.failed_edges = []

        self.canvas = tk.Canvas(root, width=W, height=H, bg="white")
        self.canvas.grid(row=0, column=0, padx=8, pady=8)
        self.canvas.bind("<Button-1>", self.add_house)

        panel = ttk.Frame(root)
        panel.grid(row=0, column=1, sticky="n", padx=8, pady=8)

        ttk.Label(panel, text="Max wire distance (m)").pack(anchor="w")
        self.max_dist = tk.StringVar(value="90")
        ttk.Entry(panel, textvariable=self.max_dist, width=12).pack(anchor="w")

        ttk.Label(panel, text="Cost per meter").pack(anchor="w", pady=(8, 0))
        self.rate = tk.StringVar(value="1.5")
        ttk.Entry(panel, textvariable=self.rate, width=12).pack(anchor="w")

        ttk.Label(panel, text="Algorithm").pack(anchor="w", pady=(8, 0))
        self.algo = tk.StringVar(value="Kruskal")
        ttk.Combobox(panel, textvariable=self.algo, values=["Kruskal", "Prim"],
                     state="readonly", width=10).pack(anchor="w")

        ttk.Button(panel, text="Compute wiring plan", command=self.compute).pack(fill="x", pady=(12, 2))
        ttk.Button(panel, text="Fail selected wire", command=self.fail_selected).pack(fill="x", pady=2)
        ttk.Button(panel, text="Restore all wires", command=self.restore).pack(fill="x", pady=2)
        ttk.Button(panel, text="Undo last house", command=self.undo_house).pack(fill="x", pady=2)
        ttk.Button(panel, text="Reset to default village", command=self.reset).pack(fill="x", pady=2)

        ttk.Label(panel, text="Chosen wires (select one)").pack(anchor="w", pady=(10, 0))
        self.listbox = tk.Listbox(panel, width=30, height=12, exportselection=False)
        self.listbox.pack()

        self.status = tk.StringVar(value="Click the map to add houses.")
        ttk.Label(panel, textvariable=self.status, wraplength=230, justify="left").pack(anchor="w", pady=8)

        ttk.Label(panel, text="Tip: click the map to add a house", foreground="gray").pack(anchor="w")
        self.compute()

    # ---------- actions ----------
    def add_house(self, event):
        x, y = to_m(event.x, event.y)
        n = 1
        while f"H{n}" in self.nodes:
            n += 1
        self.nodes[f"H{n}"] = (x, y)
        self.compute()

    def undo_house(self):
        houses = [k for k in self.nodes if k != "Transformer"]
        if houses:
            last = max(houses, key=lambda s: int(s[1:]))
            del self.nodes[last]
            self.failed = {f for f in self.failed if last not in f}
            self.compute()

    def reset(self):
        self.nodes = dict(VILLAGE)
        self.failed.clear()
        self.compute()

    def restore(self):
        self.failed.clear()
        self.compute()

    def fail_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Select a wire", "Select a wire in the list first.")
            return
        _, u, v = self.mst[sel[0]]
        self.failed.add(frozenset((u, v)))
        self.compute()

    def compute(self):
        try:
            max_d = float(self.max_dist.get())
            rate = float(self.rate.get())
        except ValueError:
            messagebox.showerror("Input error", "Distance and cost per meter must be numbers.")
            return

        all_edges = build_edges(self.nodes, max_d, rate)
        self.candidates = [e for e in all_edges if frozenset((e[1], e[2])) not in self.failed]
        self.failed_edges = [e for e in all_edges if frozenset((e[1], e[2])) in self.failed]

        base_mst, base_total = kruskal(self.nodes, all_edges)
        base_ok = len(base_mst) == len(self.nodes) - 1

        algo = prim if self.algo.get() == "Prim" else kruskal
        self.mst, total = algo(self.nodes, self.candidates)

        self.listbox.delete(0, tk.END)
        for cost, u, v in self.mst:
            self.listbox.insert(tk.END, f"{u} - {v}: {cost}")

        # which houses can still be reached from the transformer?
        adj = {n: [] for n in self.nodes}
        for _, u, v in self.mst:
            adj[u].append(v)
            adj[v].append(u)
        seen, stack = {"Transformer"}, ["Transformer"]
        while stack:
            for w in adj[stack.pop()]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        unpowered = sorted(set(self.nodes) - seen)

        if unpowered:
            self.status.set(f"NOT CONNECTED. No power: {', '.join(unpowered)}.\n"
                            f"Try a larger max distance.")
        else:
            msg = f"{self.algo.get()}: {len(self.mst)} wires, total cost {total}"
            if self.failed and base_ok:
                msg += f"\nIncrease vs. no failures: {round(total - base_total, 2)}"
            self.status.set(msg)
        self.draw(unpowered)

    # ---------- drawing ----------
    def draw(self, unpowered):
        c = self.canvas
        c.delete("all")
        c.create_line(0, OY, W, OY, fill="#eee")
        c.create_line(OX, 0, OX, H, fill="#eee")

        for _, u, v in self.candidates:
            c.create_line(*to_px(self.nodes[u]), *to_px(self.nodes[v]), fill="#ddd")
        for _, u, v in self.failed_edges:
            c.create_line(*to_px(self.nodes[u]), *to_px(self.nodes[v]),
                          fill="red", dash=(4, 4), width=2)
        for cost, u, v in self.mst:
            (x1, y1), (x2, y2) = to_px(self.nodes[u]), to_px(self.nodes[v])
            c.create_line(x1, y1, x2, y2, fill="royalblue", width=3)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2 - 8, text=str(cost),
                          fill="#333", font=("Arial", 8))

        for name, p in self.nodes.items():
            x, y = to_px(p)
            if name == "Transformer":
                c.create_rectangle(x - 9, y - 9, x + 9, y + 9, fill="gold", outline="black")
            else:
                fill = "#ffb3b3" if name in unpowered else "white"
                c.create_oval(x - 7, y - 7, x + 7, y + 7, fill=fill, outline="black")
            c.create_text(x + 12, y - 12, text=name, font=("Arial", 9))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()