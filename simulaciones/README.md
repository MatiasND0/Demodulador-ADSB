# Simulaciones del receptor ADS-B de 1090 MHz

**Pregunta para la defensa** — Si el ruido deforma los pulsos, ¿cómo podemos recuperar la trama?

La demostración dura unos cinco minutos. Las figuras permiten seguirla sin instalar programas. Para repetirla usamos MATLAB y Simulink R2024a, LTspice 26 y Python con NumPy.

[Bitácora de decisiones y ensayos](BITACORA_TC4_ADSB.md) · [Cálculo del filtro](03_filtro_rf/Butterworth_1090.pdf) · [Plan de verificación del proyecto](../informe-latex/sections/12-simulacion-verificacion.tex)

**Alcance actual (18/12).** Simulink genera RF ideal y con ruido, exportada como PWL. LTspice ya reproduce la RF y el filtro durante 120 µs; el detector I/Q sigue siendo independiente. Python permite repetir la detección. Ver [bibliografía](../bibliografia/README.md) y [bitácora](BITACORA_TC4_ADSB.md). Los objetivos del filtro son provisionales ante la nueva matriz.

## 1. Trama y PPM

Abrir [Trama_ADSB_PPM.slx](01_trama_ppm/Trama_ADSB_PPM.slx) y pulsar **Run**. Mostrar primero los 120 µs completos y ampliar los primeros 12 µs.

- Los cuatro pulsos iniciales permiten ubicar el preámbulo. Los 112 bits empiezan a los 8 µs.
- Cada bit dura 1 µs. Un pulso de 0,5 µs en la primera mitad representa un 1 y en la segunda, un 0.
- El mensaje empieza con el hexadecimal 8. Leer los primeros cuatro bits en pantalla y comprobar que dan **1000**.

![Trama y detalle de la modulación PPM](01_trama_ppm/Trama_PPM.png)

## 2. Portadora y ruido

Abrir [ADSB_RF_AWGN.slx](02_portadora_awgn/ADSB_RF_AWGN.slx). En **SNR dB** poner 15, ejecutar y abrir **Ver RF**. Repetir con 9. Mirar un hueco entre pulsos para apreciar cómo aumenta el ruido. Ampliar unos nanosegundos dentro de un pulso para distinguir la portadora.

La PPM enciende y apaga la senoide de 1090 MHz. El ruido se suma también durante los silencios. Acá la SNR se define **antes del filtro** sobre toda la banda muestreada. Los 9 dB del ensayo de detección se refieren al ruido **después del filtro**.

![Señales del modelo de radiofrecuencia](02_portadora_awgn/ADSB_RF.png)

### Exportacion de RF hacia LTspice (variante local)

1. Abrir [ADSB_RF_AWGN_PWL.slx](02_portadora_awgn/ADSB_RF_AWGN_PWL.slx), variante del modelo original.
2. Ajustar **SNR dB** y ejecutar **Run**. Al terminar, el bloque de exportacion y el callback guardan `04_detector/generados/rf_recibida.mat` y `04_detector/generados/rf_recibida.pwl`.
3. En LTspice, elegir una fuente PWL desde archivo y seleccionar `rf_recibida.pwl`. El archivo contiene exactamente dos columnas (tiempo [s], tension [V]), sin encabezado, sin decimacion.
4. Mantener las terminaciones de 50 ohm del circuito de filtro y usar un analisis transitorio. La amplitud de Simulink esta normalizada y la SNR configurada es previa al filtro, no la SNR del detector. El circuito AC y la trama fija del detector permanecen intactos.

Prueba local de Simulink: 960000 muestras a 8 GHz, intervalo de 125 ps, desde 0 hasta 119.999875 us. La exportación y el ensayo RF transitorio completo en LTspice fueron verificados. Las salidas grandes están excluidas de Git. Para RF ideal, exportar el nodo antes de AWGN a rf_ideal_recibida.mat y ejecutar exportar_pwl("rf_ideal_recibida.mat","rf_ideal_recibida.pwl") desde 04_detector/generados; el conversor no sobrescribe un PWL existente.

## 3. Filtro RF

Abrir [Filtro_RF.asc](03_filtro_rf/Filtro_RF.asc) y ejecutar el barrido de 1020 a 1140 MHz. Mostrar la magnitud de V(out) en dB. Con fuente AC de 2 V y puertos de 50 Ω, su valor numérico representa S₂₁. Primero verificar los interferentes y después ampliar la banda útil.

| Frecuencia | Atenuación requerida | LC ideal en LTspice |
|---|---:|---:|
| 1030 MHz | ≥ 43 dB | 59,63 dB |
| 1065 MHz | ≥ 32 dB | 36,36 dB |
| 1085 y 1095 MHz | ≤ 1 dB | 1,00 dB |
| 1115 MHz | ≥ 32 dB | 35,79 dB |

![Barrido de LTspice y detalle de los bordes](03_filtro_rf/Respuesta_RF.png)

Los 10 MHz son la separación entre bordes a 1 dB. A media potencia el ancho es 12,53 MHz. El circuito ideal cumple la máscara provisional utilizada en su síntesis, no necesariamente la nueva matriz. Para evaluar el SAW hace falta su respuesta real.

### Ensayo transitorio con la trama de Simulink

1. Ejecutar [ADSB_RF_AWGN_PWL.slx](02_portadora_awgn/ADSB_RF_AWGN_PWL.slx) para generar el PWL.
2. Abrir y ejecutar [Filtro_RF_Transitorio.asc](03_filtro_rf/Filtro_RF_Transitorio.asc) en LTspice. El esquema tiene tres fuentes seleccionables: AC, RF ideal y RF con ruido. Al momento de revisar, V_AC está conectada: para el transitorio, desconectarla, conectar solo la fuente PWL deseada, comentar .ac y activar .tran. Nunca conectar dos fuentes en paralelo. Para el barrido original, abrir [Filtro_RF.asc](03_filtro_rf/Filtro_RF.asc). La [netlist equivalente](03_filtro_rf/Butterworth_1090_PWL.cir) sirve para correr sin interfaz grafica.
3. En el archivo RAW, graficar V(in) y V(out); ampliar los primeros 8 us para ver el preambulo. V(gen) es la tension de la fuente antes de sus 50 ohm. La simulacion cubre 120 us, con paso maximo de 125 ps.

Este ensayo usa el LC ideal y termina antes del detector: no sustituir Trama_9dB.inc, que contiene senales I/Q. Las dos mediciones RMS sirven para comparar ventanas de un pulso y una pausa, no para certificar SNR ni sensibilidad. [Formato PWL de Analog Devices](https://www.analog.com/en/resources/technical-articles/ltspice-piecewise-linear-functions-for-voltage-current-sources.html).

### Realización discreta y selección tecnológica (18/12)
- [Butterworth directo](03_filtro_rf/Filtro%20RF%20transitorio%20real/Butterworth%20directo/README.md): muestra por qué el reemplazo uno a uno falla; la simulación extrapolada de la bobina no es válida en 1090 MHz.
- [Hong–Lancaster afinado](03_filtro_rf/Filtro%20RF%20transitorio%20real/Hong%20Lancaster%20afinado/README.md): principal candidato LC para el informe, S21=−13,40 dB (BW 12,64 MHz); transitorio completo con pulso 28,06 mV RMS. Archivo AC, sin pérdidas, modelo fabricante y transitorio; BOM incluido.
- [LC CS/DC iniciales](03_filtro_rf/Filtro%20RF%20transitorio%20real/README.md): antecedentes experimentales, no repetir en defensa salvo comparación. Las simulaciones de convergencia respaldan la precisión temporal. No se borraron.
- [Bibliografía SAW](../bibliografia/README.md): siguiente etapa electromecánica y síntesis acústica. TFS1090F aún requiere modelo S2P o VNA.
- Ignorar salidas .raw, .net, .log, .db, autosaves y MAT/PWL; conservar los esquemas, scripts y datos de entrada no regenerables, BOM y tablas de resultados.

## 4. Detector

Abrir [Detector_9dB.asc](04_detector/Detector_9dB.asc) con [Trama_9dB.inc](04_detector/Trama_9dB.inc) en la misma carpeta. Ejecutar y ampliar de 3 a 16 µs. Este ensayo carga otra trama con ruido fijo. Empieza a los 4 µs y los datos a los 12 µs.

1. Mostrar V(det), V(bb) y V(th). El RC suaviza la señal del detector. El comparador cambia de estado al cruzar 0,8265 V.
2. Superponer V(out) y V(ref). Buscar cruces breves que podrían dar una lectura equivocada si se toma una sola muestra.
3. Repetir con el mismo archivo reproduce el mismo ruido. Para ver la entrada en MATLAB, ejecutar [graficar_ADSB.m](04_detector/graficar_ADSB.m) desde esa carpeta.

![Envolvente, umbral y comparación con la trama ideal](04_detector/Salida_9dB.png)

## 5. ¿Alcanzan 9 dB?

Desde la raíz del repositorio ejecutar con Python y NumPy instalados.

```powershell
python simulaciones/05_monte_carlo/validar_9dB.py
```

El [ensayo](05_monte_carlo/validar_9dB.py) compara leer una muestra central con exigir al menos 11 de 20 muestras altas en cada medio bit. Se cuentan las tramas con todos los intervalos correctos, incluido el preámbulo.

| SNR | Muestra central | Mayoría |
|---|---:|---:|
| 8 dB | 0,20 % | 68,95 % |
| 9 dB | 6,35 % | 98,45 % |
| 10 dB | 18,30 % | 99,25 % |

**Cierre de la defensa.** A 9 dB, la mayoría recuperó 1969 de 2000 tramas y superó el objetivo del 90 %. El modelo conoce el instante de inicio. Falta comprobar si el receptor encuentra el preámbulo entre el ruido y cuántas falsas alarmas produce.

## Próxima demostración integrada

Usar una misma trama, semilla y referencia temporal. Dividir la entrada en tres ramas para comparar la función de transferencia calculada, el circuito LC y el SAW con sus parámetros S (.s2p). Mostrar las curvas de transmisión superpuestas y, debajo, el mismo pulso antes y después de filtrar. Medir el retardo antes de alinear las señales.

Medir señal y ruido por separado a la salida de cada rama. Conectar el detector y comparar la trama recuperada con la original. Barrer la SNR y registrar errores de bit, porcentaje de tramas completas y falsas alarmas. La [bitácora](BITACORA_TC4_ADSB.md) detalla las hipótesis que quedan por verificar.
