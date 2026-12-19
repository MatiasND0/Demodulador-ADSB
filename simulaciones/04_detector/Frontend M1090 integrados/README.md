# Frontend analogico M1090 con integrados

Abrir **Frontend_M1090_integrados.asc** en LTspice, conservando los .asy, frontend_integrados.lib y entrada_12us.pwl junto al esquema. Ejecutar el transitorio. Sondear rf_in, saw1, lna_out, rf_det, V(inhi,inlo), envelope (AD8313) y pulses (MCP6566). La fuente reproduce los primeros 12 us de la PWL ideal de Simulink, escalada a -45 dBm disponibles en 50 ohm; VTH=0.45 V. Si la PWL recortada falta, ejecutar regenerar_entrada.py una vez generada rf_ideal_recibida.pwl.

## Componentes y modelos

- X1/X2: BVD de cinco resonadores, exactamente a partir de ../../03_filtro_rf/Filtro SAW BVD/SAW_BVD_5_resonadores.cir. Equivalente propio, no TFS1090F caracterizado. Se mantiene la red original.
- U1 BLB01: parametros S oficiales a 3 V, medidos, archivo BLB01-3V.s2p. Interpolacion compleja a 1090 MHz; realizacion bilateral local mediante ondas incidentes/reflejadas y retardos que reproducen fase y magnitud en esa frecuencia. Es aproximacion de banda estrecha: no representa el S2P completo, ni NF, compresion o comportamiento de gran senal. Terminales RF de referencia, no pin 7 RFout/Vdd literal; la alimentacion y el enable son equivalentes de polarizacion. No sumar de nuevo red de bias del fixture.
- U2 AD8313: ocho pines con conexion RSSI (VSET=VOUT, PWDN=0, VPOS=3.3 V). Modelo comportamental propio, no macromodelo oficial. Entrada diferencial aproximada 900 ohm//1.1 pF (nominal a baja frecuencia) y terminacion externa 53.6 ohm, capacitores de 100 pF. Pendiente 18 mV/dB e intercepto -93 dBm (900 MHz, aproximacion), salida de dos polos ~12 MHz. La adaptacion real de RF del M1090 queda pendiente.
- U3 MCP6566: cinco pines reales, alimentacion 3.3 V, salida open drain con pull-up 1 kohm y capacitancia ilustrativa 10 pF. Modelo propio con retardo nominal 45 ns, sin variacion de retardo por sobreexcursion, ruido ni histeresis. No se obtuvo macromodelo oficial descargable verificable. No afirmar que la ubicacion/conexion interna de componentes del M1090 es identica a la revision D del 1090U, que se toma como referencia.

## Verificacion

Se netlisteo el .asc grafico y se simulo en LTspice 26.0.1 (12 us, 1 440 016 puntos). Se verifico BLB01 en ambas direcciones con fuentes AC y terminaciones de 50 ohm en BLB01_AC_forward.cir y BLB01_AC_reverse.cir. A 1090 MHz la magnitud y fase reproducen los cuatro parametros interpolados del S2P. Datos en verificacion.json.

El transitorio da envolvente maxima 0.659 V y salida open drain aproximadamente 0.157 a 3.300 V. Existe un pulso de arranque de 0.00645 a 0.04535 us por inicializacion del comparador simplificado; no es un dato recibido. Se observan pulsos, no se acredita decodificacion, sensibilidad, presupuesto de ruido ni equivalencia al M1090 real. Los SAW de cinco resonadores presentan rechazo insuficiente respecto de la mascara TFS1090F previamente estudiada. Los nodos flotantes DC de los capacitores del BVD dan advertencias, pero la simulacion finaliza.

## Bibliografia y procedencia

- ADSBee 1090U rev D [esquematico](../../../bibliografia/datasheets/ADSBee_1090U_revD_esquematico.pdf), U2/U3 BLB01, U4 AD8313 y U1 MCP6566. [M1090 arquitectura de una etapa LNA y dos SAW](https://pantsforbirds.com/product/adsbee-m1090-eval-board/).
- [BeRex BLB01 Rev. 6.6](https://documents.berex.com/BLB01-V6.6.pdf), pp. 3-5; [archivo S2P a 3 V](https://documents.berex.com/S2P/BLB01-3V.S2P).
- [AD8313 Rev F](https://www.analog.com/media/en/technical-documentation/data-sheets/ad8313.pdf), tabla 2, figura 3, pp. 11, 15-16.
- [MCP6566 DS20002143G](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6566-6R-6U-7-9-1.8V-Low-Power-Open-Drain-Output-Comparator-DS20002143G.pdf), pp. 1-4.

## Apertura y rutas

Abrir Abrir_LTspice.cmd en esta carpeta para iniciar el esquema con directorio de trabajo correcto. Todas las dependencias permanecen en rutas relativas al proyecto; no copiar el ASC aislado. Si falta la PWL recortada, el lanzador intenta regenerarla desde la PWL ideal de Simulink.

## Archivos completos de ensayo

El snapshot incluye PWL, netlists y registros locales. Los RAW se eliminaron por ser resultados regenerables. Las senales PWL y MAT se versionan directamente en Git. Los registros pertenecen a ensayos en diferentes estados y no acreditan cumplimiento de requisitos.
