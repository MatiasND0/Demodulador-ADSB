# Simulaciones del receptor ADS-B de 1090 MHz

**Pregunta para la defensa** — Si el ruido deforma los pulsos, ¿cómo podemos recuperar la trama?

La demostración dura unos cinco minutos. Las figuras permiten seguirla sin instalar programas. Para repetirla usamos MATLAB y Simulink R2024a, LTspice 26 y Python con NumPy.

[Bitácora de decisiones y ensayos](BITACORA_TC4_ADSB.md) · [Cálculo del filtro](03_filtro_rf/Butterworth_1090.pdf) · [Plan de verificación del proyecto](../informe-latex/sections/12-simulacion-verificacion.tex)

**Alcance actual.** Simulink llega hasta la RF con ruido. En LTspice se ensayan por separado el filtro y el detector. Python permite repetir la detección con distintos ruidos. Las capturas de entrada y salida corresponden a ensayos independientes.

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

## 3. Filtro RF

Abrir [Filtro_RF.asc](03_filtro_rf/Filtro_RF.asc) y ejecutar el barrido de 1020 a 1140 MHz. Mostrar la magnitud de V(out) en dB. Con fuente AC de 2 V y puertos de 50 Ω, su valor numérico representa S₂₁. Primero verificar los interferentes y después ampliar la banda útil.

| Frecuencia | Atenuación requerida | LC ideal en LTspice |
|---|---:|---:|
| 1030 MHz | ≥ 43 dB | 59,63 dB |
| 1065 MHz | ≥ 32 dB | 36,36 dB |
| 1085 y 1095 MHz | ≤ 1 dB | 1,00 dB |
| 1115 MHz | ≥ 32 dB | 35,79 dB |

![Barrido de LTspice y detalle de los bordes](03_filtro_rf/Respuesta_RF.png)

Los 10 MHz son la separación entre bordes a 1 dB. A media potencia el ancho es 12,53 MHz. El circuito ideal cumple la máscara. Para evaluar el SAW hace falta su respuesta real.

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
