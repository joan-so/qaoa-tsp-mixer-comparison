"""Compare complete and adjacent swaps for the ten archived TSP instances."""
import csv
import json
from math import cos, sin, pi
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analysis.connectivity import distances, edges, metrics, route_graph
from src.tsp import distance_matrix, exact_tsp, generate_instance, route_cost

ROOT = Path(__file__).resolve().parents[1]
START = (0, 1, 2, 3)
GRAPHS = {"Complet": route_graph(4), "Local": route_graph(4, local=True)}


def analyze(seed):
    matrix = distance_matrix(generate_instance(4, seed))
    optimum, best = exact_tsp(matrix)
    costs = {r: route_cost(r, matrix) for r in GRAPHS["Complet"]}
    rows = []
    for name, graph in GRAPHS.items():
        steps = distances(graph, START)
        changes = [abs(costs[u] - costs[v]) for u, v in edges(graph)]
        rows.append(dict(seed=seed, graph=name, **metrics(graph),
                         start_cost=costs[START], optimum=optimum,
                         steps_to_optimum=min(steps[r] for r in best),
                         equal_cost_edges=sum(delta < 1e-12 for delta in changes),
                         mean_abs_change=mean(changes)))
    return rows, costs, best


def draw(seed, costs, best):
    # Keep the six nodes in the same cyclic order in both panels.
    cycle = [START]
    local = GRAPHS["Local"]
    while len(cycle) < len(local):
        cycle.append(next(v for v in local[cycle[-1]] if v not in cycle))
    pos = {r: (sin(i*pi/3), cos(i*pi/3)) for i, r in enumerate(cycle)}
    fig, axes = plt.subplots(1, 2, figsize=(11, 6), facecolor="#f5f8fc")
    ink, green, orange = "#153451", "#006e5c", "#b54913"
    fig.suptitle(f"Quines rutes connecta un intercanvi?    ·    Llavor {seed}",
                 y=.97, fontsize=18, color=ink, weight="bold")
    for ax, (name, graph) in zip(axes, GRAPHS.items()):
        m = metrics(graph)
        ax.set_title(f"{name}   /   {m['edges']} arestes   ·   diàmetre {m['diameter']}",
                     fontsize=13, weight="bold", color=ink)
        ax.set(xlim=(-1.36, 1.36), ylim=(-1.28, 1.28), aspect="equal")
        ax.axis("off")
        for u, v in edges(graph):
            extra = v not in local[u]
            ax.plot(*zip(pos[u], pos[v]), color=orange if extra else "#7794b0",
                    lw=2, linestyle="--" if extra else "-", zorder=1)
        for r, (x, y) in pos.items():
            color = green if r in best else ink
            label = "–".join(map(str, r)) + f"\n{costs[r]:.4f}".replace(".", ",")
            ax.text(x, y, label, ha="center", va="center", weight="bold",
                    color="white" if r in best or r == START else ink, fontsize=11,
                    bbox=dict(boxstyle="round,pad=.55", fc=color if r in best or r == START
                              else "white", ec=color, lw=1.5))
    fig.subplots_adjust(left=.025, right=.975, bottom=.16, top=.84, wspace=.04)
    fig.text(.5, .105, "Blau fosc · inici       Verd · òptimes       Discontínua · inversió del recorregut",
             ha="center", color=ink, fontsize=11, weight="bold")
    fig.text(.5, .05, "Cada node mostra la ruta i la longitud amb el retorn a 0. Els encreuaments de línies no són nodes.",
             ha="center", color=ink, fontsize=10)
    fig.savefig(ROOT / "figures/transition_graphs.png", dpi=160)
    plt.close(fig)


def main():
    config = json.loads((ROOT / "configs/baseline.json").read_text(encoding="utf-8"))
    rows = []
    seeds = config["optimizer"]["seeds"]
    for seed in seeds:
        pair, costs, best = analyze(seed)
        rows.extend(pair)
        if seed == seeds[0]:
            draw(seed, costs, best)
    with (ROOT / "results/transition_graphs.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
