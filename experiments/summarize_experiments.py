"""Combine comparable n=4 experiments and write tables and a figure."""

import argparse
import json
from pathlib import Path
from statistics import mean, median, stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


if __package__:
    from .conditional_probability import p_opt_given_valid, percentage
else:
    from conditional_probability import p_opt_given_valid, percentage


def mean_percentage(values):
    defined = [x for x in values if x is not None]
    return percentage(mean(defined) if defined else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("experiments_10_instances"))
    args = parser.parse_args()
    reports = [json.loads(p.read_text(encoding="utf-8")) for p in args.inputs]
    reference = reports[0]
    keys = ("starts", "maxeval", "tol", "optimizer_seed")
    rows = []
    for report in reports:
        assert report["n"] == reference["n"] == 4
        assert report["layers"] == reference["layers"] == [1, 2]
        assert report["angle_bounds"] == reference["angle_bounds"]
        assert report["rhobeg"] == reference["rhobeg"]
        assert all(report["protocol"][k] == reference["protocol"][k] for k in keys)
        rows.extend(report["results"])
    identities = [(r["seed"], r["layers"], r["mixer"]) for r in rows]
    assert len(identities) == len(set(identities)), "Duplicate configurations"
    seeds = sorted(set(r["seed"] for r in rows))
    assert len(rows) == 4 * len(seeds)
    for r in rows:
        # També acceptem els resultats originals sense la mètrica condicionada.
        for m in (r["initial"], r["best"]):
            m["p_opt_given_valid"] = p_opt_given_valid(m["p_opt"], m["p_valid"])
        for run in r["runs"]:
            for m in run.get("history", []):
                m["p_opt_given_valid"] = p_opt_given_valid(m["p_opt"], m["p_valid"])
        assert 0 <= r["best"]["p_opt"] <= r["best"]["p_valid"] + 1e-10
        assert r["best"]["energy"] <= r["initial"]["energy"] + 1e-10
        if r["mixer"] == "Row-Swap":
            assert abs(r["best"]["p_valid"] - 1) < 1e-10
    report = dict(reference)
    report["protocol"] = dict(reference["protocol"], seeds=seeds)
    report["results"] = rows
    report["source_files"] = [str(p) for p in args.inputs]
    stem = args.output
    stem.parent.mkdir(parents=True, exist_ok=True)
    stem.with_suffix(".json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")

    lines = ["# QAOA TSP: 10 instancies" if len(seeds) == 10 else f"# QAOA TSP: {len(seeds)} instancies", "",
             "Simulacio ideal de quatre ciutats. Es comparen configuracions completes amb estats inicials diferents.", "",
             f"Llavors de les instancies: {seeds}.",
             f"COBYLA sense graella: {reference['protocol']['starts']} inicis, maxim {reference['protocol']['maxeval']} avaluacions per inici; tol={reference['protocol']['tol']}; llavor dels angles={reference['protocol']['optimizer_seed']}.",
             "Mateixos angles inicials per als dos mixers. El resultat es tria per energia minima, no per probabilitat optima.", "",
             "## Resum entre instancies", "",
             "La desviacio estandard (DE) descriu la variacio entre instancies; no es un interval de confianca.", "",
             "P(opt\\|valid) = P(opt) / P(valid). Indica quina proporció de les rutes vàlides són òptimes. "
             "Calculem la mitjana dels quocients per instància. Si P(valid) és zero, el quocient queda indefinit (N/D) i s’exclou de la mitjana.", "",
             "| Mixer | p | P(valid) mitjana | P(opt) mitjana +/- DE | P(opt\\|valid) mitjana | P(opt) mediana | Gap valid mitja | Avaluacions mitjanes | Convergides |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for p in (1, 2):
        for name in ("XY", "Row-Swap"):
            group = [r for r in rows if r["layers"] == p and r["mixer"] == name]
            probabilities = [r["best"]["p_opt"] for r in group]
            conditional = mean_percentage(r["best"]["p_opt_given_valid"] for r in group)
            gap = mean_percentage(r["best"]["valid_relative_gap"] for r in group)
            deviation = stdev(probabilities) if len(group) > 1 else 0
            lines.append(f"| {name} | {p} | {mean(r['best']['p_valid'] for r in group):.2%} | {mean(probabilities):.2%} +/- {deviation:.2%} | {conditional} | {median(probabilities):.2%} | {gap} | {mean(r['evaluations'] for r in group):.1f} | {sum(r['converged_runs'] for r in group)}/{sum(len(r['runs']) for r in group)} |")
    lookup = {(r["seed"], r["layers"], r["mixer"]): r for r in rows}
    lines += ["", "## Comparacions aparellades", ""]
    for p in (1, 2):
        differences = [lookup[s,p,"Row-Swap"]["best"]["p_opt"] - lookup[s,p,"XY"]["best"]["p_opt"] for s in seeds]
        lines.append(f"- p={p}: Row-Swap te mes P(opt) en {sum(d > 1e-10 for d in differences)}/{len(seeds)} instancies; diferencia mitjana {100*mean(differences):.2f} punts percentuals.")
    for name in ("XY", "Row-Swap"):
        higher = sum(lookup[s,2,name]["best"]["p_opt"] > lookup[s,1,name]["best"]["p_opt"] + 1e-10 for s in seeds)
        lower_energy = sum(lookup[s,2,name]["best"]["energy"] < lookup[s,1,name]["best"]["energy"] - 1e-10 for s in seeds)
        lines.append(f"- {name}: p=2 millora P(opt) respecte p=1 en {higher}/{len(seeds)} instancies i redueix energia en {lower_energy}/{len(seeds)}. Les optimitzacions son independents.")
    lines += ["", "## Resultats per instancia", "",
              "| Instancia | Mixer | p | P(valid) | P(opt) | P(opt\\|valid) | Energia | Gap valid | Avaluacions |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for seed in seeds:
        for p in (1, 2):
            for name in ("XY", "Row-Swap"):
                r = lookup[seed,p,name]
                m = r["best"]
                lines.append(f"| {seed} | {name} | {p} | {m['p_valid']:.2%} | {m['p_opt']:.2%} | {percentage(m['p_opt_given_valid'])} | {m['energy']:.6f} | {percentage(m['valid_relative_gap'])} | {r['evaluations']} |")
    lines += ["", "## Interpretacio i limits", "",
              "- P(opt): probabilitat ideal per mesura d'obtenir qualsevol ruta optima, amb els angles seleccionats.",
              "- Gap valid: cost mitja condicionat a una ruta valida / cost optim - 1. Zero es el millor valor.",
              "- Les energies brutes no es comparen directament entre instancies amb distancies diferents.",
              "- Pressupost maxim igual (1200 avaluacions per configuracio); consum real variable. No es una comparacio a consum exacte igual.",
              "- XY comenca amb P(valid)=22.22%; Row-Swap amb P(valid)=100%. La diferencia no es pot atribuir nomes al mixer.",
              "- S'utilitza un sol conjunt de quatre inicis per profunditat, compartit entre instancies; falta estudiar altres llavors d'optimitzacio.",
              "- Deu instancies petites son evidencia exploratoria, no una demostracio de superioritat general ni d'avantatge quantic.",
              "- Sense soroll ni mesures finites. No s'ha executat maquinari real.", ""]
    stem.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, p in zip(axes, (1, 2)):
        for name, marker in (("XY", "o"), ("Row-Swap", "s")):
            ax.plot(range(len(seeds)), [100*lookup[s,p,name]["best"]["p_opt"] for s in seeds], marker=marker, label=name)
        ax.set_xticks(range(len(seeds)), seeds)
        ax.set_title(f"QAOA p={p}")
        ax.set_xlabel("Llavor de la instancia")
        ax.set_ylim(0, 105)
        ax.grid(alpha=.25)
        ax.legend()
    axes[0].set_ylabel("Probabilitat de ruta optima (%)")
    fig.suptitle("TSP de 4 ciutats: simulacio ideal; estats inicials diferents")
    fig.tight_layout()
    fig.savefig(stem.with_suffix(".png"), dpi=170)
    plt.close(fig)
    print("\n".join(lines[:27]))
    print(f"Files: {stem}.json, .md, .png")


if __name__ == "__main__":
    main()
