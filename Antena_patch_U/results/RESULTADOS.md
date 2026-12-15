# Resultado de la simulación de la antena patch U

**La geometría propuesta NO cumple S11 ≤ −10 dB ni en 930 ni en 1090 MHz.**
Las dimensiones dadas inicialmente eran una semilla analítica; las corridas electromagnéticas muestran que necesitan rediseño antes de fabricar.

![Comparación de S11](comparison.png)

## Resultados en las frecuencias objetivo

| Geometría / malla XY nominal | Frecuencia (MHz) | S11 (dB) | Impedancia (Ω) | Potencia aceptada |
|---|---:|---:|---:|---:|
| Patch sin ranura · 3 mm | 930 | -0.244 | 0.742 + j11.755 | 5.47% |
| Patch sin ranura · 3 mm | 1090 | -1.942 | 5.694 − j7.529 | 36.05% |
| U · 3 mm | 930 | -0.080 | 0.231 + j2.804 | 1.83% |
| U · 3 mm | 1090 | -0.062 | 0.182 + j6.701 | 1.42% |
| U · 2 mm | 930 | -0.077 | 0.221 + j2.838 | 1.75% |
| U · 2 mm | 1090 | -0.049 | 0.145 + j6.803 | 1.13% |

Potencia aceptada = 1 − |S11|². No equivale a potencia radiada; parte se pierde en el FR4.

## Mínimos de S11 fuera de la banda objetivo

- Patch sin ranura · 3 mm: 1053 MHz (-22.93 dB).
- U · 3 mm: 700 MHz (-13.44 dB), 1364 MHz (-11.67 dB).
- U · 2 mm: 710 MHz (-14.05 dB), 1403 MHz (-12.88 dB).

## Comprobación numérica

Tres corridas FDTD 3D terminadas: referencia sin ranura y U con dos mallas. Todas llegaron al criterio temporal de energía relativa 10⁻⁴ antes del máximo de pasos:

| Corrida | Celdas FDTD | Pasos | Energía al terminar |
|---|---:|---:|---:|
| Sin ranura | 372 372 | 31 506 | −41,51 dB |
| U, 3 mm | 458 490 | 63 714 | −40,71 dB |
| U, 2 mm | 601 524 | 52 974 | −42,12 dB |

La diferencia de S11 entre las mallas de la U es 0.0035 dB en 930 MHz y 0.0128 dB en 1090 MHz. La conclusión de mala adaptación es estable en esos dos puntos.
**Esto no demuestra convergencia completa de malla:** el mínimo superior cambia de 1364 a 1403 MHz (39 MHz). La eficiencia y la ganancia también varían; los archivos de far-field son diagnósticos preliminares, no valores certificados.

Las comprobaciones de geometría, continuidad del cobre en la alimentación, ranura libre, pasividad dentro de tolerancia numérica, resultados finitos y rangos físicos de eficiencia pasaron. Las dependencias Python no presentan conflictos (`pip check`).

## Modelo y límites

Placa 96 × 96 mm, patch 84 × 65,4 mm, ranura U de 1,5 mm con brazos de 20 mm y separación entre ejes de 40 mm, FR4 de 1,6 mm con εr=4,4. Conductividad equivalente a tanδ=0,02 a 1 GHz; constantes sin dispersión medida. Puerto ideal vertical de 50 Ω en (0,−20) mm; láminas PEC de espesor cero. Aire y seis fronteras PML de ocho celdas. Excitación gaussiana centrada en 1025 MHz con semiancho de 425 MHz.

No se modelaron cobre finito, SMA, coaxial, carcasa, tolerancias ni FR4 medido. No se hizo una optimización de las dimensiones ni una validación con VNA. No usar esta geometría para fabricar una antena de 930/1090 MHz sin rediseñarla y validarla.

## Archivos y repetición

- [Instrucciones y parámetros](../README.md).
- [Script Python](../simulate.py) y [lanzador local](../run.sh).
- [S11 U con malla fina](u_fine/s11.csv), [resumen numérico](u_fine/summary.json) y [modelo XML](u_fine/model.xml).
- [Patrón a 930 MHz](u_fine/pattern_930.png) y [patrón a 1090 MHz](u_fine/pattern_1090.png); ambos normalizados, θ=0 es la normal +Z al patch.
- Registros de solver: `plain.log`, `u.log`, `u_fine.log`; posprocesado ampliado en `*-post.log`.
- La primera corrida de malla fina se interrumpió por celdas excesivamente pequeñas. Sus archivos están en `.tools/aborted-u-fine/` y no se usaron en este informe.

Para recalcular las figuras finales sin repetir el solver:

```bash
./run.sh --case u --name u_fine --mesh 2 --steps 160000 --farfield --post
```
