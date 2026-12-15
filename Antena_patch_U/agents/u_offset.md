# Exploración U cerca del borde

Familia asignada: patch rectangular con U moderada cerca del borde +Y y alimentación fuera del eje. Placa 96 × 96 mm, FR4 de 1,6 mm.

Semilla inicial propuesta: W=74, L=62, U ancho entre ejes=20, brazos=7, base Y=20, ranura=1,5; puerto (14,-15) mm. La búsqueda debe confirmar con FDTD; estas cifras no son un resultado.

La referencia rectangular medida (L=65,4) resuena en 1053 MHz. El escalado simple sugiere L≈63,2 para 1090 MHz y W≈74 para el modo ortogonal de 930 MHz, antes de perturbación de ranura y cargas de alimentación. El ranurado de borde evita la gran interrupción central de corriente del U original.

Referencia contextual: https://www.ijmot.com/ijmot/uploaded/uyp1121200713307c6g.pdf (Ansari et al., 2008); demuestra dependencia de ambos modos respecto de dimensiones U, pero su sustrato de aire grueso no representa directamente nuestro FR4 fino.

## Corrida uo_01 (en curso)

`./run.sh --case u --name uo_01 --width 74 --length 62 --slot-width 20 --slot-height 7 --slot-bottom 20 --slot-gap 1.5 --feed-x 20 --feed -19 --mesh 3 --threads 2 --end-criteria .001 --steps 160000`

Malla 406 720 celdas; dt≈0,818 ps. Los espectros truncados durante la corrida son solo diagnósticos y no se usan como aprobación de diseño. Se espera el criterio temporal antes de comparar los puntos exactos.

### Resultado uo_01

Terminó en 30 765 pasos, energía −32,91 dB. Mínimos S11: 946 MHz/−31,41 dB y 1084 MHz/−29,22 dB. Puntos exactos: 930 MHz −5,60 dB, Z=28,37+j41,08 Ω; 1090 MHz −14,94 dB, Z=45,24−j16,64 Ω. No cumple ambos puntos aún.

## Corrida uo_02

Escalado independiente de las dos dimensiones del patch para alinear los dos modos. W=75,3 mm y L=61,65 mm; ranura y puerto se mantienen porque la adaptación en los mínimos de la primera corrida ya es buena. Backend CPU validado por el agente principal; un hilo; criterio temporal 10⁻⁴.

`./run.sh --case u --name uo_02 --width 75.3 --length 61.65 --slot-width 20 --slot-height 7 --slot-bottom 20 --slot-gap 1.5 --feed-x 20 --feed -19 --mesh 3 --threads 1 --end-criteria .0001 --steps 160000 --engine cpu`

### Resultado uo_02: cumple en la malla de búsqueda

Terminó el criterio temporal 10⁻⁴ con energía −47,11 dB a los 37 695 pasos (205 s). Los dos mínimos coinciden con los puntos objetivos en la grilla espectral de 1 MHz:

| Frecuencia | S11 | Z |
|---|---:|---|
| 930 MHz | −27,628 dB | 53,203 − j2,854 Ω |
| 1090 MHz | −29,555 dB | 53,418 + j0,409 Ω |

Archivos: `results/uo_02/{parameters.json,model.xml,summary.json,s11.csv,s11.png,geometry.png}` y log `results/uo_02.log`.

Se notificó al agente principal para validación con malla fina, backend original, campo lejano y polarización. Esta corrida de búsqueda NO acredita convergencia de malla ni tolerancias de fabricación. Al excitar modos ortogonales con puerto fuera del eje, se esperan polarizaciones dominantes distintas entre bandas.
