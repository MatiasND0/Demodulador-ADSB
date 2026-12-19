# Frontend analogico M1090 (equivalente funcional)

## Esquema grafico actual (18/12/2026)

Frontend_M1090.asc conserva la edicion experimental del circuito: dos redes BVD de cinco resonadores dibujadas con RLC, un bloque SAW_BVD y tres bloques LNA_EQ, detector y comparador. No es equivalente a la cadena nominal de una LNA ni a Frontend_M1090.cir. Se conserva como ensayo en desarrollo, sin atribuirle los resultados de la cadena original. El esquema usa las PWL completas ../generados/rf_ideal_recibida.pwl y ../generados/rf_recibida.pwl; generarlas desde Simulink antes de abrirlo. La fuente ideal se selecciona mediante B1 y PIN_DBM=-100, con escalado para potencia disponible en 50 ohm y PWL normalizada a 1 V pico. El ensayo dura 12 us. La simulacion previa a las ultimas ediciones finalizo; las prestaciones del esquema actual no se acreditan por ese resultado.

## Ensayo funcional original (netlist independiente)

Abrir Frontend_M1090.asc con LTspice. Los simbolos .asy y frontend_m1090.lib deben permanecer junto al esquema. Ejecutar transitorio y sondear rf_in, saw1, lna_out, rf_det, envelope y pulses. El archivo .cir conserva el ensayo funcional original para simulacion por lotes; los resultados de abajo corresponden a esa version. El ensayo usa los primeros 12 us de rf_ideal_recibida.pwl, con amplitud normalizada y fuente de 50 ohm escalada a PIN_DBM=-55 dBm; no es una prueba de sensibilidad. La entrada recortada se regenera desde la PWL del detector. Los nodos envelope/pulses se inspeccionan en una escala separada de RF.

Se adopta como sustituto de ambos SAW internos el BVD TFS1090F de 14 MHz del desarrollo previo, sin afirmar que sean los mismos componentes. LNA unilateral ideal de 18.4 dB, puertos de 50 ohm. Detector AD8313 comportamental: potencia media a partir de v^2/50, conversion logaritmica con pendiente 18 mV/dB e intercepto -93 dBm (tipicos a 900 MHz, aproximacion a 1090), dos polos de salida con ancho compuesto ~12 MHz; comparador ideal suavizado con VTH=0.45 V. No incluye figura de ruido, P1dB, comportamiento diferencial real, asimetria temporal, parasitos ni tolerancias. No es modelo de fabricante ni garantiza prestaciones del modulo real.

Fuentes:
- Pants for Birds: https://pantsforbirds.com/product/adsbee-m1090-eval-board/ (arquitectura SAW-LNA-SAW).
- Analog Devices AD8313 Rev F, tabla 2 y p. 11: https://www.analog.com/media/en/technical-documentation/data-sheets/ad8313.pdf
- BeRex BLB01 Rev 6.6: https://documents.berex.com/BLB01-V6.6.pdf (referencia LNA, no identificacion de componente interno).
- BVD: Modelo de 14 MHz, carpeta 03_filtro_rf/Filtro SAW TFS1090F BVD/Variante 14MHz.

## Verificacion en LTspice 26.0.1

- El esquema grafico se netlisteo y ejecuto: 12 us completos, 1 440 016 muestras a paso maximo 10 ps, salida comparador 0 a 3.3 V y envolvente maxima 0.6204 V.
- El ensayo AC independiente Frontend_M1090_AC.cir mide ganancia RF de 15.136 dB a 1090 MHz. No incluye la conversion no lineal del detector.
- En el transitorio, primera ventana 0.25-0.45 us, RF detector RMS 0.263 mV; en convergencia_2ps.cir (primer microsegundo) 0.271 mV, diferencia 3.1 %. La amplitud transitoria no coincide con una estimacion de portadora continua en AC; no interpretar como presupuesto de ganancia o sensibilidad. Falta reconciliar respuesta temporal, escala y modelo del receptor. Se observan pulsos, no se valida la trama completa.
- Ver verificacion.json y Respuesta_frontend.svg. Avisos de nodos internos flotantes en DC del BVD, simulacion finaliza.
- Si falta entrada_12us.pwl, ejecutar python regenerar_entrada.py desde esta carpeta, despues de generar la PWL ideal en Simulink.


## Apertura y rutas

Abrir Abrir_LTspice.cmd en esta carpeta para iniciar el esquema con directorio de trabajo correcto. Todas las dependencias permanecen en rutas relativas al proyecto; no copiar el ASC aislado. El lanzador verifica que existan ambas PWL de Simulink; para el ensayo original .cir, regenerar la PWL recortada con regenerar_entrada.py.

## Archivos completos de ensayo

El snapshot incluye PWL, netlists y registros locales. Los RAW se eliminaron por ser resultados regenerables. Las senales PWL y MAT se versionan directamente en Git. Los registros pertenecen a ensayos en diferentes estados y no acreditan cumplimiento de requisitos.

## Correccion de amortiguamiento numerico (18/12/2026)

Los diez inductores del ASC y los nueve de SAW_BVD en frontend_m1090.lib especifican Rser=0 Rpar=1T para evitar la resistencia de amortiguamiento automatica de LTspice; la resistencia acustica Ra del equivalente BVD ya representa las perdidas. Para el primer SAW, a 1090 MHz S21 es -2.597 dB con puertos de 50 ohm, mientras que la relacion de tension entre sus nodos de entrada y salida en AC es -3.604 dB. Antes de corregir, la PWL ideal a 1090 MHz daba -16.85 dB RMS entre esos nodos. En copia de la cadena corregida, ventana 0.35-0.46 us de la primera trama, se obtiene -4.394 dB a paso maximo 10 ps y -3.695 dB a 1 ps. Se recomienda usar paso fino al validar amplitudes; no constituyen mediciones fisicas ni validacion de sensibilidad. Fuente del ajuste: https://wiki.analog.com/_media/disablefetchtracking/ltspice_examples.pdf#page=72 . Los resultados historicos anteriores a esta correccion no son comparables directamente.
