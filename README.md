<img align="right" src="docs/site/qml-cvc-logo-rounded.svg" alt="Quantum Machine Learning · Computer Vision Center" width="150">

# Projecte QAOA–TSP: XY i Row-Swap

<sub>Projecte dins del grup Quantum Machine Learning · Computer Vision Center</sub>

Comparació de dues configuracions de QAOA per resoldre el problema del viatjant de comerç (TSP): mesclador XY per files i mesclador Row-Swap. Estudiem la qualitat ideal de les solucions, el pressupost d’optimització clàssica i els recursos dels circuits.

Les instàncies principals tenen quatre ciutats amb distàncies euclidianes. Es fixa la ciutat inicial: la codificació utilitza nou qubits de dades; la implementació Qiskit de Row-Swap afegeix un qubit auxiliar.

## Per on començar

- [Quadern de resultats](docs/RESULTATS_PROJECTE.md) amb els experiments en ordre cronològic, les conclusions i la probabilitat d’òptim condicionada a la validesa.
- [Web interactiva del projecte](docs/index.html): explicació visual en català, resultats explorables i laboratori de QAOA. Obre aquest HTML al navegador per veure-la localment.
- [Informe final en PDF](docs/informe/informe.pdf): formulació, metodologia, resultats i limitacions.
- [Conclusions acumulades](docs/CONCLUSIONS.md): interpretació dels experiments.
- [Guia dels fitxers](GUIA_FITXERS.md): descripció dels fitxers i carpetes. És un inventari d’una revisió anterior i pot conservar noms que s’han arxivat després.
- [Comparació de deu instàncies](results/experiments_10_instances.md): taules principals.

Per previsualitzar un fitxer Markdown a VS Code, obre’l i prem **Ctrl+Shift+V**.

## Organització

| Carpeta | Contingut |
|---|---|
| `src/` | Problema TSP, hamiltonià de cost, mescladors del simulador i circuits Qiskit. |
| `experiments/` | Execució de comparacions, recompte de recursos i generació de resums. |
| `experiments/archive/` | Versions històriques de les proves amb graella i COBYLA. |
| `results/` | Dades JSON, taules Markdown i exportacions CSV. |
| `results/archiv/` | Resultats inicials conservats com a historial. |
| `figures/` | Gràfiques dels experiments i diagrames explicatius. |
| `circuits/` | Dibuixos dels circuits XY i Row-Swap, amb diferents nivells de detall. |
| `docs/` | Pla inicial, instruccions dels experiments i conclusions. |
| `docs/informe/` | Informe PDF, font LaTeX i figures necessàries per compilar-lo. |

Els papers de referència es mantenen fora de la carpeta del miniprojecte.

## Metodologia

El simulador propi calcula vectors d’estat ideals. Cada capa QAOA aplica primer el cost i després el mesclador. COBYLA, un optimitzador clàssic, ajusta els angles per minimitzar l’energia mitjana, que inclou penalitzacions per rutes invàlides.

La comparació principal utilitza deu instàncies (llavors 11, 22, …, 110), una i dues capes, quatre inicis d’angles i fins a 300 avaluacions per inici. No utilitza graella. Les optimitzacions de cada profunditat són independents.

Els estats inicials són diferents: XY parteix d’un producte d’estats W per files; Row-Swap, d’una superposició de rutes vàlides. Per tant, comparem configuracions completes i no aïllem únicament l’efecte del mesclador.

Qiskit construeix i valida circuits equivalents i permet comptar portes i profunditat. No hem executat el projecte en un ordinador quàntic físic.

## Instal·lació

Executa les ordres des de la carpeta `mini_proj`. Per a l’entorn principal amb Qiskit:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Les dades originals d’optimització es van generar amb NumPy 1.26.4, SciPy 1.13.1 i Matplotlib 3.8.4. Per reproduir aquell entorn, crea un entorn separat amb una versió de Python compatible (per exemple, Python 3.11):

```powershell
py -3.11 -m venv .venv_experiments
.\.venv_experiments\Scripts\python.exe -m pip install -r docs/requirements_experiments.txt
```

Si `py -3.11` no està disponible, utilitza el camí a un Python compatible instal·lat. Canviar la versió de SciPy pot canviar la trajectòria de COBYLA i els resultats numèrics. No cal instal·lar cap entorn per llegir els resultats ja desats.

## Consultar i regenerar resultats

Les ordres següents només processen dades existents: no repeteixen COBYLA. Utilitza el Python de l’entorn que hagis preparat; aquí s’indica el dels experiments originals.

```powershell
.\.venv_experiments\Scripts\python.exe experiments/summarize_experiments.py results/experiments_10_instances.json --output results/experiments_10_instances
.\.venv_experiments\Scripts\python.exe experiments/summarize_convergence.py results/convergence_results.json --output results/convergence_summary --figures figures
.\.venv_experiments\Scripts\python.exe experiments/summarize_resources.py results/circuit_resources.json --output results/quality_resources.md --figures figures
.\.venv_experiments\Scripts\python.exe experiments/summarize_deeper.py
.\.venv_experiments\Scripts\python.exe experiments/summarize_xy_budget.py
```

La primera ordre escriu JSON, Markdown i PNG a `results/`; la resta desa les gràfiques a `figures/`. Els resums es tornen a escriure si ja existeixen. No passis simultàniament el JSON combinat i els JSON originals: contenen configuracions repetides.

| Experiment | Taula per llegir |
|---|---|
| Comparació principal | `results/experiments_10_instances.md` |
| Efecte del pressupost amb una i dues capes | `results/convergence_summary.md` |
| Qualitat respecte de portes CX | `results/quality_resources.md` |
| XY amb 3, 5, 7 i 9 capes | `results/xy_deeper_summary.md` |
| XY amb set capes i 1.000 avaluacions per inici | `results/xy_budget_summary.md` |
| Validació dels circuits Qiskit | `results/qiskit_validation.md` |

## Verificar la referència i generar els grafs

Des de `mini_proj`, amb l’entorn dels experiments originals, executa les ordres següents. La verificació utilitza els angles i els recursos arxivats i es pot executar sense Qiskit.

```powershell
python -m unittest discover -s tests -v
python -m experiments.audit_baseline
python -m experiments.transition_graphs
```

Les proves comparen la simulació amb la [taula de referència](results/baseline_audit.csv). La segona ordre regenera aquesta taula després de verificar els dos JSON identificats a [baseline.json](configs/baseline.json). Desa les noves optimitzacions en fitxers separats per conservar les empremtes de referència. La tercera ordre genera els [grafs de la primera instància](figures/transition_graphs.png) i les [mètriques de les deu instàncies](results/transition_graphs.csv).

## Executar experiments nous

Exemple de comparació completa de deu instàncies; es desa amb un nom nou per conservar les dades anteriors:

```powershell
.\.venv_experiments\Scripts\python.exe experiments/compare.py --seeds 11 22 33 44 55 66 77 88 99 110 --layers 1 2 --starts 4 --maxeval 300 --output results/comparison_new.json
```

Afegeix `--record-history` si vols analitzar l’evolució amb el pressupost. Per estudiar més capes o només un mesclador, utilitza `--layers` i `--mixers`. Executar `compare.py` sense opcions estudia només les tres instàncies inicials i escriu `comparison_results.json` al directori de treball.

Comprovacions bàsiques i validació Qiskit:

```powershell
.\.venv\Scripts\python.exe src/tsp.py --check
.\.venv\Scripts\python.exe src/row_swap.py --check
.\.venv\Scripts\python.exe src/qiskit_circuits.py
```

L’última ordre regenera els fitxers de validació Qiskit. Per comptar recursos dels angles optimitzats:

```powershell
.\.venv\Scripts\python.exe experiments/circuit_resources.py results/experiments_10_instances.json --output results/circuit_resources_new.json
```

Les instruccions detallades de cada experiment són als fitxers `docs/*README.md`. Alguns documents històrics conserven rutes anteriors a la reorganització; les ordres d’aquest README parteixen de `mini_proj`.

## Circuits: dibuixos i implementació

`circuits/` conté representacions dels circuits, no el codi de l’algorisme:

- `circuit_XY.png` i `circuit_Row-Swap.png`: estructura per blocs.
- Fitxers `_llegible`: portes visibles amb algunes operacions encara agrupades.
- Fitxers `_complet`: representació més descomposta i extensa.
- PNG i PDF són formats diferents d’un mateix dibuix.

El codi és a `src/qiskit_circuits.py`. `src/visualitzacio_circuit.py` genera els dibuixos llegibles de dues capes amb angles d’exemple; aquests dibuixos no són necessàriament els circuits amb els angles optimitzats dels experiments.

`src/xy.py`, executat directament, conserva l’exemple original d’una capa amb graella. El comparador actual només n’importa les funcions del simulador i aplica el seu protocol comú de COBYLA.

## Conclusions i límits

Row-Swap amb dues capes obté una probabilitat òptima ideal mitjana del 92,07%, davant del 17,73% d’XY, amb més portes CX. Augmentar XY fins a nou capes millora la mitjana fins al 34,26% sota el pressupost estudiat. La prova complementària amb més avaluacions aporta una millora modesta.

Aquests resultats corresponen a instàncies petites, simulació ideal i un protocol concret d’inicialització i optimització. No inclouen soroll, encaminament en un dispositiu físic ni un estudi de temps total respecte de resolutors clàssics. No demostren avantatge quàntic ni superioritat general d’un mesclador.

## Informe

L’informe actual és a `docs/informe/informe.pdf`. Es pot compilar amb LaTeX localment o pujar el contingut de `docs/informe/` a Overleaf; les instruccions són al README d’aquella carpeta.
