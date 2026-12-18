# Butterworth directo con componentes comerciales

**Misma topología que Filtro_RF.asc original, exactamente seis elementos reactivos y mismas terminaciones de 50 ohm.** No se modifica ningún esquema original ni se agregan tanques o capacitores de acoplamiento.

| Elementos | Ideal | Comercial |
|---|---:|---:|
| L1, L3 | 635,31 nH | 620 nH |
| C1, C3 | 33,56 fF | 50 fF |
| L2 | 41,95 pH | 100 pH |
| C2 | 508,25 pF | 510 pF |

Los cuatro MPN de DigiKey y las hojas de datos están en BOM.csv y datasheets/. No es una lista para fabricar un filtro que cumpla; es una comparación didáctica.

## Simulaciones realizadas

- Butterworth_Directo_Nominal_AC.asc: solamente redondeo a valores comerciales, pérdidas y parásitos nulos. S21 a 1090 MHz = -91,07 dB.
- Butterworth_Directo_Real_AC.asc: mismo esquema y valores, con equivalente ilustrativo L1/L3 de Rser=1,4 ohm y Cpar=0,2905 pF, el segundo obtenido de 1/[(2*pi*375MHz)^2*620nH]. L2: Rser=0,07 ohm. S21 a 1090 MHz = -107,97 dB **en este modelo extrapolado**, no resultado garantizado por fabricante.
- Butterworth_Directo_Real_Transitorio.asc: misma variante con trama RF ideal PWL de Simulink, 120 us, paso máximo de 25 ps. RMS del primer pulso (0,15–0,45 us): 1,341 uV. Para la entrada con ruido cambiar la fuente a ../../../04_detector/generados/rf_recibida.pwl.

Abrir el ASC de AC, ejecutar y seleccionar V(out) en dB. La fuente AC=2 V hace que V(out) represente S21 en la configuración de 50 ohm. Para ver el pulso abrir el transitorio y seleccionar V(in) y V(out).

## Justificación

Según la síntesis del Butterworth original (Winder, pp. 173–180), los valores están ligados por la transformación pasabajos-pasabanda. El redondeo más cercano de cada elemento por separado rompe la sintonía: las frecuencias de resonancia de los LC aislados pasan a 903.94 MHz (serie) y 704.75 MHz (paralelo), no 1090 MHz. Incluso ajustando productos LC para restaurar f0, el ancho de banda y las impedancias originales no quedan garantizados.

La hoja de datos Coilcraft 1008CS indica autorresonancia mínima 375 MHz para la pieza de 620 nH; su documento SPICE tabula una frecuencia máxima de aplicación de 600 MHz para esa pieza. Por ello el equivalente RLC mostrado solo ilustra el problema de usarla por encima de la autorresonancia mínima; no da una predicción física cuantitativa confiable a 1090 MHz. Los capacitores se modelan por su capacitancia nominal; falta ESR, ESL, PCB y dispersión. Tampoco se dispone de parámetros S medidos del circuito montado.

A diferencia de los tres resonadores acoplados de la carpeta anterior, aquí la comparación conserva literalmente la estructura. El resultado nominal basta para demostrar que la sustitución directa no reproduce la función de transferencia requerida; justifica estudiar una realización alternativa, por ejemplo SAW, sin inferir que todos los filtros LC reales sean inviables.

**Bibliografía PDF canónica:** [../../../../bibliografia/datasheets](../../../../bibliografia/datasheets). Las copias antiguas de fichas se conservan en local y se ignoran para evitar versionar duplicados. Las rutas de las fichas en los BOM históricos pueden referir a esas copias; el índice de bibliografía identifica los mismos PDF.
