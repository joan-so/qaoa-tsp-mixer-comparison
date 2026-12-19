"""Comparacio ideal XY vs Row-Swap amb el mateix protocol COBYLA.

Compara configuracions completes amb estats inicials diferents. No mesura
portes ni avantatge quantic. Sense graella ni angles ajustats previament.
"""

import argparse
import sys
import json
from math import isclose, pi
from pathlib import Path
from random import Random

if __package__:
    from .conditional_probability import p_opt_given_valid, percentage
else:
    from conditional_probability import p_opt_given_valid, percentage

# Permet executar aquesta copia tant a l'arrel com a experiments/.
_src = Path(__file__).resolve().parent.parent / "src"
if _src.is_dir():
    sys.path.insert(0, str(_src))

from scipy.optimize import minimize

import row_swap
import xy
from cost import build_cost_hamiltonian
from tsp import distance_matrix, encode_route, exact_tsp, generate_instance, is_valid


def metrics(state, energies, valid, optimal, optimum):
    probabilities = [abs(a)**2 for a in state]
    assert isclose(sum(probabilities), 1, abs_tol=1e-10)
    p_valid = sum(probabilities[i] for i in valid)
    p_opt = sum(probabilities[i] for i in optimal)
    conditional = (sum(probabilities[i] * energies[i] for i in valid) / p_valid
                   if p_valid > 1e-14 else None)
    return {
        "energy": sum(p * e for p, e in zip(probabilities, energies)),
        "p_valid": p_valid,
        "p_opt": p_opt,
        "p_opt_given_valid": p_opt_given_valid(p_opt, p_valid),
        "valid_cost": conditional,
        "valid_relative_gap": conditional / optimum - 1 if conditional is not None else None,
    }


def optimize(module, n, layers, energies, starts, maxeval, tol, valid, optimal, optimum,
             record_history=False):
    initial = module.initial_state(n)
    best_state = initial
    best_angles = [0.0] * (2 * layers)
    best_energy = sum(abs(a)**2 * e for a, e in zip(initial, energies))
    runs = []
    for start in starts:
        evaluations = 0
        run_best_energy = sum(abs(a)**2 * e for a, e in zip(initial, energies))
        history = [{"evaluation": 0, **metrics(initial, energies, valid, optimal, optimum)}] if record_history else None

        def objective(angles):
            nonlocal evaluations, best_energy, best_state, best_angles, run_best_energy
            candidate = initial
            for k in range(layers):
                candidate = module.qaoa_layer(candidate, energies, n, *angles[2*k:2*k+2])
            probabilities = [abs(a)**2 for a in candidate]
            assert isclose(sum(probabilities), 1, abs_tol=1e-10)
            size, mask = n - 1, (1 << (n - 1)) - 1
            assert all(all(((i >> (r * size)) & mask).bit_count() == 1
                           for r in range(size))
                       for i, p in enumerate(probabilities) if p > 1e-12)
            if module is row_swap:
                assert isclose(sum(probabilities[i] for i in valid), 1, abs_tol=1e-10)
            energy = sum(p * e for p, e in zip(probabilities, energies))
            evaluations += 1
            feasible = all(0 <= a <= 2*pi for a in angles)
            if record_history and feasible and energy < run_best_energy:
                run_best_energy = energy
                history.append({"evaluation": evaluations,
                                **metrics(candidate, energies, valid, optimal, optimum)})
            if feasible and energy < best_energy:
                best_energy, best_state = energy, candidate
                best_angles = [float(a) for a in angles]
            return energy

        result = minimize(objective, start, method="COBYLA",
                          bounds=[(0, 2*pi)] * len(start),
                          options={"maxiter": maxeval, "rhobeg": 0.1, "tol": tol})
        assert evaluations == result.nfev and evaluations <= maxeval
        runs.append({"start": start, "final_angles": result.x.tolist(),
                     "final_energy": float(result.fun), "evaluations": evaluations,
                     "converged": bool(result.success), "message": str(result.message)})
        if record_history:
            runs[-1]["history"] = history
    final = metrics(best_state, energies, valid, optimal, optimum)
    assert final["energy"] <= best_energy + 1e-10
    return {"initial": metrics(initial, energies, valid, optimal, optimum),
            "best": final, "angles": best_angles,
            "evaluations": sum(r["evaluations"] for r in runs),
            "converged_runs": sum(r["converged"] for r in runs), "runs": runs}


def readable_summary(report):
    lines = ["# Comparacio XY i Row-Swap", "",
             f"{report['n']} ciutats. Simulacio ideal, sense soroll.",
             "Resultat conservat: el de menys energia entre totes les cerques i l'estat inicial.", ""]
    for seed in dict.fromkeys(r["seed"] for r in report["results"]):
        rows = [r for r in report["results"] if r["seed"] == seed]
        lines += [f"## Instancia {seed}", "",
                  f"Longitud optima exacta: **{rows[0]['optimum']:.6f}**", "",
                  "| Mesclador | Capes | Rutes valides | Rutes optimes | P(opt\\|valid) | Cost de rutes valides | Energia | Avaluacions | Cerques convergides |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in rows:
            m = r["best"]
            cost = f"{m['valid_cost']:.6f}" if m["valid_cost"] is not None else "No disponible"
            lines.append(f"| {r['mixer']} | {r['layers']} | {m['p_valid']:.2%} | "
                         f"{m['p_opt']:.2%} | {percentage(m['p_opt_given_valid'])} | {cost} | {m['energy']:.6f} | "
                         f"{r['evaluations']} | {r['converged_runs']}/{len(r['runs'])} |")
        lines += ["", "**Abans de QAOA:**", ""]
        for name in dict.fromkeys(r["mixer"] for r in rows):
            m = next(r["initial"] for r in rows if r["mixer"] == name)
            lines.append(f"- {name}: rutes valides {m['p_valid']:.2%}; rutes optimes {m['p_opt']:.2%}; "
                         f"P(opt\\|valid) {percentage(m['p_opt_given_valid'])}.")
        lines.append("")
    lines += ["## Com llegir els resultats", "",
              "- Rutes valides i optimes: probabilitats per mesura; com mes altes, millor.",
              "- P(opt\\|valid) indica quina proporció de les rutes vàlides són òptimes. Si P(valid) és zero, es mostra N/D.",
              "- Cost de rutes valides: longitud mitjana si el resultat es valid; com mes a prop de l'optim, millor.",
              "- Energia: objectiu que minimitza COBYLA; inclou penalitzacions per rutes invalides.",
              "- Avaluacions: proves d'angles realment consumides, sumant totes les cerques.",
              "- Cerques convergides: les que han complert el criteri d'aturada; no garanteix un optim global.", "",
              "## Protocol i limits", "",
              f"COBYLA: {report['protocol']['starts']} inicis, maxim {report['protocol']['maxeval']} avaluacions per inici, "
              f"tolerancia {report['protocol']['tol']}. Mateixos angles inicials per als dos mescladors; sense graella.",
              "El pressupost maxim es igual; el consum real pot ser diferent.",
              "XY i Row-Swap parteixen d'estats inicials diferents. Aquests resultats comparen les configuracions completes.",
              "Encara no es compten portes, profunditat ni preparacio dels estats: no demostren un avantatge en recursos.", ""]
    return "\n".join(lines)


def save_summary(report, output):
    summary_path = Path(output).with_suffix(".md")
    summary = readable_summary(report)
    summary_path.write_text(summary, encoding="utf-8")
    print("\n" + summary)
    print(f"Resum llegible: {summary_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[11, 22, 33])
    parser.add_argument("--starts", type=int, default=4)
    parser.add_argument("--layers", type=int, nargs="+", default=[1, 2], help="Profunditats QAOA")
    parser.add_argument("--mixers", choices=["XY", "Row-Swap"], nargs="+", default=["XY", "Row-Swap"])
    parser.add_argument("--maxeval", type=int, default=300)
    parser.add_argument("--tol", type=float, default=1e-6)
    parser.add_argument("--optimizer-seed", type=int, default=11)
    parser.add_argument("--output", default="comparison_results.json")
    parser.add_argument("--read-results", help="Genera el resum d'un JSON existent sense repetir l'optimitzacio")
    parser.add_argument("--record-history", action="store_true", help="Desa cada millora d'energia per inici, sense canviar COBYLA")
    args = parser.parse_args()
    if args.read_results:
        report = json.loads(Path(args.read_results).read_text(encoding="utf-8"))
        save_summary(report, args.read_results)
        return
    if args.starts < 1 or args.maxeval < 6 or args.tol <= 0:
        parser.error("Cal starts >= 1, maxeval >= 6 i tol > 0")
    if any(p < 1 for p in args.layers) or len(set(args.layers)) != len(args.layers):
        parser.error("Les profunditats han de ser positives i sense duplicats")
    if args.maxeval < max(2*p + 2 for p in args.layers):
        parser.error("Pressupost insuficient per al nombre d'angles")
    n = 4
    # Els mateixos inicis per als dos mescladors i totes les instancies.
    starts = {}
    for layers in args.layers:
        rng = Random(args.optimizer_seed + layers)
        starts[layers] = [[rng.uniform(0, 2*pi) for _ in range(2*layers)]
                          for _ in range(args.starts)]
    report = {"protocol": vars(args), "n": n, "layers": args.layers,
              "angle_bounds": [0, 2*pi], "rhobeg": 0.1,
              "max_evaluations_per_configuration": args.starts * args.maxeval,
              "note": "Different initial states; ideal statevectors; no gate-resource comparison.",
              "results": []}
    print("Calculant la comparacio; el resum es mostrara al final.", flush=True)
    for seed in args.seeds:
        distances = distance_matrix(generate_instance(n, seed))
        energies = build_cost_hamiltonian(distances)
        optimum, routes = exact_tsp(distances)
        optimal = [int(encode_route(route), 2) for route in routes]
        valid = [i for i in range(len(energies)) if is_valid(f"{i:09b}", n)]
        for layers in args.layers:
            for name, module in (("XY", xy), ("Row-Swap", row_swap)):
                if name not in args.mixers:
                    continue
                result = optimize(module, n, layers, energies, starts[layers],
                                  args.maxeval, args.tol, valid, optimal, optimum,
                                  record_history=args.record_history)
                result.update({"seed": seed, "layers": layers, "mixer": name,
                               "optimum": optimum})
                report["results"].append(result)
                Path(args.output).parent.mkdir(parents=True, exist_ok=True)
                Path(args.output).write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
                print(f"Completat: instancia {seed}, {layers} capa/es, {name}.", flush=True)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    save_summary(report, args.output)
    print(f"Detall de cada cerca: {args.output}")


if __name__ == "__main__":
    main()
