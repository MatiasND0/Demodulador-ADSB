# TFS1090F: variante BVD con ancho objetivo de 14 MHz a -3 dB absoluto

Se ajustaron nueve resonadores simetricos con Q acustico comun, sin adaptar externamente, a las condiciones de PB1/PB2, retardo y mascara completa. A diferencia de la hoja de datos, que define bandas de paso garantizadas, se impuso como objetivo adicional una anchura de 14 MHz a -3 dB absoluto (1083 a 1097 MHz). La optimizacion es numerica, no identifica la estructura del dispositivo comercial. Ver sintetizar_14MHz.py, afinar_RL.py, candidato_14MHz_RL.json y resultados. Fuente: Microchip TFS1090F v1.1 pp. 1-2 https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf. El modelo no incluye parasitos y tolerancias reales. Graficar dB(V(out)) y dB(V(in)-1) en LTspice.


## Resultados y referencia

Ver resultados_9_14MHz.json, comparacion_ancho.json y verificacion_LTspice.json. Ancho absoluto 14.206 MHz; relativo 17.824 MHz; retardo de grupo PB1 11.313 ns. Los limites de perdida, adaptacion y rechazo se satisfacen en el barrido numerico nominal, no necesariamente con tolerancias reales.

Bibliografia: [Gimenez Bonastre (2016), tesis de sintesis de filtros acusticos, cap. 2 y 4](../../../../bibliografia/saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf).
