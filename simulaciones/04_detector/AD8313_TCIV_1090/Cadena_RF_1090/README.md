# TC IV | Cadena receptora nominal a 1090 MHz

Abrir `Cadena_RF_1090.asc` en LTspice y ejecutar **Run**. Se incluyen los símbolos y bibliotecas. No se necesita el PWL externo: la fuente genera tres pulsos de portadora de 500 ns con -100 dBm disponibles en una carga adaptada de 50 ohm. Cambiar `.param PIN` para ensayar otros niveles.

Topología: fuente de 50 ohm → BLB01 → BVD9 → BLB01 → BVD9 → AD8313 en modo RSSI. Nodos para sondear: `RF_IN`, `LNA1_OUT`, `SAW1_OUT`, `LNA2_OUT`, `RF_DET`, `V(INHI,INLO)` y `V(VOUT)`. En el registro SPICE aparecen las tensiones RMS durante la zona estable del primer pulso y las medidas de salida. Las tensiones nodales no equivalen necesariamente a potencia entregada: hay reflexiones y puertos no perfectamente adaptados.

- Los BLB01 usan el equivalente bilateral local de los parámetros S a 1090 MHz, 3 V, del [fabricante BeRex](https://documents.berex.com/S2P/BLB01-3V.S2P). El valor S21 de cada etapa es 18,399 dB en el puerto de referencia de 50 ohm. El modelo no representa ruido, compresión ni la polarización física.
- Las dos secciones de filtro copian el BVD de nueve resonadores de la variante de 14 MHz `TFS1090F_BVD_9_14MHz.cir` del repositorio. Su pérdida nominal en puertos adaptados es de 1,632 dB por sección a 1090 MHz. No es un modelo extraído del TFS1090F de [Microchip](https://www.microchip.com/en-us/product/TFS1090F-SAW-Filter).
- AD8313: mismo modelo comportamental del banco original, aproximado desde la [hoja de datos de ADI](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf). La señal por debajo de la zona logarítmica típica depende del piso asumido. Este ensayo no determina sensibilidad, tasa de errores ni comportamiento frente a interferencia real. No incluye comparador.

## PWL de Simulink y filtros explícitos

Abrir `Cadena_RF_1090_PWL_RLC.asc`. Usa `../../generados/rf_recibida.pwl` (con ruido). Para la variante ideal, editar Vwave y elegir `../../generados/rf_ideal_recibida.pwl`. Ambos archivos tienen 960 000 muestras a intervalos de 125 ps. El transitorio visible es de 12 us por defecto (preámbulo y primeros bits); cambiar `TSTOP=120u` para toda la trama. La corrida completa tarda más y genera más datos.

La entrada de Simulink es normalizada. Se normaliza la tensión Thevenin con el RMS de la señal ideal interpolada linealmente durante el primer pulso (0,15–0,45 us: 0,66533594 V), aun al usar la señal con ruido. Así, -100 dBm es la potencia disponible de la **portadora**, no un RSSI medido ni la suma señal + ruido. No se añade otra portadora. En la mitad inferior están ambos filtros con 36 elementos RLC cada uno; su netlist se comparó contra el modelo de 14 MHz de referencia.

Control de consistencia: `Control_AC_1090.cir` da -1,635 dB en el filtro aislado y +33,19 dB en el plano RF inmediatamente anterior al acoplamiento del detector (referencia de fuente adaptada de 50 ohm). La corrida PPM sintética de la cascada no reprodujo ese balance en transitorio: dio unos 12,3 uV RMS en RF_DET y una variación nominal de ~3,7 mV en VOUT. La causa no está cerrada. No usar esa corrida ni el balance AC para afirmar sensibilidad a -100 dBm o funcionamiento del enlace.

Verificación PWL en LTspice 24.0.12: se reprodujo el primer microsegundo con el archivo real con ruido y los dos filtros dibujados. En 0,31–0,44 us se midieron 1,75 uV RMS en RF_IN, 23,62 uV en LNA1_OUT, 3,72 uV en SAW1_OUT, 49,39 uV en LNA2_OUT, 12,36 uV en RF_DET y 12,32 uV diferenciales. El pico de VOUT en ese primer microsegundo fue 0,3818 V. La discrepancia AC/transitorio también se observa con el PWL, por lo que no se presenta como medición de sensibilidad.

## Comparador MCP6566

`Cadena_RF_1090_PWL_RLC_MCP6566.asc` conserva los dos filtros RLC abiertos e incorpora la red del comparador del esquema de referencia. VOUT del AD8313 es RF_DET_OUT de la figura:
- FAST (entrada +, pin 3): R14 1 kohm, C31 3 pF.
- LEVEL (entrada −, pin 4): R15 10 kohm, C30 200 pF. R12 de 100 kohm polariza LEVEL desde LEVEL_BIAS.
- LEVEL_BIAS: R9 10 kohm y C17 100 nF promedian LEVEL_PWM. Para el ensayo RF de pocos microsegundos se usa su valor promedio en DC con `VBIAS=0.40`. Es un punto de prueba, no un ajuste verificado del equipo real.
- RSSI: R18 10 kohm y C32 1 nF. U5 a 3,3 V con C18 de 100 nF. PULSES tiene el pull-up R13 de 1 kohm; CLOAD_TEST de 10 pF es una carga de prueba separada, no pertenece a la figura.

El [MCP6566 de Microchip](https://www.microchip.com/en-us/product/MCP6566) tiene salida open drain. El modelo incluido es funcional: retardo nominal de prueba de 45 ns, 50 ohm aproximados en conducción y offset nominal de cero. No simula dispersión de offset, ruido, histéresis ni variación de retardo con sobreexcursión. Comparar `V(FAST)` con `V(LEVEL)` y observar `V(PULSES)`. Un margen de pocos mV no confirma detección real, más aún mientras siga abierta la discrepancia AC/transitorio de RF.

Prueba MCP6566: los primeros 2 us del PWL con ruido, a -100 dBm de portadora disponible y VBIAS=0,40 V, dieron PULSES entre 0,157 y 3,30 V y un margen máximo FAST−LEVEL de 1,79 mV. Esto verifica la conmutación del modelo nominal; no verifica fidelidad de los pulsos, decodificación ni sensibilidad real.
