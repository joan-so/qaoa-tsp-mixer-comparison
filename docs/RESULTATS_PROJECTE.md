# Quadern de resultats · QAOA per al TSP

**Actualitzat el 18 de desembre de 2026** · Simulació ideal · 10 instàncies de 4 ciutats

Amb dues capes, Row-Swap dona una ruta òptima en el **92,07 %** de les mesures i XY en el **17,73 %**, de mitjana. Si ens quedem només amb les rutes vàlides, XY arriba al **32,20 %**. Per entendre la diferència hem de distingir dues coses que el circuit pot fer bé o malament, generar rutes vàlides i concentrar probabilitat en les millors.

El quadern segueix l’ordre dels experiments. Les taules mostren mitjanes entre instàncies, tret que s’indiqui una llavor concreta. Els enllaços porten als resultats individuals. [Anar a la probabilitat condicionada](#condicionada) · [Anar a les conclusions](#conclusions)

## Fase 1 · Comparar XY i Row-Swap

### 1. Com sabem si una ruta és òptima?

Fixem la sortida a la ciutat 0 i sumem les distàncies euclidianes del recorregut, inclòs el retorn a 0. Enumerem les **6 permutacions** de les tres ciutats restants. En les deu instàncies hi ha tres longituds diferents i dues rutes òptimes, perquè recórrer el mateix circuit en sentit invers conserva la longitud. Comptem tots dos sentits com a èxit.

Per exemple, amb la llavor 11 les rutes **0 → 2 → 1 → 3 → 0** i **0 → 3 → 1 → 2 → 0** mesuren 1,508715 unitats. Aquesta enumeració exacta ens permet avaluar el resultat de QAOA.

Codifiquem les ciutats en files i les posicions en columnes d’una matriu de 3 × 3. Dels 512 patrons possibles amb 9 qubits, només 6 tenen exactament un 1 a cada fila i columna. L’energia d’una ruta vàlida és la seva longitud. Per als patrons invàlids afegim penalitzacions amb un pes λ igual al doble de la distància màxima entre dues ciutats.

[Enumeració i codificació](../src/tsp.py) · [Càlcul del cost](../src/cost.py) · [Les deu instàncies](../figures/10instancies.png)

### 2. Què passa abans d’optimitzar els angles?

| Estat inicial | Patrons equiprobables | Vàlids | Òptims | P(vàlida) | P(òptima) |
|---|---:|---:|---:|---:|---:|
| XY, un estat W per fila | 27 | 6 | 2 | 22,22 % | 7,41 % |
| Row-Swap, superposició de rutes vàlides | 6 | 6 | 2 | 100 % | 33,33 % |

XY tria una posició per a cada ciutat. Hi ha 3 × 3 × 3 possibilitats i dues ciutats poden coincidir en una posició. Row-Swap comença en les sis permutacions vàlides i intercanvia files senceres, de manera que conserva la validesa. **Ja partim de probabilitats d’èxit diferents.** Entre les rutes vàlides, però, tots dos estats inicials assignen la mateixa proporció a les òptimes, 2 de 6.

### 3. Primeres proves amb XY i la llavor 11

Cada capa de QAOA aplica el cost i després el mesclador. Tenim dos angles per capa. Vam començar provant una graella de 21 × 21 parelles d’angles i després vam estudiar com refinar-los amb COBYLA, que busca reduir l’energia mitjana.

| Prova | Capes | Avaluacions totals | Energia | P(vàlida) | P(òptima) |
|---|---:|---:|---:|---:|---:|
| Estat inicial | 0 | 0 | 4,176979 | 22,22 % | 7,41 % |
| Graella | 1 | 441 | 3,019234 | 62,74 % | 20,84 % |
| COBYLA amb cinc inicis independents | 1 | 258 | 3,374232 | 40,48 % | 12,42 % |
| Graella seguida de COBYLA | 1 | 483 | 2,707678 | 62,72 % | 20,82 % |
| Mateixa cerca amb una segona capa inicialitzada a zero | 2 | 533 | 2,707678 | 62,72 % | 20,82 % |

**Què vam aprendre?** Després de la graella, COBYLA va reduir l’energia de 3,019234 a 2,707678 mentre que P(òptima) va baixar lleugerament. L’energia incorpora tota la distribució, inclosos els patrons penalitzats. A més, els dos angles nous van quedar a zero i la segona capa no va modificar l’estat. Això va motivar provar diversos inicis independents per a cada profunditat.

Hem reproduït aquestes xifres amb [la graella original](../src/xy.py) i els [scripts històrics](../experiments/archive/) amb SciPy 1.13.1. Els pressupostos són diferents i només hi ha una instància.

### 4. Primera comparació amb un protocol comú

Vam fixar quatre inicis d’angles per configuració, sense graella, i fins a 300 avaluacions per inici. Per a cada nombre de capes *p* fem servir els mateixos angles inicials per als dos mescladors. Conservem el resultat de menor energia entre les cerques i l’estat inicial.

| Llavor | Longitud òptima | XY, p=1 | Row-Swap, p=1 | XY, p=2 | Row-Swap, p=2 |
|---|---:|---:|---:|---:|---:|
| 11 | 1,508715 | 12,42 % | 52,39 % | 22,10 % | 61,02 % |
| 22 | 2,941782 | 4,99 % | 71,03 % | 5,73 % | 99,86 % |
| 33 | 1,582203 | 4,74 % | 58,13 % | 23,86 % | 79,10 % |

Les quatre darreres columnes indiquen P(òptima). Row-Swap supera XY en les tres instàncies a igual nombre de capes. A la llavor 11, XY amb dues capes arriba al 22,10 % amb el nou protocol. El canvi afecta tant els inicis com el pressupost.

[Resultats de les tres primeres instàncies](../results/archiv/comparison_results.md)

### 5. Ampliació a deu instàncies

Afegim les llavors 44, 55, 66, 77, 88, 99 i 110. Les tres primeres ja estan incloses en aquestes mitjanes. En total tenim **40 configuracions i 160 cerques**. La desviació estàndard (DE) mesura la variació entre instàncies. El sobrecost vàlid indica quant supera la longitud mitjana de les rutes vàlides l’òptim exacte, en percentatge.

| Mesclador | p | P(vàlida) | P(òptima) ± DE | Mediana de P(òptima) | Sobrecost vàlid |
|---|---:|---:|---:|---:|---:|
| XY | 1 | 31,04 % | 9,27 ± 6,49 % | 8,39 % | 11,64 % |
| Row-Swap | 1 | 100 % | 62,67 ± 12,70 % | 60,10 % | 1,64 % |
| XY | 2 | 55,39 % | 17,73 ± 7,65 % | 16,88 % | 9,61 % |
| Row-Swap | 2 | 100 % | 92,07 ± 12,81 % | 98,07 % | 0,18 % |

Row-Swap obté més P(òptima) en **10 de 10 instàncies** a les dues profunditats. Afegir la segona capa redueix l’energia en tots els casos. P(òptima) millora en 10 de 10 casos per a Row-Swap i en 9 de 10 per a XY. L’excepció és la llavor 99.

[Les 40 configuracions](../results/experiments_10_instances.md) · [Angles, energies i cerques](../results/experiments_10_instances.json)

### 6. Quantes avaluacions necessita COBYLA?

Vam registrar les millores d’energia i recuperar els millors angles disponibles a cada límit. Les 40 configuracions van reproduir les energies i els recomptes finals. Cada columna de pressupost mostra P(òptima) mitjana. Amb quatre inicis, els màxims totals són 200, 400, 800 i 1.200 avaluacions.

| Configuració | 50 per inici | 100 | 200 | 300 | Avaluacions reals mitjanes al final | Cerques convergides |
|---|---:|---:|---:|---:|---:|---:|
| XY, p=1 | 9,27 % | 9,27 % | 9,27 % | 9,27 % | 240,6 | 40/40 |
| Row-Swap, p=1 | 60,65 % | 62,35 % | 62,66 % | 62,67 % | 1.025,0 | 18/40 |
| XY, p=2 | 16,56 % | 16,59 % | 16,88 % | 17,73 % | 915,3 | 22/40 |
| Row-Swap, p=2 | 90,18 % | 89,73 % | 91,56 % | 92,07 % | 1.199,2 | 1/40 |

Row-Swap amb dues capes ja arriba al 90,18 % amb 50 avaluacions per inici. Al final només una de les 40 cerques compleix el criteri d’aturada de COBYLA. Podem obtenir una bona solució abans de convergir. També pot passar el contrari, com mostra XY amb una capa.

[Historial de convergència](../results/convergence_summary.md) · [Gràfica](../figures/convergence.png)

### 7. Validació del circuit i cost de preparar l’estat

Qiskit 2.6.2 va reproduir els estats del simulador propi en vuit circuits de prova amb fidelitat superior a 1 − 10⁻⁹. També vam comprovar el cost per a les 512 cadenes de cadascuna de dues instàncies. Row-Swap utilitza un qubit auxiliar que torna a zero.

| Circuit amb angles genèrics | Qubits | CX de preparació | CX de les capes | CX totals | Profunditat |
|---|---:|---:|---:|---:|---:|
| XY, p=1 | 9 | 12 | 96 | 108 | 93 |
| XY, p=2 | 9 | 12 | 192 | 204 | 161 |
| Row-Swap, p=1 | 10 | 502 | 186 | 688 | 1.209 |
| Row-Swap, p=2 | 10 | 502 | 372 | 874 | 1.422 |

Una CX és una porta de dos qubits. La profunditat compta els passos successius del circuit després de compilar. Preparar la superposició vàlida de Row-Swap ja consumeix **502 de les 688 CX** del circuit d’una capa. Això motiva estudiar què passaria si comencéssim des d’una sola ruta.

[Validació de Qiskit](../results/qiskit_validation.md)

### 8. Qualitat i recursos amb els angles optimitzats

Vam compilar els 40 circuits finals amb la mateixa base U/CX, connectivitat completa, nivell d’optimització 1 i llavor 11. Energia, P(vàlida) i P(òptima) coincideixen amb el simulador dins d’una tolerància de 10⁻⁸.

| Configuració | P(òptima) | CX totals | Profunditat |
|---|---:|---:|---:|
| XY, p=1 | 9,27 % | 108 | 93 |
| XY, p=2 | 17,73 % | 204 | 161 |
| Row-Swap, p=1 | 62,67 % | 688 | 1.209 |
| Row-Swap, p=2 | 92,07 % | 814–874 | 1.356–1.422 |

A la llavor 110, el segon angle de cost de Row-Swap val zero i el compilador redueix el circuit a 814 CX. Els recomptes inclouen la preparació d’una execució final. El cost acumulat de l’optimització queda fora del recompte. Com que els intervals de CX dels dos mescladors estan separats, vam ampliar la profunditat d’XY.

[Recursos per instància](../results/quality_resources.md) · [Gràfica de qualitat i CX](../figures/quality_vs_cx.png)

### 9. Pot XY acostar-se a Row-Swap amb més capes?

Vam afegir 40 configuracions i 160 cerques a les mateixes deu instàncies. Mantenim quatre inicis i 300 avaluacions per inici. Els 40 circuits compilats també van reproduir els resultats del simulador amb tolerància de 10⁻⁸.

| Capes XY | P(vàlida) | P(òptima) | Sobrecost vàlid | CX totals | Profunditat | Convergides |
|---|---:|---:|---:|---:|---:|---:|
| 2, referència | 55,39 % | 17,73 % | 9,61 % | 204 | 161 | 22/40 |
| 3 | 57,59 % | 20,72 % | 7,22 % | 300 | 229 | 7/40 |
| 5 | 73,43 % | 25,16 % | 8,74 % | 432–492 | 321–365 | 0/40 |
| 7 | 76,64 % | 28,08 % | 7,74 % | 624–684 | 457–501 | 0/40 |
| 9 | 81,90 % | 34,26 % | 6,34 % | 840–876 | 605–637 | 0/40 |

Amb pressupostos de CX propers, XY amb set capes queda per sota de Row-Swap amb una capa en les deu instàncies. Passa el mateix amb XY de nou capes i Row-Swap de dues. Fins i tot Row-Swap d’una capa obté més P(òptima) amb menys CX que XY de nou capes, però necessita més profunditat.

La mitjana d’XY millora amb les capes estudiades. A nou capes cal ajustar 18 angles i cap cerca convergeix dins del pressupost. Encara no sabem fins on podria arribar XY amb altres estratègies d’optimització.

![Probabilitat òptima i cost en CX en ampliar les capes d’XY](../figures/xy_deeper.png)

[Resultats d’XY profund](../results/xy_deeper_summary.md) · [Recursos dels circuits](../results/xy_deeper_resources.csv)

### 10. Què passa si donem més temps de cerca a XY?

Repetim XY amb set capes i els mateixos quatre inicis a les llavors 11, 22 i 33. A 300 avaluacions per inici recuperem exactament els valors anteriors d’energia i P(òptima). A partir d’aquí deixem continuar les cerques fins a 1.000 avaluacions per inici.

| Límit per inici | Màxim total | P(vàlida) | P(òptima) | Excés d’energia sobre l’òptim |
|---|---:|---:|---:|---:|
| 300 | 1.200 | 78,73 % | 29,79 % | 41,79 % |
| 500 | 2.000 | 78,92 % | 30,00 % | 41,15 % |
| 750 | 3.000 | 79,08 % | 30,48 % | 40,62 % |
| 1.000 | 4.000 | 79,06 % | 31,30 % | 40,16 % |

| Llavor | P(òptima) amb 300 | P(òptima) amb 1.000 |
|---|---:|---:|
| 11 | 38,31 % | 39,23 % |
| 22 | 20,81 % | 24,12 % |
| 33 | 30,24 % | 30,54 % |

El guany mitjà és d’**1,51 punts percentuals** i la millora més gran apareix a la llavor 22. Cap de les 12 cerques convergeix. L’excés d’energia inclou penalitzacions, a diferència del sobrecost vàlid. Aquestes mitjanes corresponen a tres instàncies, fet que explica per què el 29,79 % de partida difereix del 28,08 % de l’apartat anterior. Amb els nous angles no es van tornar a comptar les portes.

[Detall de la prova](../results/xy_budget_summary.md) · [Evolució amb el pressupost](../figures/xy_budget.png)

## Fase 2 · Explicar les diferències de rendiment

<a id="condicionada"></a>

### 11. Si obtenim una ruta vàlida, quina probabilitat tenim que sigui òptima?

**18 de desembre de 2026 · Pregunta Q3 del full de ruta**

Imaginem 100 mesures. Si 50 donen una ruta vàlida i 15 d’aquestes són òptimes, tenim un 15 % d’èxit global. Entre les vàlides, l’èxit és de 15 sobre 50, és a dir, un 30 %. La diferència és quines mesures comptem al denominador.

> **P(òptima | vàlida) = P(òptima) / P(vàlida)**
>
> Tota ruta òptima és vàlida. Si P(vàlida) és zero, la probabilitat condicionada queda indefinida. El codi la desa com a `null` i les taules mostren N/D.

Calculem el quocient per a cada instància amb les dades sense arrodonir i després en fem la mitjana. Així totes les instàncies pesen igual. Dividir les dues mitjanes donaria més pes a les instàncies amb més probabilitat de validesa.

| Configuració | P(vàlida) | P(òptima) | **P(òptima ∣ vàlida)** |
|---|---:|---:|---:|
| XY inicial | 22,22 % | 7,41 % | **33,33 %** |
| Row-Swap inicial | 100 % | 33,33 % | **33,33 %** |
| XY, p=1 | 31,04 % | 9,27 % | **28,80 %** |
| Row-Swap, p=1 | 100 % | 62,67 % | **62,67 %** |
| XY, p=2 | 55,39 % | 17,73 % | **32,20 %** |
| Row-Swap, p=2 | 100 % | 92,07 % | **92,07 %** |

**Exemple real.** A la llavor 22, XY amb dues capes genera rutes vàlides amb una probabilitat del 67,62 %, però només un 5,73 % de totes les mesures són òptimes. Entre les vàlides, el percentatge d’òptimes és del **8,47 %**. A la llavor 66, amb el mateix protocol, arriba al **47,47 %**.

#### Resultats condicionats per instància

| Llavor | XY, p=1 | Row-Swap, p=1 | XY, p=2 | Row-Swap, p=2 |
|---|---:|---:|---:|---:|
| 11 | 30,69 % | 52,39 % | 32,26 % | 61,02 % |
| 22 | 27,67 % | 71,03 % | 8,47 % | 99,86 % |
| 33 | 15,85 % | 58,13 % | 37,03 % | 79,10 % |
| 44 | 7,13 % | 62,08 % | 31,44 % | 99,94 % |
| 55 | 3,66 % | 57,56 % | 21,89 % | 99,65 % |
| 66 | 52,04 % | 51,23 % | 47,47 % | 99,50 % |
| 77 | 34,63 % | 76,45 % | 37,04 % | 99,98 % |
| 88 | 34,81 % | 63,29 % | 28,92 % | 88,96 % |
| 99 | 32,41 % | 88,07 % | 28,99 % | 96,63 % |
| 110 | 49,10 % | 46,46 % | 48,46 % | 96,02 % |

**Dues excepcions.** Amb una capa, XY supera Row-Swap entre les rutes vàlides a les llavors 66 i 110, tot i tenir menys èxit global. Amb dues capes, Row-Swap supera XY en les deu instàncies també després de condicionar. Per tant, descartar els resultats invàlids deixa una diferència important entre les configuracions.

#### Què canvia amb més capes d’XY?

Hem aplicat la mateixa fórmula als [resultats desats d’XY profund](../results/xy_deeper.json). La referència és el 33,33 % que obtindríem escollint uniformement entre les sis rutes vàlides.

| Capes XY | P(òptima ∣ vàlida) mitjana | Instàncies que superen 1/3 |
|---|---:|---:|
| 1 | 28,80 % | 4/10 |
| 2 | 32,20 % | 4/10 |
| 3 | 36,38 % | 7/10 |
| 5 | 34,08 % | 6/10 |
| 7 | 36,41 % | 5/10 |
| 9 | 41,89 % | 8/10 |

Entre tres i cinc capes, **P(òptima) puja del 20,72 % al 25,16 % mentre la proporció d’òptimes entre les vàlides baixa del 36,38 % al 34,08 %**. En paral·lel, la validesa passa del 57,59 % al 73,43 %. Aquest cas mostra per què convé seguir les tres mètriques. En la [prova separada de tres instàncies](../results/xy_budget_1000.json), XY amb set capes i 1.000 avaluacions per inici arriba al 39,83 % condicionat.

**Com ho hem comprovat.** Hem reconstruït els 40 estats inicials i els 40 estats finals de la comparació principal amb els angles desats. Hem verificat el quocient i la identitat P(òptima) = P(vàlida) × P(òptima ∣ vàlida) per a cada estat. El camp `p_opt_given_valid` queda incorporat al [comparador](../experiments/compare.py) i al [resum principal](../results/experiments_10_instances.md). Les xifres de les proves ampliades s’han calculat per a aquest quadern a partir dels JSON originals.

### 12. Podem reconstruir la comparació original?

**18 de desembre de 2026 · Verificació de la referència experimental**

Hem fixat la [configuració de referència](../configs/baseline.json) i les empremtes SHA-256 dels dos JSON originals, normalitzant els salts de línia. Hem reconstruït les deu geometries, comprovat els costos de les 512 cadenes de cada instància i regenerat els angles de partida de les 160 cerques.

Les **40 configuracions** coincideixen amb els resultats arxivats. Amb els angles seleccionats hem reconstruït els estats inicials i finals i verificat les mètriques amb tolerància absoluta de 10⁻¹⁰. Hem creuat cada resultat amb el registre de Qiskit de la mateixa llavor, mesclador, profunditat i angles. La tolerància per a la comparació amb els estats compilats és de 10⁻⁸.

La [taula verificada](../results/baseline_audit.csv) inclou qualitat, avaluacions, CX de preparació, CX totals i profunditat. Reutilitzem les optimitzacions i compilacions desades. Aquesta prova comprova la reproducció dels estats amb els angles escollits. La trajectòria completa de COBYLA i el recompte de portes en una nova compilació queden fora d’aquesta verificació.

### 13. Més connexions ens acosten a una ruta òptima?

**18 de desembre de 2026 · Q5, topologia, i Q6, límits del graf**

Cada node és una ruta vàlida amb sortida i retorn a 0. Cada aresta representa un sol intercanvi de posicions. Al graf local podem intercanviar les posicions 1 i 2 o les posicions 2 i 3. El complet afegeix l’intercanvi de les posicions 1 i 3. Prenem la ruta en ordre numèric 0 → 1 → 2 → 3 → 0 com a referència comuna i comprovem també les altres cinc sortides possibles.

![Grafs complet i local per a la llavor 11 amb costos, inici i òptims](../figures/transition_graphs.png)

| Graf | Nodes | Arestes | Veïns per ruta | Distància mitjana entre rutes diferents | Diàmetre |
|---|---:|---:|---:|---:|---:|
| Complet | 6 | 9 | 3 | 1,4 | 2 |
| Local | 6 | 6 | 2 | 1,8 | 3 |

Tots dos grafs són connexos. El diàmetre és el nombre màxim d’intercanvis que calen per anar d’una ruta a una altra pel camí més curt. **El graf complet escurça alguns camins, però deixa intacta la distància a l’òptim més proper.**

Per què? Amb tres posicions lliures, intercanviar la primera i l’última transforma 0 → a → b → c → 0 en 0 → c → b → a → 0. És el mateix recorregut en sentit contrari. En aquest TSP simètric les tres arestes addicionals uneixen rutes de cost idèntic. A la figura, la ruta inicial i la seva inversa mesuren 1,5188. En tots dos grafs podem arribar a una ruta òptima de longitud 1,5087 amb un sol intercanvi adjacent.

En **9 de les 10 instàncies** la ruta de referència queda a un intercanvi d’una òptima. A la llavor 44 ja és òptima. Hem verificat la mateixa igualtat de distàncies entre grafs per a les 60 combinacions d’instància i ruta de partida. La distància a l’òptim serveix per interpretar aquest resultat perquè hem enumerat les solucions.

**Què falta per respondre Q6?** Una capa aplica diverses rotacions successives. Les amplituds poden arribar a la mateixa ruta per camins diferents i interferir. La mateixa distància mínima és compatible amb probabilitats d’èxit diferents. Amb cinc ciutats, intercanviar dues posicions ja no inverteix tot el recorregut i cal tornar a comprovar el resultat.

**Control per al pilot.** Intercanviar qualsevol parella de ciutats o qualsevol parella de posicions dona el mateix conjunt de veïns a cada ruta. Les proves confirmen que aquesta equivalència es perd si restringim les parelles a índexs consecutius. A la ruta 0 → 1 → 3 → 2 → 0, les ciutats 1 i 2 ocupen posicions separades. En estudiar la topologia caldrà aplicar intercanvis de posicions en les dues variants i documentar l’ordre de les rotacions.

[Mètriques per instància](../results/transition_graphs.csv) · [Construcció dels grafs](../analysis/connectivity.py) · [Proves automàtiques](../tests/test_research.py)

<a id="conclusions"></a>

## Què sabem i què queda obert?

**Resultat més sòlid.** En les deu instàncies i amb el protocol estudiat, Row-Swap de dues capes obté la millor probabilitat òptima mitjana. La diferència respecte d’XY persisteix entre les rutes vàlides. Preparar l’estat de Row-Swap és una part important del cost del circuit.

**Límit de la interpretació.** Condicionar les mesures no aïlla l’efecte del mesclador. Durant el circuit, XY pot passar per configuracions invàlides i acumular fases diferents. També canvien l’estat inicial i el cost de preparació. Amb una sola mida, simulació ideal i quatre inicis per profunditat, encara no podem inferir el rendiment en maquinari real, l’escalabilitat ni un avantatge quàntic.

**Pregunta per al pròxim experiment.** Què canvia si mantenim Row-Swap i substituïm la superposició uniforme per una ruta concreta? Compararem qualitat i cost total, inclosa la preparació. Abans d’estudiar els intercanvis locals caldrà precisar si intercanviem ciutats (files) o posicions de la ruta (columnes).

## Com ampliar el quadern

Afegim cada resultat nou al final de la fase corresponent, abans de les conclusions. Numerem la pròxima entrada com a **14** i hi anotem la data, la pregunta, què hem canviat i què hem mantingut fix, les dades per instància o l’enllaç, la interpretació i els límits. Si revisem un resultat anterior, deixem constància del motiu i de la data de la revisió.
