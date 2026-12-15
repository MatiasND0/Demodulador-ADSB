# Familia: modos ortogonales con U pequeña

Objetivo: excitar TM10/TM01 con una sonda desplazada en X e Y. La U se mantiene
pequeña y cerca del borde superior para no separar demasiado los modos.
Las polarizaciones de las dos bandas pueden ser distintas; el usuario permitió
priorizar por ahora la adaptación en ambas frecuencias.

Placa 96 × 96 mm; FR4 1,6 mm, εr=4,4; tanδ equivalente 0,02 a 1 GHz.
Todas las dimensiones siguientes son milímetros. Ranura con ancho entre ejes 8,
brazos 4, base en Y=24 y ancho de corte 1,5.

| Corrida | Patch X × Y | Sonda X,Y | Malla XY | Motor | Criterio temporal | Resultado |
|---|---|---|---|---|---|---|
| dm_01 | 74 × 63,2 | 18,−18 | 3 | legacy | 10⁻³ | Mínimos 955 MHz/−24,63 dB y 1108 MHz/−46,76 dB; objetivos −2,60 y −6,03 dB |
| dm_02 | 76 × 64,2 | 19,−18 | 3 | cpu | 10⁻⁴ | Cumple: −35,824 dB en 930 MHz y −32,680 dB en 1090 MHz |

## Candidata dm_02

S11 tiene sus mínimos en 930 y 1090 MHz, evaluado cada 1 MHz. Las impedancias
en esos puntos son 48,430−j0,262 Ω y 48,009+j1,104 Ω. Los intervalos contiguos
con S11≤−10 dB son 922–937 y 1081–1100 MHz en esa grilla de frecuencias.

El solver terminó por criterio de energía −40 dB tras 42 479 pasos, con energía
residual −43,99 dB. Fueron 401 760 celdas, paso temporal 0,804 ps y 204,95 s de
cómputo. El máximo S11 entre 600 y 1450 MHz es +0,0187 dB, un pequeño rizado
numérico dentro de la tolerancia de pasividad de la herramienta.

Comando exacto:

```bash
./run.sh --case u --name dm_02 --width 76 --length 64.2 --feed-x 19 --feed -18 --slot-width 8 --slot-height 4 --slot-bottom 24 --slot-gap 1.5 --mesh 3 --engine cpu --threads 1 --end-criteria .0001 --steps 160000
```

Esta corrida no registró far-field y emplea el motor CPU experimental. Debe
confirmarse con otra malla y el motor convencional antes de tomarla como final.

La segunda geometría aplica una corrección de longitudes inversa a la frecuencia
de los mínimos de la primera. Un ajuste auxiliar de dos impedancias Lorentz a
dm_01 dio polos 952,67 y 1107,06 MHz, resistencias 47,05 y 49,90 Ω, Q de 38,39 y
36,40 y una inductancia de sonda equivalente de 0,98 nH (error RMS 0,99 Ω entre
850 y 1200 MHz). Ese modelo solo guió el ajuste; los resultados informados vienen
de FDTD, no del modelo equivalente.

El agente principal valida dm_02 con malla de 2 mm en `val_dm02_m2`.

Referencia de la estrategia: sección 2.7.1 de
[Dual band Microstrip Antennas](https://spectrum.library.concordia.ca/id/eprint/975279/1/MR28907.pdf).

No se modeló un conector SMA ni se impuso igualdad de polarización entre bandas.
La convergencia de malla y la adaptación de la candidata deben comprobarse antes de fabricar.
