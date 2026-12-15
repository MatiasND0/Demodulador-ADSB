# Patch con ranura U: 930 / 1090 MHz

Simulación FDTD 3D mediante Python + openEMS. La geometría inicial cabe en una
placa de 96 × 96 mm. Los resultados evalúan la propuesta inicial, no certifican
que esté adaptada en ambas frecuencias.

**Corridas terminadas:** la U inicial no cumple en 930/1090 MHz. Ver
[informe y comparación de mallas](results/RESULTADOS.md).

## Ejecutar

Desde esta carpeta, con la instalación local ya preparada:

```bash
./run.sh --check
./run.sh --case plain --name plain > results/plain.log 2>&1
./run.sh --case u --name u --farfield > results/u.log 2>&1
./run.sh --case u --name u_fine --mesh 2 --steps 160000 --farfield > results/u_fine.log 2>&1
```

Cada corrida usa cuatro hilos. Los nombres deben ser nuevos para evitar
sobrescribir simulaciones. Para repetir solo el posprocesado, agregar `--post`
al mismo comando, conservando caso, nombre y parámetros de malla/geometría.

Salidas por corrida en `results/<nombre>/`: geometría PNG, modelo XML, S11 e
impedancia CSV/PNG, parámetros JSON y resumen JSON. Con `--farfield`, también
patrones de radiación en 930 y 1090 MHz, eficiencia y ganancia realizada.
El registro del solver conserva el decaimiento de energía y el motivo de parada.

## Geometría y materiales

- Placa y masa inferior: 96 × 96 mm; FR4 de 1,6 mm.
- Patch superior centrado: ancho X = 84 mm, largo Y = 65,4 mm.
- Ranura de 1,5 mm, con recorrido central
  `(-20,15) → (-20,-5) → (20,-5) → (20,15)` en mm.
- Puerto vertical ideal de 50 Ω en `(0,-20)`, entre masa y patch.
- FR4: εr = 4,4 y conductividad equivalente a tanδ = 0,02 a 1 GHz.
  La conductividad se mantiene constante; tanδ cambia con la frecuencia.
- Cobre modelado como lámina PEC de espesor cero. Sin SMA ni cable.
- Espacio libre, seis fronteras PML de ocho celdas. Posprocesado 600–1450 MHz,
  para localizar también resonancias que quedaron fuera de la banda objetivo.
- Excitación gaussiana, máximo 80 000 pasos por defecto (160 000 en la corrida fina),
  parada por energía relativa 10⁻⁴.
- Malla no uniforme: refinamiento XY alrededor del patch y cuatro celdas en el
  espesor del sustrato. `--mesh` controla el paso nominal XY; aire hasta 8 mm.
- Far-field integrado sobre la caja NF2FF, patrón angular cada 3° en θ y 5° en φ.
  Ganancia realizada = directividad × eficiencia de radiación × adaptación.

## Instalación local

`.venv/` contiene Python y sus dependencias; `.tools/openems/` contiene el motor.
Las bibliotecas Debian necesarias se descargaron y extrajeron en
`.tools/sysroot/`, sin instalar paquetes del sistema. `run.sh` configura sus rutas.
Los fuentes oficiales están en `.tools/openEMS-Project/`; las revisiones usadas
están en `.tools/source-versions.txt` y los registros de compilación en `.tools/`.
`requirements-lock.txt` registra las versiones Python de esta instalación.

Modelo basado en el [tutorial oficial Simple Patch Antenna](https://docs.openems.de/en/latest/python/openEMS/Tutorials/Simple_Patch_Antenna.html).
El código adaptado se distribuye bajo GPL-3.0-or-later; ver la licencia del motor
en `.tools/openEMS-Project/openEMS/COPYING`.

## Límites

Una buena adaptación no garantiza buena recepción: revisar eficiencia, ganancia,
polarización y orientación. La simulación no modela tolerancias de fabricación,
dispersión real del FR4, carcasa, SMA o cable. Antes de fabricar, exigir convergencia
de malla y ajustar ambos puntos objetivo; luego medir con VNA.
