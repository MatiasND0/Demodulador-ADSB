# Filtro SAW BVD

Modelo electrico equivalente ilustrativo, no modelo del TFS1090F. Fuente: Gimenez Bonastre (2016), Sintesis de filtros acusticos, capitulo 2, secciones 2.1 y 2.4, https://hdl.handle.net/10803/399512; PDF en ../../../bibliografia/saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf. Hipotesis del ejemplo: C0=2 pF, Q=1000, fs/fp serie=1090/1095 MHz, shunt=1085/1090 MHz. Ca=C0*((fp/fs)^2-1), La=1/((2*pi*fs)^2*Ca), Ra=2*pi*fs*La/Q. Z=1/(j*w*C0+1/(Ra+j*w*La+1/(j*w*Ca))). Se calculan las matrices ABCD de elementos serie y shunt, S21=2/(A+B/Z0+C*Z0+D), S11=(A+B/Z0-C*Z0-D)/(A+B/Z0+C*Z0+D).

Abrir los .asc de tres y cinco resonadores en LTspice, ejecutar AC. Graficar dB(V(out)) para S21, dB(V(in)-1) para S11. Fuente AC 2 V con Rg=RL=50 ohm. Los .cir reproducen las mismas conexiones. Ejecutar python simular_bvd.py (NumPy) para obtener parametros, CSV, JSON y graficos SVG.

Ancho a -3 dB relativo al maximo. Cinco resonadores repetidos no equivalen a una sintesis Chebyshev generalizada; Q y C0 son hipotesis sin validar fisicamente. El rechazo a 1030 MHz debe compararse con la mascara provisional, no inferirse del ancho de banda.

## Resultados

- 3 resonadores: S21(1090)=-1.630 dB; S11(1090)=-19.840 dB; BW relativo=5.729 MHz; S21(1030)=-8.588 dB; pico 1089.250 MHz.
- 5 resonadores: S21(1090)=-2.597 dB; S11(1090)=-18.064 dB; BW relativo=5.216 MHz; S21(1030)=-16.730 dB; pico 1089.430 MHz.

## Verificacion y ensayo ampliado

LTspice 26.0.1: 70 001 puntos de 900 a 1250 MHz; diferencia maxima de S21 respecto del calculo numerico inferior a 0.000001 dB para ambos filtros. Ver verificacion_LTspice.json. Los CSV de respuesta completa son regenerables.

SAW_BVD_13_resonadores_experimental.asc conserva el ensayo ampliado manualmente. No corresponde a una cadena de 13 resonadores validada: la etiqueta out se repite y une nodos que deberian estar separados. No usar su respuesta como evidencia del filtro de cinco o trece etapas.
