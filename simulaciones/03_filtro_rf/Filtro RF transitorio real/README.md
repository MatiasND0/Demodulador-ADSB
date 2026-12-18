# Filtro RF transitorio real — ejemplo LC (TC4)

**Estado: modelo educativo preliminar, no diseño listo para fabricar ni sustitución de vuelo validada.** Se conserva el filtro pasabanda Butterworth ideal original y se estudia una red físicamente más plausible de tres resonadores LC acoplados capacitivamente. Tiene tres resonancias principales (respuesta pasabanda de seis polos idealizada); el modelo de componentes reales agrega pérdidas y parásitos. No se garantiza una respuesta Butterworth ni la máscara original.

## Abrir y ejecutar

- Filtro_RF_Real_DigiKey_AC.asc: barrido 1020–1140 MHz con componentes comerciales de catálogo DigiKey.
- Filtro_RF_Transitorio_Real_DigiKey.asc: misma red con rf_ideal_recibida.pwl, trama de 120 us. Para estudiar el caso ruidoso, cambiar únicamente la fuente a ../../04_detector/generados/rf_recibida.pwl.
- Filtro_RF_Real_AC.asc / Filtro_RF_Transitorio_Real.asc: primer ejemplo DC; la pieza exacta no tiene stock DigiKey confirmado.
- BOM.csv: valores, MPN, tolerancias, enlaces y PDF asociados. Los puertos 50 ohm no son piezas del filtro.
- datasheets/: documentos de fabricante, incluido el modelo SPICE de referencia Coilcraft y el SAW TFS1090F. Los .log contienen las mediciones LTspice.

## Cálculo y criterio

Base de síntesis: Steve Winder, Analog and Digital Filter Design, 2nd ed., pp. 54–56 y 173–180; informe Teoría Moderna de Filtros TC4 2C24. Referencia interna: ../Butterworth_1090.pdf. Se mantiene f0=1090 MHz y BW a media potencia de 12,53 MHz como objetivo provisional. FBW=BW/f0=0,01149. La transformación del prototipo Butterworth g1=1, g2=2, g3=1 conduce a tres resonadores. Como primera aproximación de banda angosta, Qe=g0*g1/FBW~87 y k12=k23=FBW/sqrt(g1*g2)~0,00813. No se han ajustado los acoplamientos a un PCB real.

Un resonador aislado requiere C = 1/((2*pi*f0)^2*L). Para L=1,6 nH, C~13,33 pF, en lugar de las capacitancias e inductancias extremas de la realización serie/paralelo directa. Si L efectiva ~1,665 nH, C~12,80 pF. La capacitancia de los enlaces contribuye también a la resonancia: se aproximan las capacitancias de acoplamiento entre tanques mediante Ck~k*C y los puertos mediante Cext~sqrt(C/(2*pi*f0*50*Qe)). Se redondean a valores comercializados, de modo que el centro y la forma se deben verificar en AC. Para el buen acoplamiento físico falta definir pads, vias, PCB y ajuste.

DC: L=1,6 nH; Q estimado 50 a f0 a partir de los puntos típicos de fabricante (44 a 900 MHz, 71 a 1,7 GHz); Rs=2*pi*f0*L/Q=0,219 ohm; Cp=0,072 pF según tabla del modelo SPICE de fabricante. Se trata de un equivalente local, no el modelo completo del fabricante.

CS (variante DigiKey): se interpola entre L típica 1,67 nH y Q típica 49 a 900 MHz, y 1,65 nH y Q 63 a 1,7 GHz. Se usa L efectiva 1,665 nH, Q estimada 52,3 y Rs=0,218 ohm. Como L efectiva incorpora comportamiento RF local, no se suma otra Cp independiente. Es una aproximación en torno a f0, no modelo de banda ancha. Los capacitores GJM se representan con su C nominal (ESR/ESL y parásitos del PCB omitidos); esto hace el modelo optimista. Los capacitores de 0,1 pF tienen tolerancia de +/-0,1 pF y la bobina +/-5%; la respuesta es muy sensible a las dispersiones. Deben caracterizarse con parámetros S y VNA antes de fabricar.

## Resultados de LTspice 26.0.1

| Modelo | S21 @1085 MHz | @1090 MHz | @1095 MHz | Pico de S21 |
|--|--:|--:|--:|--:|
| LC original ideal (referencia) | -1 dB | ~0 dB | -1 dB | ~0 dB |
| LC nominal DC | -26,73 dB | -25,13 dB | -25,66 dB | -25,06 dB |
| LC nominal CS DigiKey | -25,74 dB | -24,29 dB | -24,65 dB | -24,20 dB |

La fuente AC=2 V con los dos puertos de 50 ohm permite interpretar V(out) numéricamente como S21. No confundir pérdida absoluta con atenuación relativa al pico.

Primer pulso DC (0,15–0,45 us) con la misma trama ideal, corrida de 120 us: 8,415 mV RMS con máximo de 125 ps. Ensayos cortos de 8 us: 9,693 mV a 25 ps y 9,890 mV a 12,5 ps. Diferencia relativa 2,0% entre los últimos; el valor a 125 ps no debe usarse para una comparación precisa. La forma de onda PWL de entrada sigue teniendo muestras de 125 ps. Las mediciones de tensión por ventana no son una medida de sensibilidad ni de SNR.

Variante CS DigiKey: corrida completa de 120 us a paso máximo de 25 ps, primer pulso 10,891 mV RMS y ventana de pausa por debajo de la precisión útil del modelo. La comparación AC sigue siendo el indicador más fiable de la pérdida de inserción. No inferir el rechazo de ruido a partir de la pausa de una trama sin ruido.

## Comparación con tecnología SAW

La realización LC ideal de puertos de 50 ohm ya calculada requiere L de 635,31 nH, C de 33,56 fF, L de 41,95 pH y C de 508,25 pF, que no son una combinación directa práctica a 1090 MHz. La red acoplada ilustra el compromiso entre Q, acoplamientos, tolerancias y pérdida. La variante CS simulada no satisface un límite de pérdida de 3 dB.

El TFS1090F comercial usa tecnología SAW; según Microchip, PB1=1090 +/-5 MHz, pérdida típica 1,8 dB y máxima 3 dB, variación máxima 1,2 dB; PB2= +/-7 MHz, pérdida máxima 3,5 dB. No afirmar que es un Butterworth idéntico, que cumple toda la máscara ni que su ancho a -3 dB es 6 MHz. En comparar contra LC, la especificación de fábrica y la simulación preliminar no sustituyen un VNA, un modelo de parámetros S ni mediciones de cadena completa.

No se realizaron compras y no se modificó el filtro ideal ni el repositorio remoto.

**Bibliografía PDF canónica:** [../../../bibliografia/datasheets](../../../bibliografia/datasheets). Las copias antiguas de fichas se conservan en local y se ignoran para evitar versionar duplicados. Las rutas de las fichas en los BOM históricos pueden referir a esas copias; el índice de bibliografía identifica los mismos PDF.
