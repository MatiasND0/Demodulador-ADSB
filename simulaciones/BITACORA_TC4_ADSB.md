# TC4 · Bitácora de diseño del receptor ADS-B

**17–18 de diciembre de 2026 · Ingeniería Electrónica · UNLaM**

[Guía de la demostración](README.md)

**Estado actualizado al 18/12.** Simulink → PWL → LTspice RF comprobado (120 µs). Butterworth ideal y variantes discretas separadas. Hong–Lancaster afinado reduce pérdida central de 24,29 a 13,40 dB; sigue fuera de objetivo. Leer [guía](README.md), [bibliografía](../bibliografia/README.md) y secciones 8–12 de esta bitácora. Falta cerrar requisitos, integrar detector y caracterizar SAW.

## 1. Objetivo y método

El proyecto estudia la recepción satelital de ADS-B en 1090 MHz. Para TC4 se decidió partir de las necesidades del receptor, definir una máscara, sintetizar un cuadripolo LC con fuente y carga de 50 Ω, simularlo y contrastar los resultados con un filtro SAW comercial. El programa publicado en 2023 contempla informe, hardware funcionando y defensa individual. Falta confirmar la consigna de la cursada actual.

Se revisaron los materiales de OneDrive. De TC1 se recuperó resonancia, de TC2 las conversiones de parámetros y Bode, de TC3 la síntesis y los cuadripolos, y de TC4 el antecedente de comparación entre cálculo, simulación y laboratorio. El material de TC2 está en `Materias/Teoria de circuitos 3/TC2.zip`.

Se eligieron MATLAB y Simulink R2024a para las señales y los bloques del receptor, LTspice para el circuito y Python con NumPy para las pruebas estadísticas. Se priorizaron esquemas gráficos editables, con comentarios breves. El desarrollo matemático quedó en LaTeX.

## 2. Cómo se fijó la máscara

La anotación de 6 MHz del esquema del ADSBee 1090U rev. D motivó la revisión de los anchos. En ese esquema aparecen dos TFS1090F. La identificación corresponde a esa revisión del 1090U. Quedó sin confirmar el ancho de los filtros internos del módulo m1090.

| Magnitud | Valor | Interpretación |
|---|---:|---|
| Frecuencia nominal | 1090 MHz | Portadora ADS-B |
| Banda satelital de referencia | 1087,7–1092,3 MHz | Asignación citada por la UIT |
| Banda de diseño | 1085–1095 MHz | 10 MHz entre bordes a 1 dB del modelo |
| Media potencia | 12,525764 MHz | Separación entre cruces a −3,0103 dB |
| Ancho equivalente de ruido | 13,117 MHz | Integral de la ganancia de potencia normalizada del Butterworth |
| TFS1090F, PB1 y PB2 | 10 y 14 MHz | Ventanas con pérdidas máximas absolutas de 3 y 3,5 dB |

Para un pulso rectangular de 500 ns, el primer cero espectral está a ±2 MHz. Se adoptó conservar al menos el 95 % de su energía en una ventana ideal con hasta ±1,03 MHz de desvío, incluyendo tolerancia de portadora y Doppler. Al integrar sinc², las ventanas de 6, 8, 10 y 12 MHz contienen respectivamente 92,64 %, 94,47 %, 95,82 % y 96,49 % en el extremo de desvío. Se eligieron 10 MHz por ser la menor opción ensayada que cumple.

### Presupuesto nominal

- Señal en antena de −91,88 dBm, redondeada a −92 dBm. Se usaron 57 dBm de transmisión, 0 y 4,62 dBi de ganancias, 147,5 dB de espacio libre a 520 km y 6 dB adicionales de pérdidas.
- Cadena propuesta desde la antena: BLB01 → TFS1090F → BLB01 → TFS1090F → BLB01 → AD8313 → RC → MCP6566.
- Cada BLB01 se estimó en 18,3 dB de ganancia y 0,55 dB de figura de ruido. Cada SAW se tomó con 1,8 dB de pérdida típica. La ganancia total es 51,3 dB y la señal nominal en el detector es −40,7 dBm.
- Para Friis se convirtieron las relaciones de potencia a escala lineal. La ganancia es 10^(18,3/10) = 67,61, el factor de ruido es 10^(0,55/10) ≈ 1,135 y la pérdida es 10^(1,8/10) ≈ 1,514. La ganancia del SAW es la inversa de esa pérdida. Resultó una figura de ruido total de 0,59 dB.
- Con 10 MHz provisionales y 290 K se obtuvo −103,41 dBm de ruido y 11,41 dB de SNR. El presupuesto inicial repartió 11,4 dB entre 9 dB para detección, 1 dB de aumento del piso por interferencia, 0,2 dB de reserva y 0,186 dB por recorte espectral. Quedaron 1,014 dB y se adoptó 1 dB de caída relativa.
- Al usar 13,117 MHz, el piso se corrigió a −102,23 dBm. Con el residual de −109,28 dBm y 0,16 dB de pérdida de energía estimada para el pulso, la relación indicativa de señal a ruido más interferencia es 9,29 dB. El objetivo de 9 dB sigue condicionado al método de detección. Los −110 dBm del proyecto son un caso de ensayo de nivel bajo y la sensibilidad queda por medir.

### Rechazo de interferencia

Se limitó a 1 dB el incremento del piso inicial. De 10 log₁₀(1 + I/N) ≤ 1 se obtiene I/N ≤ 0,2589. El máximo residual se fijó en −109,28 dBm equivalentes en antena. Para un bloqueador individual, el rechazo requerido en dB se obtiene restando ese límite al nivel recibido en dBm.

| Frecuencia | Escenario de prueba | Nivel en antena | Rechazo calculado | Objetivo adoptado |
|---|---|---:|---:|---:|
| 1030 MHz | SSR | −66,56 dBm | 42,72 dB | 43 dB |
| 1065 MHz | TACAN | −77,85 dBm | 31,43 dB | 32 dB |
| 1115 MHz | TACAN | −78,25 dBm | 31,03 dB | 32 dB |

Se reemplazaron los 40/30/30 dB iniciales por 43/32/32 dB para la cadena completa. Se supusieron 530 km hasta el emisor terrestre, 4,62 dBi en recepción y PIRE hacia el satélite de 76 dBm para SSR y 65 dBm para TACAN. La ganancia angular de 10 dBi del SSR es ilustrativa. Un cambio en el nivel de bloqueo cambia el rechazo necesario en la misma cantidad de dB. Falta caracterizar el entorno real y los bloqueadores simultáneos.

## 3. Butterworth y circuito LC

Se normalizó con f₀ = √(1085 × 1095) = 1089,988532 MHz y Ω = |f² − f₀²|/(10 f), usando MHz. La caída de 1 dB fija ε² = 0,258925. Las cotas del orden en los tres puntos son 2,2384, 2,6899 y 2,7270. Se tomó el entero superior al máximo.

- Prototipo pasabajos de orden 3 con H(p) = 1/(p³ + 2p² + 2p + 1).
- Sustitución p = (s² + ω₀²)/(βs), con ω₀ = 2πf₀ y β = 2π × 12 525 763,88 rad/s. El pasabanda es de orden 6.
- La comparación de coeficientes mediante matrices ABCD dio g₁ = 1, g₂ = 2 y g₃ = 1.

| Rama | Inductancia | Capacitancia |
|---|---:|---:|
| Entrada y salida, pares serie | L1 = L3 = 635,310 nH | C1 = C3 = 33,559 fF |
| Central, paralelo a masa | L2 = 41,949 pH | C2 = 508,248 pF |

En LTspice se usó fuente AC de 2 V con ambas terminaciones de 50 Ω. Así V(out) coincide numéricamente con S₂₁. El barrido de 1020 a 1140 MHz con 120 001 puntos confirmó el cálculo. Se midió 1 dB en ambos bordes y 59,63 / 36,36 / 35,79 dB de rechazo en 1030 / 1065 / 1115 MHz. La variación calculada del retardo en banda fue 19,1 ns.

Los valores de fF y pH hacen crítica la implementación física. El TFS1090F se seleccionó como candidato por su ficha. La escalera LC representa la respuesta de referencia. Un SAW especifica hasta 1,2 dB de variación en PB1 y dos podrían sumar hasta 2,4 dB bajo adaptación ideal. Queda pendiente medir la caída de 1 dB en la cadena y comprobar la compresión del primer LNA, que recibe el bloqueador antes del filtrado.

## 4. Ensayos de detección a 9 dB

Se adoptó como referencia decodificar correctamente al menos el 90 % de las tramas sin interferentes. Con sincronización perfecta y errores independientes en 112 bits, esto equivale a una BER máxima de 9,40 × 10⁻⁴. El criterio de Monte Carlo exigió además acertar todas las mitades del preámbulo y de los datos.

En Python se usó banda base compleja a 40 MHz, Butterworth, detector logarítmico ideal, RC de 1 kΩ y 47 pF y sincronismo conocido. Se ajustó el umbral con 500 tramas a 9 dB. Resultó 4,25 dB por encima de la potencia media de ruido. Luego se probaron 2000 tramas por nivel, con 20 muestras por intervalo de 500 ns.

| SNR de pulso con ruido filtrado | Muestra central | Mayoría de al menos 11 de 20 |
|---|---:|---:|
| 8 dB | 0,20 % | 68,95 % |
| 9 dB | 6,35 % | 98,45 % |
| 10 dB | 18,30 % | 99,25 % |

El resultado de 1969/2000 a 9 dB respalda la hipótesis en ese modelo con mayoría. Faltan sincronización automática, falsas detecciones, dispersión de componentes y ensayos de hardware.

En LTspice se reprodujo una trama con I/Q y ruido precalculados. Se obtuvo un umbral de 0,8265 V y un pico de vídeo de 0,9811 V. El procesamiento posterior encontró cuatro errores de intervalo con muestra central y cero con mayoría. Repetir el mismo archivo de entrada reproduce el mismo ruido.

## 5. Modelos de Simulink

1. [Trama_ADSB_PPM.slx](01_trama_ppm/Trama_ADSB_PPM.slx) genera el ejemplo hexadecimal `8D40621D58C382D690C8AC2863A7`. Cuatro pulsos de 500 ns comienzan en 0, 1, 3,5 y 4,5 µs. Los datos empiezan a los 8 µs. El 1 ocupa la primera mitad y el 0 la segunda. Se verificaron las 4800 muestras a 40 MHz. [Gráfico PPM](01_trama_ppm/Trama_PPM.png)
2. [ADSB_RF_AWGN.slx](02_portadora_awgn/ADSB_RF_AWGN.slx) incorpora el generador anterior, convierte la señal lógica a double, mantiene las muestras a 8 GHz y multiplica por una senoide de 1090 MHz y 1 V pico. Cada pulso contiene 545 ciclos. El ruido gaussiano se suma durante toda la trama. [Diagrama](02_portadora_awgn/ADSB_bloques.png) · [Señales](02_portadora_awgn/ADSB_RF.png)
3. Para repetir, abrir el segundo modelo, cambiar la constante **SNR dB**, pulsar **Run** y abrir **Ver RF**. Se usó semilla 1090 y σ = 10^(−SNR/20)/√2 V. Con 9 y 15 dB configurados se midieron 8,9922 y 14,9922 dB antes del filtro. La amplitud de 1 V es una normalización.

**Importante para el próximo ensayo.** Simulink calcula la SNR respecto del ruido de toda la banda muestreada antes del filtro. Python usó el ruido filtrado. Con ruido blanco real a 8 GHz, la banda unilateral de entrada es 4 GHz. Un filtro idealizado con ancho equivalente de 13,117 MHz reduce el ruido unos 24,84 dB. Para apuntar a 9 dB tras el filtro, una primera estimación es −15,84 dB antes del filtro, suponiendo ganancia unitaria para la portadora. Hay que verificar la banda equivalente del filtro digital implementado y medir señal y ruido por separado.

La trama de LTspice empieza a los 4 µs y la de Simulink a los 0 µs. También usan mensajes distintos. Para comparar muestras, unificar el mensaje, el origen temporal, el retardo y la realización de ruido.

## 6. Archivos y referencias

- [Informe autónomo en PDF](03_filtro_rf/Butterworth_1090.pdf) · [Fuente LaTeX](03_filtro_rf/Butterworth_1090.tex). Compilado y revisado, 11 páginas. El informe general del proyecto se editó en `../informe-latex/sections/08-diseno-cadena-rf.tex`. La compilación del documento general quedó pendiente por Biber/MiKTeX.
- [Esquema LC](03_filtro_rf/Filtro_RF.asc) · [Netlist LC](03_filtro_rf/Butterworth_1090.cir) · [Registro del barrido](README.md#3-filtro-rf).
- [Detector gráfico](04_detector/Detector_9dB.asc) · [Fuentes PWL](04_detector/Trama_9dB.inc) · [Ensayo autónomo](04_detector/Ensayo_9dB.cir). Mantener el .inc junto al .asc.
- [Monte Carlo](05_monte_carlo/validar_9dB.py) · [Script MATLAB](04_detector/graficar_ADSB.m) · [Gráficos MATLAB](04_detector/Entrada_MATLAB.png). El script lee la trama fija del .inc.
- Los diagramas GeoGebra anteriores ya no están en la copia local; se preservó esa decisión. No son necesarios para el ensayo RF.
- [Programa de TC4](https://ingenieria.unlam.edu.ar/descargas/601_3715TeoriaCircuitosIV.pdf) · [UIT-R M.2413-0, tablas 1 y A3-1 y apartado A6-3.1](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2413-2017-PDF-E.pdf) · [Trama de ejemplo](https://mode-s.org/1090mhz/content/ads-b/3-airborne-position.html).
- [ADSBee 1090U rev. D](https://github.com/PantsForBirds/adsbee/blob/main/kicad/adsbee_1090u/010250002-D-adsbee_1090u-schematic.pdf) · [TFS1090F](https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf) · [BLB01](https://documents.berex.com/BLB01-V6.6.pdf) · [AD8313](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf).

## 7. Pendientes en orden

- [x] Integrar Simulink → PWL → LTspice RF (transitorio de 120 µs verificado).
- [ ] Integrar el equivalente Butterworth en Simulink; comparar bordes, rechazo y ENBW contra LTspice.
- [ ] Calibrar la SNR de salida con la referencia de potencia de pulso y el ruido filtrado.
- [ ] Agregar detector, RC, comparador y recuperación PPM por mayoría. Verificar adquisición del preámbulo.
- [ ] Barrer la SNR con semillas independientes y registrar BER, tramas correctas y falsas alarmas.
- [ ] Verificar los SAW con parámetros S o VNA, bloqueo de los amplificadores y respuesta a pulsos.
- [ ] Integrar los resultados en el informe general y contrastarlos con el receptor físico.


## 8. Revisión del 18/12: nueva matriz de requisitos

Main en commit 5e4d554, reorganización de Matías; pull --ff-only del 18/12: actualizado, sin conflictos. El desarrollo del 17/12 es **provisional**, no certifica la matriz nueva. Capítulo 5 usa ENBW de 5 y 6 MHz; para −102,70 dBm, 290 K, margen NF+SNR mínima 4,31 y 3,52 dB respectivamente, y ~0,12 dB si se usa ENBW ideal de 13,117 MHz. Separar ancho nominal, −1 dB, −3 dB, ENBW y PB1/PB2. Resultados a −92 dBm y 9 dB con sincronismo conocido no prueban sensibilidad. Cerrar máscara especialmente en 1085/1095 MHz, que coinciden con los bordes de 1 dB; no se puede exigir fuerte rechazo allí sin redefinir criterio. Cerrar bloqueo, interferencia y tiempos.
Butterworth se eligió por banda suave sin ondulación, no por ser universalmente óptimo. Bessel prioriza retardo de grupo y Chebyshev selectividad. Retardo constante no deforma pulso; variación sí. Los 19,1 ns de variación del ideal no certifican requisito temporal.

## 9. Simulink → PWL → LTspice

Se conservó original y se creó ADSB_RF_AWGN_PWL.slx: tras sumar AWGN exporta rf_recibida.mat/PWL, 960.000 muestras a 8 GHz, 125 ps, 0–119,999875 µs. Alan exportó antes del AWGN rf_ideal_recibida.mat, variable tiempo/tensión, y se convirtió con generados/exportar_pwl.m a PWL ideal. Script versionable, datos regenerables ignorados. La exportación ideal aún no está automatizada.
Se crearon Butterworth_1090_PWL.cir y Filtro_RF_Transitorio.asc; original Filtro_RF.asc intacto. El gráfico editado por Alan tiene tres fuentes seleccionables: AC, RF ideal y ruidosa; conectar solo una y habilitar análisis correspondiente. Hoy AC conectada y .tran comentado. Transitorios completos 120 µs verificados con ideal: primera ventana (0,15–0,45 µs) ~58,76 mV RMS sin ruido y ~58,78 mV con ruido en el ensayo previo. No son medidas de sensibilidad/SNR.
Detector I/Q independiente usa Trama_9dB.inc; no sustituir por RF PWL. Falta integración adecuada, unificar tiempo, mensaje y ruido, sincronización y BER.

## 10. Realización discreta

**10.1 Topología directa.** Seis elementos: ideal L1/L3=635,310 nH, C1/C3=33,559 fF, L2=41,949 pH, C2=508,248 pF. Valores comerciales 620 nH, 50 fF, 100 pH y 510 pF desplazan resonancias aisladas a ~904 y ~705 MHz. Las ramas serie no se anulan y la paralela no es abierta a 1090 MHz. Nominal sin pérdidas S21=−91,07 dB. 1008CS-621: SRF mínima 375 MHz y modelo válido hasta 600 MHz. Resultado extrapolado con parásitos −107,97 dB solo ilustrativo, **no predicción validada**. Ver Butterworth directo.
**10.2 Resonadores acoplados.** Hong–Lancaster, tres resonadores, FBW=12,53/1090≈0,01149, g1=g3=1, g2=2; Qe≈87, k12=k23≈0,00813. Capacitores externos ajustan Q externo, los intermedios k. Ejemplos de 1,6 nH: CS (L efectiva 1,665 nH y Q≈52,3) −24,29 dB; DC preliminar −25,13 dB. Antecedentes, no diseño final.
**10.3 Afinado.** Coilcraft 0603DC-3N3XGRW, 3,3 nH, Q típico 94@900 MHz y 125@1,7 GHz, SRF típica 9,3 GHz. Modelo R2=0,032 Ω, R1=15 Ω, Cpar=0,074 pF, RVAR=k√f. Congelando RVAR en 1090 MHz Z=0,210707+j22,862423 Ω, Leff=3,338227 nH, Q≈108,5. Cin/Cout=0,47 pF, C12/C23=0,05 pF, C1/C3=5,6+0,27 pF, C2=5,6+0,7 pF. Sin ESR/ESL de C/PCB, tolerancias críticas; no validado físicamente.

| Variante | S21 central | BW −3 dB relativo | Pulso RMS RF ideal |
|---|---:|---:|---:|
| Butterworth ideal | ~0 dB | 12,526 MHz | 58,76 mV |
| Directo catálogo nominal | −91,07 dB | fuera de objetivo | no usar como prueba de sensibilidad |
| CS preliminar | −24,29 dB | ~18,1 MHz | 10,89 mV |
| Hong afinado local | −13,40 dB | 12,64 MHz | 28,06 mV |
| Hong modelo fabricante local | −13,46 dB | 12,50 MHz | solo AC |
| Hong mismos nominales sin Rser | −0,41 dB | ver RAW | solo AC |
| TFS1090F ficha (no medido) | −1,8 dB típico | PB1 10 MHz, PB2 14 MHz; NO BW relativo | pendiente |

Mejora ~10,89 dB. Barrido analítico ABCD de Q (mismos C/L, no piezas medidas): Q=108,5/150/200/300/500/800 → S21=−13,40/−10,12/−7,83/−5,43/−3,45/−2,31 dB. Aproximación de bajas pérdidas IL≈4,343Σg/(FBW·Qu), Qu≈504 para 3 dB; no extrapolar a gran pérdida. C/PCB reducen Q real. No demuestra que LC en general sea imposible: **esta realización compacta de banda estrecha no satisface pérdida requerida**. [Variante afinada](03_filtro_rf/Filtro%20RF%20transitorio%20real/Hong%20Lancaster%20afinado/README.md).

## 11. Paso físico al SAW

No transformar LC a SAW componente por componente. Derivar leyes piezoeléctricas T=cᴱS−eᵀE, D=eS+εˢE, ecuación de movimiento y electrostática. IDT transforma energía eléctrica↔acústica. Şişman (2024), pp. 59–69, §1.1 Mason, §1.2 BVD, §1.3 respuesta impulsional. BVD de un resonador no es el filtro comercial completo. Tesis Giménez Bonastre 2016 aportada por Alan: §2.1 BVD y ladder, §2.4 Q/acoplamiento, cap. 4 síntesis pasabanda. PDF renombrado en bibliografía SAW con White/Voltmer y Li et al.
Comparar LC/SAW/BAW/cerámico/cavidad por pérdidas, masa, volumen, ancho, adaptación, selectividad y retardo. Ejemplo cerámico Anatech [AM1090B1477](https://anatechelectronics.com/media/pdf/AM1090B1477.pdf), 1085–1095 MHz, pérdida máxima 6 dB, 40,64×20,32×10,16 mm. TFS1090F PB1 ±5 MHz, pérdida típica 1,8 dB, máx 3 dB; variación máx 1,2 dB, PB2 ±7 MHz pérdida máx 3,5 dB. No confundir atenuación absoluta y relativa. Falta modelo S2P o VNA de filtro completo; no inventar estructura interna.

**Referencia incorporada después del primer push (18/12):** Hashimoto (2000), Springer, cap. 1 ondas acústicas, cap. 3 IDT, cap. 5 resonadores y cap. 7 teoría COM. Complementa el artículo de Şişman y la tesis de Giménez. Consultar [bibliografía](../bibliografia/README.md); disponible copia local del libro de 339 páginas PDF. No se desarrolló todavía el modelo físico del TFS1090F.

## 12. Estado y secuencia para el informe

PPM → RF+AWGN → Butterworth de referencia → sustitución directa nominal → resonadores acoplados afinados → justificación electromecánica SAW → detector I/Q y Monte Carlo. Primeros DC/CS y convergencias son antecedentes documentados, no entradas principales. RAW/PWL/MAT, autosaves y PDF duplicados quedan ignorados. Hojas de datos canónicas en bibliografia/datasheets. No se hizo commit/push. Integración de capítulos 5, 8, 9 y 12 pendiente. Queda validar máscara/ENBW/S21/S11/retardo, temporización, interferencia, BER y falsas alarmas con hardware.


### 18/12/2026 - Modelo equivalente BVD en escalera

Se incorporan dos ensayos de tres y cinco resonadores basados en el modelo equivalente de Gimenez Bonastre (2016), cap. 2. Hipotesis comunes: C0 = 2 pF, Q = 1000, fs/fp = 1090/1095 MHz (serie), 1085/1090 MHz (derivacion), puertos de 50 ohm. Se calculan las matrices ABCD y se contrastan contra LTspice 26.0.1: 70 001 puntos, discrepancia maxima de S21 inferior a 0.000001 dB. Los valores de perdida a 1090 MHz son 1.630 y 2.597 dB; anchos a -3 dB relativos al pico 5.729 y 5.216 MHz; rechazos absolutos a 1030 MHz 8.588 y 16.730 dB. El rechazo aun es insuficiente frente a la mascara provisional. No es un modelo identificado del TFS1090F ni una sintesis Chebyshev generalizada. El ensayo manual ampliado queda separado sin validar, por etiquetas out repetidas. Ver [modelo BVD](03_filtro_rf/Filtro%20SAW%20BVD/README.md).

Se incorpora asimismo el informe autonomo de sintesis y seleccion del filtro RF de 1090 MHz, en LaTeX y PDF, con las figuras monocromas empleadas. No reemplaza el informe principal.


### 18/12/2026 - Sintesis circuital BVD referida al TFS1090F

Se reproduce una propuesta simetrica de nueve resonadores (cinco serie, cuatro en derivacion), con inductores de adaptacion en derivacion. El equivalente inicial obtiene 1.198 dB a 1090 MHz y 51.818 dB de rechazo a 1030 MHz; el ancho absoluto es 20.57 MHz y la variacion de retardo PB1 es 29.37 ns (limite 25 ns). Una variante intermedia ajusta el retardo, pero mantiene una banda demasiado amplia para el objetivo adicional. Se conserva como antecedente.

Se incorpora una variante de nueve resonadores sin inductores de adaptacion externos, con objetivo adicional de 14 MHz a -3 dB absoluto. Resultados nominales: 14.206 MHz absolutos (1082.902 a 1097.109 MHz), 17.824 MHz relativos al maximo; IL1090=1.632 dB; ILmax PB1/PB2=2.043/2.925 dB; ondulacion PB1=0.415 dB; RLmin PB1/PB2=17.434/10.076 dB; variacion de retardo PB1=11.313 ns; rechazo a 1030 MHz=46.772 dB. Mascara completa verificada por barrido numerico muestreado. LTspice confirma el esquema grafico frente al calculo en 16 001 puntos, con discrepancia S21 inferior a 0.000001 dB. El ancho absoluto adicional no equivale a la definicion de PB1/PB2 de fabricante.

Se conservan esquemas, netlists, parametros, scripts, figuras y resultados resumidos; datos regenerables excluidos. El modelo no identifica la arquitectura interna del TFS1090F, ni acredita fabricabilidad, tolerancias o calificacion ambiental. Referencias: [Microchip, TFS1090F v1.1, pp. 1-2](https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf) y [Gimenez Bonastre (2016), caps. 2 y 4](../bibliografia/saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf). Ver [variantes BVD TFS1090F](03_filtro_rf/Filtro%20SAW%20TFS1090F%20BVD/README.md).


### 18/12/2026 - Ensayos del frontend analogico M1090

Se estudia la arquitectura de recepcion directa SAW-LNA-SAW-detector logaritmico-comparador. Se conserva un ensayo de bloques funcionales (netlist original) y una variante experimental grafica editada posteriormente con componentes BVD explicitos, bloques LNA adicionales y una fuente PWL seleccionable. Las rutas se corrigen para localizar las senales generadas por Simulink y se escala la fuente ideal a -100 dBm disponibles en 50 ohm. El esquema grafico actual es un ensayo diferente del original; no se trasladan a el los resultados de la primera simulacion ni se acredita sensibilidad o decodificacion.

En el segundo ensayo, con integrados, se emplean dos equivalentes BVD de cinco resonadores, BLB01 mediante aproximacion bilateral de sus parametros S a 1090 MHz, AD8313 y MCP6566 mediante modelos comportamentales propios. No son macromodelos oficiales completos ni una identificacion del circuito interno del M1090. El transitorio nominal se verifico en LTspice, con entrada de -45 dBm, sin incluir ruido ni compresion reales. Se documentan condiciones, limites y hojas de datos en ambos README. Las PWL, RAW y demas archivos regenerables no se versionan.

- [Frontend analogico](04_detector/Frontend%20M1090%20analogico/README.md).
- [Frontend con integrados](04_detector/Frontend%20M1090%20integrados/README.md).

Por solicitud de incluir los archivos completos, se versionan ademas las netlists, registros y senales de ambos frontends y el directorio generados del detector, incluyendo PWL y MAT. Los RAW se retiran por solicitud expresa; las PWL/MAT se versionan directamente en Git. Se trata de una captura de los archivos existentes, no de una nueva validacion del circuito.

### 18/12/2026 - Correccion del amortiguamiento numerico BVD

Se detecta una diferencia entre AC y transitorio del primer filtro de cinco resonadores de la cadena experimental: perdida RMS de 16.85 dB en la PWL, aun con portadora correcta de 1090 MHz. Ensayos aislados demuestran que el amortiguamiento automatico de LTspice en inductores sin Rpar modifica la respuesta transitoria. Se explicita Rpar=1T en los 10 inductores dibujados y los 9 del bloque SAW_BVD del frontend analogico, manteniendo Ra y Rser=0. Verificacion de la cadena en 0.35-0.46 us: -4.394 dB a 10 ps, -3.695 dB a 1 ps, frente a -3.604 dB en AC entre los mismos nodos (S21 adaptado -2.597 dB). No es validacion de sensibilidad; corresponde a la eliminacion de perdidas numericas adicionales. Los otros esquemas no fueron modificados.
