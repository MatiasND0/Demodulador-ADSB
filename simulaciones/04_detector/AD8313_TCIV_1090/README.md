# TC IV · Detector logarítmico AD8313 a 1090 MHz
Proyecto LTspice autónomo: conversión potencia RF → tensión de video (RSSI).
Se aplicó una **portadora sinusoidal real de 1090 MHz al circuito**. La respuesta del AD8313 es un **macromodelo comportamental docente**, no un archivo SPICE oficial de Analog Devices ni una medición del chip. Se verificaron los dos esquemas con LTspice 24.0.12.

## Abrir y reproducir
1. Extraé la carpeta completa. Conservá juntos los archivos `.asc`, `.asy`, `.lib` y `.plt`; no hace falta instalarlos en la biblioteca global.
2. Abrí **02_PPM_1090.asc** en LTspice y ejecutá Run. Mostrá `V(vout)`. Para ver la entrada diferencial usá `V(inhi,inlo)`, no la tensión de un solo pin a masa. `V(gate)` es la excitación normalizada, **no** una salida del detector. Los tres pulsos son una prueba de tiempos, no una trama ADS-B ni todo su preámbulo.
3. Abrí **01_CW_1090.asc**, ejecutá Run y consultá *View → SPICE Error Log*. Este banco hace 11 ensayos **transitorios con seno real** a potencias fijas y promedia VOUT entre 180 y 220 ns. De esa forma obtiene la curva estática sin que el RF desaparezca, como pasaría en un análisis .dc convencional.
4. `resultados/` incluye las dos gráficas SVG, tablas CSV, muestra de la portadora y los tiempos calculados desde el .raw. Para regenerar tablas y curvas tras correr los esquemas: `python3 analizar.py` desde esta carpeta (sólo biblioteca estándar, RAW transitorio binario double, no Fast Access). Los .log y .raw originales están junto a los esquemas. Los .net son exportaciones de LTspice para auditar conexiones; no reemplazan el .asc editable.
5. En Debian, con la instalación de Mati: `bash correr.sh`. En Windows alcanza con pulsar Run en cada .asc. El análisis auxiliar se puede correr con `py -3 analizar.py`.

## Circuito y parámetros editables
La fuente de Thévenin tiene 50 Ω. Para potencia disponible P (dBm), su amplitud en circuito abierto es 2·√(2·50·10⁻³·10^(P/10)) V pico. Cambiá `PIN` o la lista .step en el esquema. Dos capacitores de 680 pF acoplan INHI e INLO; una terminación de 53,6 Ω va directamente entre ellos. Se usan 5 V, dos ramas independientes de 10 Ω y 100 nF hacia los pines 1 y 4, PWDN y COMM a masa, VSET (7) unido a VOUT (8) y una carga de 10 kΩ. La realimentación 7–8 es necesaria en este modelo. Sin capacitor de carga externo, RPROT opcional omitido.

En `AD8313_RSSI.lib`:
- `SLOG=18 mV/dB` y `PINT=−93 dBm` son **típicos de 900 MHz** (tabla 2). Su uso a 1090 MHz es una aproximación, no una interpolación validada ni una especificación a esa frecuencia. Las figuras 10 y 11 muestran la dependencia con frecuencia y temperatura. Para converger al circuito real: ajustar pendiente e intercepto con potencias conocidas en el conector a 1090 MHz y a la temperatura de trabajo.
- La entrada diferencial usa 900 Ω en paralelo con 1,1 pF (modelo nominal **de baja frecuencia**, no parámetro S medido a 1090 MHz). Dos polos auxiliares de 1 ns promedian el cuadrado del voltaje RF diferencial: reproducen la envolvente de un tono, **no** los ocho limitadores físicos. La norma se ajusta para la red de ensayo a 900 MHz mediante KCAL=4·|Z/(50+Z+2/(jω·680 pF))|²=0,985946, con Z=53,6 Ω || 900 Ω || 1,1 pF. Es la relación entre potencia equivalente inferida de la tensión diferencial y potencia disponible del generador. A 1090 MHz el factor de la red es 0,975101; la diferencia relativa frente a KCAL es −0,048 dB en esta aproximación.
- La ley en el tramo lineal es VOUT ≈ SLOG·(P−PINT). Para no calcular log(0), se suma potencia equivalente de piso antes del log: Pef[dBm] = 10·log10(10^(Pseñal/10)+10^(PFL/10)). **PFL=−72 dBm es una hipótesis**, no ruido generado ni un límite de sensibilidad. Produce 0,378 V sin señal. Cambiá PFL para contrastar el extremo inferior; allí la hipótesis domina. A 900 MHz el rango típico a ±3 dB tiene ancho 69 dB y centro −32,5 dBm (aprox. −67…+2 dBm); no usar −70 ni −75 dBm para justificar sensibilidad a 1090 MHz.
- La dinámica de video imponible es de primer orden con τ=18,205 ns: 2,197·τ≈40 ns (valor típico de pequeña señal, tabla 2). Los retardos medidos son una comprobación de esa aproximación, **no una predicción independiente** del silicio. El fabricante especifica separadamente 110 ns típicos para asentar a 0,5 dB ante el salto sin señal → 0 dBm. Este segundo dato no fue ajustado ni validado por el banco. PWDN sólo actúa como habilitación lógica simplificada, sin tiempos de arranque garantizados.

## Resultado de las corridas
Pulso nominal de 500 ns; flancos de la envolvente de entrada de 1 ns; potencia disponible durante el pulso −61 dBm, sin portadora fuera de él. Máximo paso de integración 20 ps (≈46 puntos por período de RF). El modelo entrega 0,3780 V de base, 0,58117 V de meseta y **203,17 mV** de excursión. Entre el 10% y 90% de esa excursión: **40,11 ns** de subida y **40,26 ns** de bajada. Duración al 50%: **501,67 ns**. Retardo entre cruces ascendentes del 50% de gate y VOUT: **14,06 ns**. Los tres pulsos dan los mismos resultados al redondeo mostrado.

| Potencia de fuente | VOUT CW, LTspice |
|---:|---:|
| −75 dBm* | 0,40947 V |
| −70 dBm* | 0,45170 V |
| −67 dBm | 0,48881 V |
| −61 dBm | 0,58116 V |
| −50 dBm | 0,77361 V |
| −40 dBm | 0,95316 V |
| −20 dBm | 1,31311 V |
| 0 dBm | 1,67309 V |

*Exploratorios, fuera del rango típico citado a 900 MHz. Tabla completa y RMS diferencial en `resultados/transferencia.csv`. Entre −40 y −10 dBm la pendiente simulada es ~18,0 mV/dB. En este modelo, los pulsos alcanzan la meseta y quedan separados; esto no verifica sensibilidad, tasa de detección ni nivel de disparo de un receptor completo.

## Alcance en el informe
Es **la etapa del detector**: no incluye antena, LNAs, SAW externo, ruido real, interferentes ni el comparador adaptativo de ADSBee. Tampoco incluye parásitos de encapsulado/PCB, saturación detallada, carga capacitiva real, dispersión del proceso ni temperatura. La salida es un búfer ideal para carga ligera; no usar para evaluar capacidad de corriente o estabilidad. La guía de 13,7 mA se repartió entre los dos pines sólo para mostrar la caída en el desacople; no es un modelo de alimentación. La validación siguiente es comparar con medidas reales de VOUT y de los flancos, usando una fuente de 1090 MHz calibrada en el plano de entrada y la misma carga.

**Fuente:** [Analog Devices, AD8313, hoja de datos Rev. F](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf), tabla 2 (pp. 3–4), tabla de pines, figuras 10/11, 26 y 29. [Página oficial del componente](https://www.analog.com/en/products/ad8313.html). En los recursos públicos consultados no se identificó un macromodelo SPICE de ADI para este integrado.
