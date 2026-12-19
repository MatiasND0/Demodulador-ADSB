# Filtro SAW de 1090 MHz en LTspice

[SAW_1090_BVD.cir](SAW_1090_BVD.cir) implementa la red simétrica de cinco resonadores BVD en serie y cuatro en derivación con los valores propuestos. Los inductores de adaptación de 40 nH se conectaron en derivación en ambos puertos, lo que reproduce la transmisión informada. Cada inductor tiene 5,48 Ω de resistencia serie constante, calculada con (Q_L=50) a 1090 MHz. La pérdida acústica se representa con los valores (R_A) tabulados.

[SAW_1090_Esquematico.asc](SAW_1090_Esquematico.asc) muestra los componentes editables de cada resonador y ejecuta el mismo barrido.

## Corrida

1. Abrir el archivo `.cir` en LTspice y ejecutar **Run**. El barrido de 10 MHz a 3 GHz tiene paso de 50 kHz.
2. Agregar `V(out)` y `V(ref)` al visor AC para ver S21 y S11. La fuente AC de 2 V y la resistencia de fuente de 50 Ω fijan la tensión incidente en 1 V. `V(ref) = V(in) − V(gen)/2`.
3. Abrir **View → SPICE Error Log** para consultar las mediciones en dB. Para visualizar el retardo, dejar visible `V(out)` y seleccionar **Group Delay** en el menú del eje vertical derecho.

![Transmisión, reflexión y retardo del filtro SAW simulado](Respuesta_SAW_1090.png)

## Resultados nominales de LTspice 24.0.12

| Magnitud | Límite TFS1090F | Simulación | Estado |
|---|---:|---:|---|
| Pérdida a 1090 MHz | — | 1,20 dB | |
| Rechazo a 1030 MHz | ≥ 45 dB | 51,82 dB | Cumple |
| Pérdida máxima en PB1 (1085–1095 MHz) | ≤ 3,0 dB | 1,80 dB | Cumple |
| Pérdida máxima en PB2 (1083–1097 MHz) | ≤ 3,5 dB | 3,13 dB | Cumple |
| Ondulación de transmisión en PB1 | ≤ 1,2 dB | 0,70 dB | Cumple |
| Pérdida de retorno mínima en PB1 | ≥ 12 dB | 20,82 dB | Cumple |
| Pérdida de retorno mínima en PB2 | ≥ 10 dB | 14,79 dB | Cumple |
| Ondulación del retardo de grupo en PB1 | ≤ 25 ns | 29,37 ns | No cumple |

La ondulación de retardo es la diferencia entre el máximo de 76,14 ns y el mínimo de 46,78 ns, calculada antes de redondear. Se obtuvo del archivo RAW de LTspice derivando la fase desenvuelta de S21, (	au_g=-darg(S_{21})/d(2pi f)). Para reproducir el barrido de detalle, sustituir temporalmente la línea `.ac` por `.ac lin 20001 1080Meg 1100Meg` y desactivar las mediciones fuera del intervalo. Con pasos de 50 kHz y 1 kHz la ondulación se redondea a 29,37 ns en ambos casos.

| Intervalo (MHz) | Máscara mínima (dB) | Atenuación mínima simulada (dB) |
|---|---:|---:|
| 10–1020 | 40 | 49,35 |
| 1020–1040 | 45 | 50,59 |
| 1040–1060 | 40 | 54,65 |
| 1060–1065 | 30 | 46,40 |
| 1115–1120 | 30 | 94,28 |
| 1120–1700 | 40 | 46,54 |
| 1700–2000 | 37 | 45,77 |
| 2000–3000 | 32 | 45,03 |

Los límites corresponden a la [hoja de datos del TFS1090F, pág. 1](../../../bibliografia/datasheets/Microchip_TFS1090F.pdf). El barrido nominal caracteriza la red equivalente. Quedan fuera la validación física, los parásitos, las resonancias espurias y las tolerancias térmicas.
