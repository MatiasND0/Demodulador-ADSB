# Análisis e iteraciones de la antena patch con ranura U

Actualizado: 2026-12-15 01:11 UTC. Documento de trabajo; las corridas en curso se identifican explícitamente.

## Objetivo y decisiones del usuario

- Adaptar un único puerto de **50 Ω** con **S11 ≤ −10 dB exactamente en 930 y 1090 MHz**.
- Placa completa, incluido plano de masa, de **96 × 96 mm**, inferior a 100 × 100 mm.
- **FR4 de 1,6 mm**. Modelo inicial: εr = 4,4 y tanδ equivalente a 0,02 a 1 GHz.
- Se interpreta “patch tipo U” como un patch rectangular con una **ranura U recortada**. La U queda abierta hacia +Y.
- El usuario autorizó varias iteraciones y subagentes para explorar combinaciones diferentes. También indicó: **“Por ahora alcanza con adaptar ambas frecuencias”** al preguntar por igualdad de polarización. Por tanto, se permite explorar dos modos con polarizaciones distintas; no se ha impuesto una polarización común.
- La instalación de MATLAB no se encontró en las ubicaciones accesibles de la PC. Se preparó Python + openEMS localmente en esta carpeta.

**Estado al actualizar:** todavía no se declara un diseño final aprobado. Un mínimo cercano a la frecuencia buscada no equivale a cumplir en el punto exacto, y una corrida temporal terminada no equivale a convergencia de malla ni a validación de hardware.

## Modelo electromagnético y significado de los parámetros

La implementación está en [simulate.py](simulate.py); el lanzador [run.sh](run.sh) activa las rutas de bibliotecas locales. El motor resuelve FDTD 3D; las curvas no son una aproximación de circuito ni una fórmula de resonancia.

| Parámetro | Definición |
|---|---|
| `--width W`, `--length L` | Ancho X y largo Y del patch, centrado en (0,0). Todas las dimensiones CAD están en mm. |
| `--slot-width A` | Distancia entre ejes de los dos brazos de la U, no ancho del corte. |
| `--slot-height H` | Longitud entre ejes de cada brazo, desde la base hasta la punta. |
| `--slot-bottom B` | Coordenada Y del eje de la base horizontal. |
| `--slot-gap G` | Ancho del corte sin cobre. |
| `--feed-x Xf`, `--feed Yf` | Posición del puerto vertical entre masa y patch. Debe caer dentro de cobre y fuera de la ranura. |
| `--mesh M` | Paso nominal XY cerca del patch; la malla es no uniforme, con refinamiento de bordes. No significa que todas las celdas midan M. |
| `--end-criteria C` | Criterio de energía relativa del solver; 10⁻³, 10⁻⁴ y 10⁻⁵ corresponden a −30, −40 y −50 dB. |
| `--steps N` | Tope de pasos, distinto del número realmente ejecutado. |
| `--engine fastest` / `cpu` | Motor heredado SSE comprimido por defecto o backend CPU experimental incluido en openEMS. |

El recorrido central de la ranura es `(-A/2, B+H) → (-A/2, B) → (A/2, B) → (A/2, B+H)`, con corte de ancho G. El radiador se construye como cinco rectángulos de cobre sin solapamiento que dejan libre esa U. La masa inferior es continua, de 96 × 96 mm.

El cobre se modela como **lámina PEC de espesor cero**. La alimentación es un **puerto lumped vertical ideal de 50 Ω**, no un SMA físico ni una sonda con diámetro calibrado. El FR4 usa conductividad constante `σ = 2π·1 GHz·ε0·4,4·0,02`; por eso tanδ no es constante con frecuencia. Hay cuatro celdas en el espesor de 1,6 mm. La caja de aire ocupa X,Y de −200 a +200 mm y Z de −160 a +200 mm, con seis fronteras **PML de ocho celdas**. El aire admite celdas de hasta 8 mm.

La excitación gaussiana tiene centro 1025 MHz y semiancho 425 MHz. El posprocesado usa 600–1450 MHz con paso de 1 MHz, incluyendo exactamente los dos objetivos. Se exportan S11, impedancia y fracción de potencia aceptada `1−|S11|²`. La potencia aceptada no equivale a potencia radiada: parte se disipa en el FR4.

Con `--farfield` se registran superficies NF2FF para 930 y 1090 MHz; se calculan eficiencia, directividad y ganancia realizada. Los patrones usan θ cada 3° y φ cada 5°. La ganancia realizada incluye desadaptación. Un posprocesado posterior no puede recuperar campos que no se registraron durante la corrida.

## Diseño inicial y por qué se abandonó

La primera semilla analítica fue patch 84 × 65,4 mm, U de A=40, H=20, B=−5, G=1,5 mm y puerto (0,−20) mm. El patch rectangular sin U se estimó cerca de 1090 MHz por fórmula clásica, pero la corrida dio un mínimo en 1053 MHz. La U grande separó los mínimos hacia aproximadamente 700 y 1364 MHz y dejó muy mala adaptación en las frecuencias objetivo.

La repetición de esa U con malla nominal de 2 mm confirmó el fallo en 930/1090, pero movió el mínimo superior a 1403 MHz: el desplazamiento de 39 MHz demuestra que **no hubo convergencia completa de malla** de ese diseño. La estabilidad de S11 cerca de 0 dB en los objetivos solamente permite concluir que falla allí.

Los resultados originales se conservan en [results/RESULTADOS.md](results/RESULTADOS.md) y [comparación original](results/comparison.png). Ese informe es histórico; no representa automáticamente las iteraciones nuevas.

## Estrategias exploradas en paralelo

| Familia | Idea y alcance | Responsable / notas |
|---|---|---|
| `dm_*` | Patch rectangular con U muy pequeña cerca del borde +Y y sonda desplazada en X e Y. Se busca excitar dos modos ortogonales y ajustar principalmente W y L. | [Modos ortogonales](agents/dual_modes.md) |
| `uo_*` | U moderada cerca del borde +Y, también con sonda fuera del eje. La ranura perturba los modos sin el gran desvío de corriente de la U inicial. | [U cerca del borde](agents/u_offset.md) |
| `uc_*` | U angosta y profunda con sonda centrada X=0, primero debajo y luego dentro de la lengua central. Familia alternativa simétrica. | [U centrada](agents/u_centered.md) |
| `val_*` | Validación del candidato con malla más fina y criterio temporal más estricto; no es otra semilla geométrica. | Agente principal |

La hipótesis de modos ortogonales permite dos frecuencias próximas, pero puede dar polarizaciones lineales diferentes. Esa consecuencia debe verificarse en campos, no deducirse solamente de S11. La U pequeña se conserva como geometría solicitada; no se afirma que ella por sí sola produzca ambas bandas.

En `dm_01`, un ajuste auxiliar de dos impedancias Lorentz dio polos de 952,67 y 1107,06 MHz, R≈47,05/49,90 Ω, Q≈38,39/36,40 e inductancia equivalente de sonda ≈0,98 nH, con error RMS de impedancia de 0,99 Ω entre 850 y 1200 MHz. Ese ajuste **solo guió el escalado**; los resultados aceptados provienen de FDTD. Los nuevos tamaños se estimaron usando la relación inversa longitud/frecuencia y se volvieron a simular.

## Inventario de corridas y parámetros exactos

En la columna U se usa `A/H/B/G`; el puerto se expresa `Xf,Yf`. “Legacy” significa el motor `fastest` que los registros identifican como SSE comprimido. Los JSON de cada corrida son la fuente de sus parámetros.

| Corrida | Patch W×L mm | U A/H/B/G mm | Puerto mm | Malla mm | Motor / hilos | Criterio / máximo de pasos | Parámetros |
|---|---:|---|---|---:|---|---|---|
| `plain` | 84×65.4 | — | 0,-20 | 3 | legacy / 4 | 0.0001 / 80000 | [JSON](results/plain/parameters.json) |
| `u` | 84×65.4 | 40/20/-5/1.5 | 0,-20 | 3 | legacy / 4 | 0.0001 / 80000 | [JSON](results/u/parameters.json) |
| `u_fine` | 84×65.4 | 40/20/-5/1.5 | 0,-20 | 2 | legacy / 4 | 0.0001 / 160000 | [JSON](results/u_fine/parameters.json) |
| `dm_01` | 74×63.2 | 8/4/24/1.5 | 18,-18 | 3 | legacy / 2 | 0.001 / 160000 | [JSON](results/dm_01/parameters.json) |
| `dm_02` | 76×64.2 | 8/4/24/1.5 | 19,-18 | 3 | cpu / 1 | 0.0001 / 160000 | [JSON](results/dm_02/parameters.json) |
| `uo_01` | 74×62 | 20/7/20/1.5 | 20,-19 | 3 | legacy / 2 | 0.001 / 160000 | [JSON](results/uo_01/parameters.json) |
| `uo_02` | 75.3×61.65 | 20/7/20/1.5 | 20,-19 | 3 | cpu / 1 | 0.0001 / 160000 | [JSON](results/uo_02/parameters.json) |
| `uc_tall1` | 84×63 | 12/40/-25/1.5 | 0,-29 | 3 | legacy / 2 | 0.001 / 160000 | [JSON](results/uc_tall1/parameters.json) |
| `uc_tall2` | 84×64.5 | 12/32/-25/1.5 | 0,-20 | 3 | cpu / 1 | 0.0001 / 160000 | [JSON](results/uc_tall2/parameters.json) |
| `val_dm02_m2` | 76×64.2 | 8/4/24/1.5 | 19,-18 | 2 | cpu / 1 | 1e-05 / 300000 | [JSON](results/val_dm02_m2/parameters.json) |

## Resultados en los puntos exactos y estado de aceptación

Los valores de las corridas completas se leen de `summary.json`. Los espectros truncados observados mientras corre el solver son diagnósticos provisionales y se excluyen de la tabla de aprobación. Un resultado que falla el control de pasividad no se convierte en válido por tener algún mínimo atractivo.

| Corrida | S11 930 MHz (dB) | S11 1090 MHz (dB) | Mínimos relevantes: MHz / dB | Estado / fuente |
|---|---:|---:|---|---|
| `plain` | -0.244 | -1.942 | 1053 / -22.93 | No cumple ambos objetivos; [resumen](results/plain/summary.json) |
| `u` | -0.080 | -0.062 | 700 / -13.44, 1364 / -11.67 | No cumple ambos objetivos; [resumen](results/u/summary.json) |
| `u_fine` | -0.077 | -0.049 | 710 / -14.05, 1403 / -12.88 | No cumple ambos objetivos; [resumen](results/u_fine/summary.json) |
| `dm_01` | -2.603 | -6.030 | 955 / -24.63, 1108 / -46.76 | No cumple ambos objetivos; [resumen](results/dm_01/summary.json) |
| `dm_02` | -35.824 | -32.680 | 930 / -35.82, 1090 / -32.68 | Cumple S11 en esta corrida; falta validación final; [resumen](results/dm_02/summary.json) |
| `uo_01` | -5.601 | -14.942 | 946 / -31.41, 1084 / -29.22 | No cumple ambos objetivos; [resumen](results/uo_01/summary.json) |
| `uo_02` | -27.628 | -29.555 | 930 / -27.63, 1090 / -29.56 | Cumple S11 en esta corrida; falta validación final; [resumen](results/uo_02/summary.json) |
| `uc_tall1` | −0,088¹ | −5,62¹ | 740 / −6,26; 1114 / −15,14¹ | **Rechazada por pasividad**; [registro](results/uc_tall1.log) |
| `uc_tall2` | -1.527 | -4.758 | 1058 / -7.92 | No cumple ambos objetivos; [resumen](results/uc_tall2/summary.json) |
| `val_dm02_m2` | Pendiente | Pendiente | Pendiente | En ejecución al actualizar; [registro](results/val_dm02_m2.log) |

¹ Diagnóstico de archivos de puerto de `uc_tall1`, registrado por su subagente; **no es un resultado aceptado**. El control global detectó máximo |S11|=1,0366 a 622 MHz (umbral del programa: 1,02). No se omitió el control para aprobarla. La segunda corrida de esa familia usó criterio más estricto y terminó sin ese rechazo, pero su adaptación siguió fallando.

## Convergencia temporal y costo de cada corrida

Los datos siguientes se extraen del registro original del solver. Llegar a la energía requerida verifica la condición de parada temporal; no demuestra convergencia espacial ni precisión de fabricación. El tiempo de pared depende de otras corridas simultáneas y no es una comparación de rendimiento controlada entre familias.

| Corrida | Celdas | Δt (ps) | Criterio alcanzado / pasos | Tiempo solver (s) | Registro |
|---|---:|---:|---|---:|---|
| `plain` | 372372 | 0.7262 | -41.51 dB / 31506 | 130.01 | [log](results/plain.log) |
| `u` | 458490 | 0.3874 | -40.71 dB / 63714 | 378.411 | [log](results/u.log) |
| `u_fine` | 601524 | 0.3954 | -42.12 dB / 52974 | 372.109 | [log](results/u_fine.log) |
| `dm_01` | 396738 | 0.8194 | -38.18 dB / 31710 | 307.339 | [log](results/dm_01.log) |
| `dm_02` | 401760 | 0.8039 | -43.99 dB / 42479 | 204.949 | [log](results/dm_02.log) |
| `uo_01` | 406720 | 0.8179 | -32.91 dB / 30765 | 312.327 | [log](results/uo_01.log) |
| `uo_02` | 406720 | 0.8194 | -47.11 dB / 37695 | 204.958 | [log](results/uo_02.log) |
| `uc_tall1` | 411804 | 0.8998 | -33.79 dB / 20235 | 236.958 | [log](results/uc_tall1.log) |
| `uc_tall2` | 406782 | 0.6582 | -41.63 dB / 25090 | 116.896 | [log](results/uc_tall2.log) |
| `val_dm02_m2` | 613800 | 0.3954 | En curso / pendiente | — | [log](results/val_dm02_m2.log) |

## Intento de malla fina interrumpido

La primera `u_fine` se interrumpió deliberadamente: el cruce entre líneas regulares y refinamientos de borde dejó celdas de aproximadamente **0,083 mm**, con Δt≈0,1042 ps. El solver advertía que el paso era muy pequeño y que el máximo de pasos era menor a tres longitudes de excitación. No produjo una curva final aceptada. Se corrigió la combinación de líneas para excluir puntos regulares demasiado próximos a anclajes de borde y se volvió a ejecutar con el nombre `u_fine`.

Los datos abortados están en [.tools/aborted-u-fine/](.tools/aborted-u-fine/) y su [registro](.tools/aborted-u-fine.log). Comparten la geometría de la U inicial: W84/L65,4/U40/20/−5/1,5, puerto (0,−20), malla solicitada 2 mm, cuatro hilos, máximo 160000 pasos y criterio 10⁻⁴. **No se usan como resultado de diseño.**

## Cambio de motor y comprobación de equivalencia corta

Para acelerar la búsqueda se compararon dos motores incluidos en la misma compilación openEMS sobre **la misma geometría y 5000 pasos**, con un hilo por motor. El código y el registro están en [.tools/engine-benchmark/](.tools/engine-benchmark/) y [log.txt](.tools/engine-benchmark/log.txt).

| Motor | Tiempo total medido |
|---|---:|
| CPU experimental (`cpu`) | 39,8 s |
| Heredado (`multithreaded`) | 103,7 s |

La máxima diferencia de voltaje de puerto, normalizada al pico de referencia, fue **3,779459859×10⁻⁷** (≈0,378 partes por millón). Los arrays tenían la misma forma y la comprobación exigía error relativo inferior a 10⁻⁴. Esta prueba indicó una aceleración de aproximadamente 2,6 veces bajo esa carga y justificó usar `cpu` en la búsqueda.

**La prueba de 5000 pasos no fue una simulación de antena convergida:** la excitación se recortó y ambas corridas llegaron al máximo antes de su criterio de energía. No demuestra por sí sola S11 final, convergencia de malla, eficiencia o igualdad de los motores durante un decaimiento completo. El candidato final requiere comprobación separada con el motor original.

## Comandos de las corridas

Los comandos siguientes se reconstruyen de los parámetros guardados. Las corridas ya existen: para ejecutarlas de nuevo debe cambiarse `--name`; el programa rechaza sobrescribir una simulación existente. `--post` reutiliza datos con los mismos parámetros y exige que los campos NF2FF existan si se solicita far-field.

### `plain`

```bash
./run.sh --case plain --name plain --width 84 --length 65.4 --feed-x 0 --feed -20 --mesh 3 --threads 4 --engine fastest --end-criteria 0.0001 --steps 80000 --farfield > results/plain.log 2>&1
```

### `u`

```bash
./run.sh --case u --name u --width 84 --length 65.4 --feed-x 0 --feed -20 --slot-width 40 --slot-height 20 --slot-bottom -5 --slot-gap 1.5 --mesh 3 --threads 4 --engine fastest --end-criteria 0.0001 --steps 80000 --farfield > results/u.log 2>&1
```

### `u_fine`

```bash
./run.sh --case u --name u_fine --width 84 --length 65.4 --feed-x 0 --feed -20 --slot-width 40 --slot-height 20 --slot-bottom -5 --slot-gap 1.5 --mesh 2 --threads 4 --engine fastest --end-criteria 0.0001 --steps 160000 --farfield > results/u_fine.log 2>&1
```

### `dm_01`

```bash
./run.sh --case u --name dm_01 --width 74 --length 63.2 --feed-x 18 --feed -18 --slot-width 8 --slot-height 4 --slot-bottom 24 --slot-gap 1.5 --mesh 3 --threads 2 --engine fastest --end-criteria 0.001 --steps 160000 > results/dm_01.log 2>&1
```

### `dm_02`

```bash
./run.sh --case u --name dm_02 --width 76 --length 64.2 --feed-x 19 --feed -18 --slot-width 8 --slot-height 4 --slot-bottom 24 --slot-gap 1.5 --mesh 3 --threads 1 --engine cpu --end-criteria 0.0001 --steps 160000 > results/dm_02.log 2>&1
```

### `uo_01`

```bash
./run.sh --case u --name uo_01 --width 74 --length 62 --feed-x 20 --feed -19 --slot-width 20 --slot-height 7 --slot-bottom 20 --slot-gap 1.5 --mesh 3 --threads 2 --engine fastest --end-criteria 0.001 --steps 160000 > results/uo_01.log 2>&1
```

### `uo_02`

```bash
./run.sh --case u --name uo_02 --width 75.3 --length 61.65 --feed-x 20 --feed -19 --slot-width 20 --slot-height 7 --slot-bottom 20 --slot-gap 1.5 --mesh 3 --threads 1 --engine cpu --end-criteria 0.0001 --steps 160000 > results/uo_02.log 2>&1
```

### `uc_tall1`

```bash
./run.sh --case u --name uc_tall1 --width 84 --length 63 --feed-x 0 --feed -29 --slot-width 12 --slot-height 40 --slot-bottom -25 --slot-gap 1.5 --mesh 3 --threads 2 --engine fastest --end-criteria 0.001 --steps 160000 > results/uc_tall1.log 2>&1
```

### `uc_tall2`

```bash
./run.sh --case u --name uc_tall2 --width 84 --length 64.5 --feed-x 0 --feed -20 --slot-width 12 --slot-height 32 --slot-bottom -25 --slot-gap 1.5 --mesh 3 --threads 1 --engine cpu --end-criteria 0.0001 --steps 160000 > results/uc_tall2.log 2>&1
```

### `val_dm02_m2`

```bash
./run.sh --case u --name val_dm02_m2 --width 76 --length 64.2 --feed-x 19 --feed -18 --slot-width 8 --slot-height 4 --slot-bottom 24 --slot-gap 1.5 --mesh 2 --threads 1 --engine cpu --end-criteria 1e-05 --steps 300000 > results/val_dm02_m2.log 2>&1
```

## Instalación, comprobaciones y trazabilidad

El paquete `openems` no tenía candidato en los repositorios disponibles. La instalación global de dependencias mediante `sudo` requería contraseña. Se evitó modificar paquetes del sistema: los fuentes oficiales se clonaron en `.tools/openEMS-Project`, bibliotecas Debian se descargaron y extrajeron en `.tools/sysroot`, y se compilaron fparser, CSXCAD y openEMS en `.tools/openems`. Python usa el entorno aislado `.venv`.

- Revisiones upstream: [.tools/source-versions.txt](.tools/source-versions.txt).
- Versiones Python: [requirements-lock.txt](requirements-lock.txt).
- Registros de compilación: `.tools/fparser-build.log`, `.tools/csxcad-build.log`, `.tools/openems-build.log`, `.tools/csxcad-python.log`, `.tools/openems-python.log`.
- Cada corrida guarda `parameters.json`, `model.xml`, curvas y registros. Las corridas nuevas posteriores a la incorporación de la copia de trazabilidad guardan además `source.py`.
- `./run.sh --check` comprueba geometría de referencia, área recortada, puntos libres de ranura y alimentación en cobre. Se agregaron comprobaciones de la U pequeña y del filtrado de líneas.
- El simulador comprueba resultados finitos y rechaza máximo |S11|>1,02 en 600–1450 MHz. Esa tolerancia no elimina la obligación de comprobar convergencia.
- Se ejecutaron `python3 -m py_compile simulate.py`, `bash -n run.sh` y `pip check`; las dependencias no presentaron conflictos en la instalación preparada.

## Límites, pendientes y criterio de cierre

Para aprobar un candidato se deben conservar S11≤−10 dB en **ambos puntos exactos** en una corrida temporal suficientemente decaída, comprobar sensibilidad al refinamiento de malla y contrastar el backend experimental con el motor original. Los mínimos, anchos de banda, eficiencia, directividad y ganancia deben identificarse por corrida; no se deben mezclar métricas de geometrías o mallas distintas.

No se modelaron SMA, coaxial, cobre finito, pérdidas de conductor reales, carcasa, tolerancias ni dispersión medida del FR4. No se hizo medición con VNA. La elección de polarizaciones distintas fue permitida para esta búsqueda de adaptación, pero puede afectar la recepción real de cada señal. Un diseño que cumple S11 en este modelo requiere ajuste y medición antes de considerarse listo para fabricar.

### Fuentes y referencias de contexto

- [Tutorial oficial Simple Patch Antenna de openEMS](https://docs.openems.de/en/latest/python/openEMS/Tutorials/Simple_Patch_Antenna.html): base de la implementación.
- [U-Slot Patch Principle and Design Methodology](https://arxiv.org/abs/1906.00252): fundamento de resonadores acoplados; no suministra las dimensiones finales de este proyecto.
- [Dual band Microstrip Antennas, sección 2.7.1](https://spectrum.library.concordia.ca/id/eprint/975279/1/MR28907.pdf): referencia contextual registrada por el subagente para modos ortogonales.
- [Ansari et al., 2008](https://www.ijmot.com/ijmot/uploaded/uyp1121200713307c6g.pdf): referencia contextual de la familia de ranura U; su sustrato de aire grueso no se trasladó directamente al FR4 de 1,6 mm.

Las cifras numéricas de este documento se apoyan en archivos locales enlazados, no en las referencias bibliográficas. Los resultados provisionales históricos de espectros truncados se descartaron en favor de los datos finales cuando estuvieron disponibles.
