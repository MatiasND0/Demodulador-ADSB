# TC4 · Bitácora de diseño del receptor ADS-B

**17 de diciembre de 2026 · Ingeniería Electrónica · UNLaM**

[Guía de la demostración](README.md)

**Punto de partida para retomar el trabajo.** Abrir [ADSB_RF_AWGN.slx](02_portadora_awgn/ADSB_RF_AWGN.slx). Ya genera la trama, modula la portadora y suma ruido. El próximo paso es conectar el Butterworth y medir la SNR en su salida. La red LC ya se verificó por separado en LTspice.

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

- [Informe autónomo en PDF](03_filtro_rf/Butterworth_1090.pdf) · [Fuente LaTeX](03_filtro_rf/Butterworth_1090.tex). Compilado y revisado, 11 páginas. El informe general del proyecto se editó en `../informe-latex/sections/06-diseno-cadena-rf.tex`. La compilación del documento general quedó pendiente por Biber/MiKTeX.
- [Esquema LC](03_filtro_rf/Filtro_RF.asc) · [Netlist LC](03_filtro_rf/Butterworth_1090.cir) · [Registro del barrido](README.md#3-filtro-rf).
- [Detector gráfico](04_detector/Detector_9dB.asc) · [Fuentes PWL](04_detector/Trama_9dB.inc) · [Ensayo autónomo](04_detector/Ensayo_9dB.cir). Mantener el .inc junto al .asc.
- [Monte Carlo](05_monte_carlo/validar_9dB.py) · [Script MATLAB](04_detector/graficar_ADSB.m) · [Gráficos MATLAB](04_detector/Entrada_MATLAB.png). El script lee la trama fija del .inc.
- [GeoGebra, preámbulo](extras/geogebra/Preambulo_9dB.ggb) · [GeoGebra, trama](extras/geogebra/Trama_ADSB_9dB.ggb). Se verificó el formato de los archivos. Su apertura en GeoGebra quedó pendiente.
- [Programa de TC4](https://ingenieria.unlam.edu.ar/descargas/601_3715TeoriaCircuitosIV.pdf) · [UIT-R M.2413-0, tablas 1 y A3-1 y apartado A6-3.1](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2413-2017-PDF-E.pdf) · [Trama de ejemplo](https://mode-s.org/1090mhz/content/ads-b/3-airborne-position.html).
- [ADSBee 1090U rev. D](https://github.com/PantsForBirds/adsbee/blob/main/kicad/adsbee_1090u/010250002-D-adsbee_1090u-schematic.pdf) · [TFS1090F](https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf) · [BLB01](https://documents.berex.com/BLB01-V6.6.pdf) · [AD8313](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf).

## 7. Pendientes en orden

- [ ] Incorporar el Butterworth a Simulink y contrastar sus bordes, rechazo y ancho equivalente con LTspice.
- [ ] Calibrar la SNR de salida con la referencia de potencia de pulso y el ruido filtrado.
- [ ] Agregar detector, RC, comparador y recuperación PPM por mayoría. Verificar adquisición del preámbulo.
- [ ] Barrer la SNR con semillas independientes y registrar BER, tramas correctas y falsas alarmas.
- [ ] Verificar los SAW con parámetros S o VNA, bloqueo de los amplificadores y respuesta a pulsos.
- [ ] Integrar los resultados en el informe general y contrastarlos con el receptor físico.
