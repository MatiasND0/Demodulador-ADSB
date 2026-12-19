# TC IV | Cadena receptora nominal a 1090 MHz

Abrir `Cadena_RF_1090.asc` en LTspice y ejecutar **Run**. Se incluyen los símbolos y bibliotecas. No se necesita el PWL externo: la fuente genera tres pulsos de portadora de 500 ns con -100 dBm disponibles en una carga adaptada de 50 ohm. Cambiar `.param PIN` para ensayar otros niveles.

Topología: fuente de 50 ohm → BLB01 → BVD9 → BLB01 → BVD9 → AD8313 en modo RSSI. Nodos para sondear: `RF_IN`, `LNA1_OUT`, `SAW1_OUT`, `LNA2_OUT`, `RF_DET`, `V(INHI,INLO)` y `V(VOUT)`. En el registro SPICE aparecen las tensiones RMS durante la zona estable del primer pulso y las medidas de salida. Las tensiones nodales no equivalen necesariamente a potencia entregada: hay reflexiones y puertos no perfectamente adaptados.

- Los BLB01 usan el equivalente bilateral local de los parámetros S a 1090 MHz, 3 V, del [fabricante BeRex](https://documents.berex.com/S2P/BLB01-3V.S2P). El valor S21 de cada etapa es 18,399 dB en el puerto de referencia de 50 ohm. El modelo no representa ruido, compresión ni la polarización física.
- Las dos secciones de filtro copian el BVD de nueve resonadores de la variante de 14 MHz `TFS1090F_BVD_9_14MHz.cir` del repositorio. Su pérdida nominal en puertos adaptados es de 1,632 dB por sección a 1090 MHz. No es un modelo extraído del TFS1090F de [Microchip](https://www.microchip.com/en-us/product/TFS1090F-SAW-Filter).
- AD8313: mismo modelo comportamental del banco original, aproximado desde la [hoja de datos de ADI](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf). La señal por debajo de la zona logarítmica típica depende del piso asumido. Este ensayo no determina sensibilidad, tasa de errores ni comportamiento frente a interferencia real. No incluye comparador.
