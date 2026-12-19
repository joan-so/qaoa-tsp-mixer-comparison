"""Replay stored optima without rerunning COBYLA or recompiling circuits."""
import csv
import hashlib
import json
from itertools import product
from math import isclose
from pathlib import Path
from random import Random

from experiments import compare
import cost
import tsp

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/baseline.json"


def frozen_report(source):
    raw = (ROOT / source["path"]).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != source["sha256_lf"]:
        raise ValueError(f"Ha canviat el fitxer de referència {source['path']}")
    return json.loads(raw)


def index_rows(report, expected):
    indexed = {(r["seed"], r["mixer"], r["layers"]): r for r in report["results"]}
    if len(indexed) != len(report["results"]) or indexed.keys() != expected:
        raise ValueError("Configuracions repetides, absents o inesperades")
    return indexed


def audit():
    if not __debug__:
        raise RuntimeError("Cal executar la verificació sense -O")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    opt = cfg["optimizer"]
    n = cfg["n"]
    sim, compiled = (cfg["tolerance"][k] for k in ("simulation", "compiled"))
    data = frozen_report(cfg["sources"]["optimization"])
    resources = frozen_report(cfg["sources"]["resources"])
    assert resources["compilation"] == cfg["compilation"]
    assert resources["optimizer_protocol"] == data["protocol"]
    assert data["n"] == resources["n"] == n == 4 and cfg["fixed_city"] == 0
    assert data["layers"] == cfg["layers"]
    for k in ("starts", "maxeval", "seeds", "tol", "optimizer_seed"):
        assert data["protocol"][k] == opt[k], k
    for k in ("angle_bounds", "rhobeg"):
        assert data[k] == opt[k], k
    modules = {"XY": compare.xy, "Row-Swap": compare.row_swap}
    keys = set(product(opt["seeds"], modules, cfg["layers"]))
    runs, circuits = (index_rows(report, keys) for report in (data, resources))
    valid = [i for i in range(512) if tsp.is_valid(f"{i:09b}", n)]
    assert len(valid) == 6
    rows = []
    for seed in opt["seeds"]:
        coords = tsp.generate_instance(n, seed)
        distances = tsp.distance_matrix(coords)
        optimum, routes = tsp.exact_tsp(distances)
        optimal = [int(tsp.encode_route(r), 2) for r in routes]
        energies = cost.build_cost_hamiltonian(distances)
        penalty = cfg["penalty_factor"] * max(map(max, distances))
        for i, energy in enumerate(energies):
            bits = f"{i:09b}"
            assert abs(energy - cost.cost_energy(bits, distances, penalty)) < sim
            if i in valid:
                assert abs(energy - tsp.route_cost(tsp.decode_bitstring(bits, n), distances)) < sim
            else:
                assert energy > optimum
        for p, name in product(cfg["layers"], modules):
            key = seed, name, p
            r, c = runs[key], circuits[key]
            assert c["coordinates"] == [list(x) for x in coords], key
            assert all(abs(x["optimum"] - optimum) < sim for x in (r, c)), key
            assert r["angles"] == c["angles"] and len(r["angles"]) == 2*p, key
            rng = Random(opt["optimizer_seed"] + p)
            assert len(r["runs"]) == opt["starts"]
            for run in r["runs"]:
                assert run["start"] == [rng.uniform(*opt["angle_bounds"]) for _ in range(2*p)], key
                assert 0 < run["evaluations"] <= opt["maxeval"]
            assert sum(x["evaluations"] for x in r["runs"]) == r["evaluations"]
            module = modules[name]
            state = module.initial_state(n)
            for stage in ("initial", "best"):
                if stage == "best":
                    for gamma, beta in zip(r["angles"][::2], r["angles"][1::2]):
                        state = module.qaoa_layer(state, energies, n, gamma, beta)
                assert abs(sum(abs(a)**2 for a in state) - 1) < sim, key
                m = compare.metrics(state, energies, valid, optimal, optimum)
                for k, value in m.items():
                    assert isclose(value, r[stage][k], abs_tol=sim, rel_tol=0), (key, stage, k)
                assert abs(m["p_valid"] * m["p_opt_given_valid"] - m["p_opt"]) < sim
                if name == "Row-Swap":
                    assert abs(m["p_valid"] - 1) < sim
            assert abs(c["fidelity"] - 1) < compiled and c["auxiliary_leakage"] < sim
            for k in ("energy", "p_valid", "p_opt"):
                assert abs(c[k] - m[k]) < compiled, (key, k)
            rows.append(dict(seed=seed, mixer=name, layers=p, optimum=optimum,
                             penalty=penalty, **m, evaluations=r["evaluations"],
                             converged=r["converged_runs"], cx_prep=c["preparation"]["cx"],
                             cx_total=c["total"]["cx"], depth=c["total"]["depth"]))
    return rows


if __name__ == "__main__":
    rows = audit()
    path = ROOT / "results/baseline_audit.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} configuracions verificades. {path}")
