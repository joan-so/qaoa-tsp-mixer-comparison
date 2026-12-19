# QAOA TSP: 10 instancies

Simulacio ideal de quatre ciutats. Es comparen configuracions completes amb estats inicials diferents.

Llavors de les instancies: [11, 22, 33, 44, 55, 66, 77, 88, 99, 110].
COBYLA sense graella: 4 inicis, maxim 300 avaluacions per inici; tol=1e-06; llavor dels angles=11.
Mateixos angles inicials per als dos mixers. El resultat es tria per energia minima, no per probabilitat optima.

## Resum entre instancies

La desviacio estandard (DE) descriu la variacio entre instancies; no es un interval de confianca.

P(opt\|valid) = P(opt) / P(valid). Indica quina proporció de les rutes vàlides són òptimes. Calculem la mitjana dels quocients per instància. Si P(valid) és zero, el quocient queda indefinit (N/D) i s’exclou de la mitjana.

| Mixer | p | P(valid) mitjana | P(opt) mitjana +/- DE | P(opt\|valid) mitjana | P(opt) mediana | Gap valid mitja | Avaluacions mitjanes | Convergides |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XY | 1 | 31.04% | 9.27% +/- 6.49% | 28.80% | 8.39% | 11.64% | 240.6 | 40/40 |
| Row-Swap | 1 | 100.00% | 62.67% +/- 12.70% | 62.67% | 60.10% | 1.64% | 1025.0 | 18/40 |
| XY | 2 | 55.39% | 17.73% +/- 7.65% | 32.20% | 16.88% | 9.61% | 915.3 | 22/40 |
| Row-Swap | 2 | 100.00% | 92.07% +/- 12.81% | 92.07% | 98.07% | 0.18% | 1199.2 | 1/40 |

## Comparacions aparellades

- p=1: Row-Swap te mes P(opt) en 10/10 instancies; diferencia mitjana 53.39 punts percentuals.
- p=2: Row-Swap te mes P(opt) en 10/10 instancies; diferencia mitjana 74.34 punts percentuals.
- XY: p=2 millora P(opt) respecte p=1 en 9/10 instancies i redueix energia en 10/10. Les optimitzacions son independents.
- Row-Swap: p=2 millora P(opt) respecte p=1 en 10/10 instancies i redueix energia en 10/10. Les optimitzacions son independents.

## Resultats per instancia

| Instancia | Mixer | p | P(valid) | P(opt) | P(opt\|valid) | Energia | Gap valid | Avaluacions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 11 | XY | 1 | 40.48% | 12.42% | 30.69% | 3.374232 | 2.36% | 223 |
| 11 | Row-Swap | 1 | 100.00% | 52.39% | 52.39% | 1.523282 | 0.97% | 712 |
| 11 | XY | 2 | 68.51% | 22.10% | 32.26% | 2.849536 | 2.81% | 796 |
| 11 | Row-Swap | 2 | 100.00% | 61.02% | 61.02% | 1.514861 | 0.41% | 1192 |
| 22 | XY | 1 | 18.02% | 4.99% | 27.67% | 7.078117 | 3.96% | 206 |
| 22 | Row-Swap | 1 | 100.00% | 71.03% | 71.03% | 2.974078 | 1.10% | 1061 |
| 22 | XY | 2 | 67.62% | 5.73% | 8.47% | 4.961822 | 12.10% | 884 |
| 22 | Row-Swap | 2 | 100.00% | 99.86% | 99.86% | 2.941932 | 0.01% | 1200 |
| 33 | XY | 1 | 29.88% | 4.74% | 15.85% | 3.938381 | 22.02% | 221 |
| 33 | Row-Swap | 1 | 100.00% | 58.13% | 58.13% | 1.587687 | 0.35% | 796 |
| 33 | XY | 2 | 64.45% | 23.86% | 37.03% | 3.099619 | 10.87% | 734 |
| 33 | Row-Swap | 2 | 100.00% | 79.10% | 79.10% | 1.584943 | 0.17% | 1200 |
| 44 | XY | 1 | 29.63% | 2.11% | 7.13% | 4.475575 | 28.53% | 198 |
| 44 | Row-Swap | 1 | 100.00% | 62.08% | 62.08% | 1.972226 | 0.92% | 1030 |
| 44 | XY | 2 | 59.26% | 18.63% | 31.44% | 3.501226 | 13.69% | 1003 |
| 44 | Row-Swap | 2 | 100.00% | 99.94% | 99.94% | 1.954338 | 0.00% | 1200 |
| 55 | XY | 1 | 29.90% | 1.09% | 3.66% | 4.240394 | 17.90% | 229 |
| 55 | Row-Swap | 1 | 100.00% | 57.56% | 57.56% | 2.138942 | 2.70% | 1200 |
| 55 | XY | 2 | 53.11% | 11.63% | 21.89% | 3.802581 | 12.24% | 1015 |
| 55 | Row-Swap | 2 | 100.00% | 99.65% | 99.65% | 2.084210 | 0.07% | 1200 |
| 66 | XY | 1 | 32.88% | 17.11% | 52.04% | 3.062689 | 6.51% | 244 |
| 66 | Row-Swap | 1 | 100.00% | 51.23% | 51.23% | 1.447797 | 3.36% | 1199 |
| 66 | XY | 2 | 60.14% | 28.55% | 47.47% | 2.490011 | 6.16% | 1198 |
| 66 | Row-Swap | 2 | 100.00% | 99.50% | 99.50% | 1.401432 | 0.05% | 1200 |
| 77 | XY | 1 | 24.72% | 8.56% | 34.63% | 4.353816 | 10.51% | 214 |
| 77 | Row-Swap | 1 | 100.00% | 76.45% | 76.45% | 1.856312 | 1.79% | 1200 |
| 77 | XY | 2 | 40.82% | 15.12% | 37.04% | 3.616728 | 10.79% | 821 |
| 77 | Row-Swap | 2 | 100.00% | 99.98% | 99.98% | 1.823768 | 0.01% | 1200 |
| 88 | XY | 1 | 23.62% | 8.22% | 34.81% | 3.873408 | 10.16% | 289 |
| 88 | Row-Swap | 1 | 100.00% | 63.29% | 63.29% | 1.618170 | 1.45% | 1200 |
| 88 | XY | 2 | 40.96% | 11.85% | 28.92% | 3.617469 | 12.53% | 880 |
| 88 | Row-Swap | 2 | 100.00% | 88.96% | 88.96% | 1.601975 | 0.44% | 1200 |
| 99 | XY | 1 | 38.46% | 12.46% | 32.41% | 3.470742 | 10.03% | 272 |
| 99 | Row-Swap | 1 | 100.00% | 88.07% | 88.07% | 1.672403 | 1.64% | 652 |
| 99 | XY | 2 | 41.96% | 12.16% | 28.99% | 2.978133 | 10.50% | 936 |
| 99 | Row-Swap | 2 | 100.00% | 96.63% | 96.63% | 1.653145 | 0.47% | 1200 |
| 110 | XY | 1 | 42.83% | 21.03% | 49.10% | 2.512699 | 4.44% | 310 |
| 110 | Row-Swap | 1 | 100.00% | 46.46% | 46.46% | 1.207834 | 2.14% | 1200 |
| 110 | XY | 2 | 57.03% | 27.64% | 48.46% | 2.263352 | 4.45% | 886 |
| 110 | Row-Swap | 2 | 100.00% | 96.02% | 96.02% | 1.184869 | 0.20% | 1200 |

## Interpretacio i limits

- P(opt): probabilitat ideal per mesura d'obtenir qualsevol ruta optima, amb els angles seleccionats.
- Gap valid: cost mitja condicionat a una ruta valida / cost optim - 1. Zero es el millor valor.
- Les energies brutes no es comparen directament entre instancies amb distancies diferents.
- Pressupost maxim igual (1200 avaluacions per configuracio); consum real variable. No es una comparacio a consum exacte igual.
- XY comenca amb P(valid)=22.22%; Row-Swap amb P(valid)=100%. La diferencia no es pot atribuir nomes al mixer.
- S'utilitza un sol conjunt de quatre inicis per profunditat, compartit entre instancies; falta estudiar altres llavors d'optimitzacio.
- Deu instancies petites son evidencia exploratoria, no una demostracio de superioritat general ni d'avantatge quantic.
- Sense soroll ni mesures finites. No s'ha executat maquinari real.
