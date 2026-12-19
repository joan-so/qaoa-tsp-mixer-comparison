import csv
import json
import unittest
from itertools import combinations

from experiments.audit_baseline import CONFIG, ROOT, audit
from experiments.conditional_probability import p_opt_given_valid
from experiments.transition_graphs import GRAPHS, analyze
from analysis.connectivity import distances, edges, metrics, route_graph, swap
import row_swap
import tsp


class BaselineTests(unittest.TestCase):
    def test_replay_matches_audited_table(self):
        rows = audit()
        self.assertEqual(len(rows), 40)
        with (ROOT / "results/baseline_audit.csv").open(encoding="utf-8") as file:
            recorded = list(csv.DictReader(file))
        self.assertEqual(len(recorded), len(rows))
        for actual, expected in zip(rows, recorded):
            for key, value in actual.items():
                if isinstance(value, float):
                    self.assertAlmostEqual(value, float(expected[key]), delta=1e-10)
                else:
                    self.assertEqual(str(value), expected[key])

    def test_conditional_probability(self):
        self.assertIsNone(p_opt_given_valid(0, 0))
        self.assertAlmostEqual(p_opt_given_valid(0.15, 0.5), 0.30)
        self.assertEqual(p_opt_given_valid(0.8, 1), 0.8)


class GraphTests(unittest.TestCase):
    def test_permutations_and_paths(self):
        for n, count in [(4, 6), (5, 24)]:
            for local in (True, False):
                graph = route_graph(n, local)
                self.assertEqual(len(graph), count)
                degree = n-2 if local else (n-1)*(n-2)//2
                self.assertEqual(len(edges(graph)), count*degree//2)
                for r, neighbors in graph.items():
                    self.assertEqual(tsp.decode_bitstring(tsp.encode_route(r), n), r)
                    self.assertEqual(len(distances(graph, r)), count)
                    self.assertEqual(len(set(neighbors)), degree)
                    for other in neighbors:
                        self.assertIn(r, graph[other])
                        changes = [i for i in range(n) if r[i] != other[i]]
                        self.assertEqual(len(changes), 2)
                        if local:
                            self.assertEqual(changes[1] - changes[0], 1)
                self.assertEqual(metrics(graph)["diameter"], (n-1)*(n-2)//2 if local else n-2)

    def test_full_row_and_position_swaps_have_same_neighbors(self):
        for route, neighbors in GRAPHS["Complet"].items():
            index = int(tsp.encode_route(route), 2)
            partners = {row_swap.swap_rows(index, 4, i, j) for i, j in combinations(range(3), 2)}
            self.assertEqual(partners, {int(tsp.encode_route(r), 2) for r in neighbors})
        # Swapping city labels 1 and 2 can exchange non-adjacent positions.
        r = (0, 1, 3, 2)
        partner = row_swap.swap_rows(int(tsp.encode_route(r), 2), 4, 0, 1)
        self.assertEqual(partner, int(tsp.encode_route(swap(r, 1, 3)), 2))
        self.assertNotIn(swap(r, 1, 3), GRAPHS["Local"][r])

    def test_reversal_and_distance(self):
        extra = set(edges(GRAPHS["Complet"])) - set(edges(GRAPHS["Local"]))
        self.assertEqual(len(extra), 3)
        for u, v in extra:
            self.assertEqual(v, (0,) + u[:0:-1])
        for seed in json.loads(CONFIG.read_text())["optimizer"]["seeds"]:
            (full, local), costs, best = analyze(seed)
            for u, v in extra:
                self.assertAlmostEqual(costs[u], costs[v], delta=1e-12)
            self.assertEqual(full["steps_to_optimum"], local["steps_to_optimum"])
            for graph in GRAPHS.values():
                for start in graph:
                    paths = distances(graph, start)
                    self.assertEqual(min(paths[r] for r in best), 0 if start in best else 1)
