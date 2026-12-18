# Hong y Lancaster - LC acoplado afinado (TC4)

Ejemplo educativo de tres resonadores paralelos acoplados capacitivamente. Variante independiente; no modifica el Butterworth original ni el ejemplo CS. Objetivo provisional: f0=1090 MHz, BW a -3 dB relativa=12.53 MHz, puertos 50 ohm, sin afirmar cumplimiento de la mascara completa.

## Fundamento
Winder, Analog and Digital Filter Design, 2nd ed., pp. 54-56 y 173-180; Hong y Lancaster, Coupled Resonator Circuits, https://onlinelibrary.wiley.com/doi/10.1002/0471221619.ch8. Prototipo g0=g1=g3=g4=1, g2=2; FBW=12.53/1090=0.011495; Qe~87, k12=k23~0.00813. Se sintonia luego el circuito a partir de su matriz ABCD en frecuencia. El valor LC de aislamiento no incluye los capacitores de acople; estos se compensan al ajustar los tanques.

Para disminuir las perdidas se selecciona Coilcraft 0603DC-3N3XGRW (3.3 nH, 2%, Q tip 94 a 900 MHz y 125 a 1.7 GHz, SRF tip 9.3 GHz). Ver:
https://www.coilcraft.com/en-us/products/rf/ceramic-core-chip-inductors/0603-(1608)/0603dc/0603dc-3n3/
https://www.coilcraft.com/getmedia/9c0c540c-1001-4706-a81a-e45fbfd579ca/spice_0603dc.pdf
El modelo de fabricante incluye R2=0.032 ohm en serie con el paralelo de (R1=15 ohm + Cpar=0.074 pF) y (Rvar=k*sqrt(f) + L=3.3 nH), k=5.23e-6. Tabla: limite superior 14 GHz del modelo dependiente de frecuencia. Aqui se fija Rvar a f0 (0.17267 ohm), aproximacion local de banda estrecha, no se pretende que la version congelada sea valida en toda la banda de 14 GHz. A f0 la impedancia de este modelo es 0.210707+j22.862423 ohm, que corresponde a L efectiva=3.338227 nH y Q=108.50. No es la inductancia impresa en la pieza: es el equivalente de impedancia local del componente. Q del tanque real sera menor si incluimos las perdidas de C y PCB.

Con el equivalente local, barrido numerico y redondeo a combinaciones de catalogo: Cin=Cout=0.47 pF, C12=C23=0.05 pF, C1=C3=5.6+0.27=5.87 pF, C2=5.6+0.7=6.3 pF. BOM.csv identifica piezas nominales, no confirma disponibilidad comercial local ni garantiza tolerancia final. La tolerancia del capacitor de 0.05pF es +/-0.01pF (20%). Los pads y pistas pueden tener capacitancias comparables. Las inductancias tienen tolerancia de 2%, lo que aislado desplazaria f0 del orden de 1%=10.9MHz. Modelar tolerancias, ESR/ESL de C y layout; se requiere ajuste y VNA.

## Resultados LTspice 26.0.1 verificados
| Modelo | S21 1085 | S21 1090 | S21 1095 | BW -3 dB relativa | S11 1090 |
|---|---:|---:|---:|---:|---:|
| CS previo | -25.74 | -24.29 | -24.65 | ~18.1 MHz (modelo analitico) | n/a |
| Afinado nominal local | -15.14 | -13.40 | -15.37 | 12.64 MHz | -17.72 dB |
| Afinado fabricante (Rvar congelada) | -15.23 | -13.46 | -15.47 | 12.50 MHz | -17.68 dB |
| Mismos C y L, sin Rser | -0.41 | -0.41 | -2.43 | ver RAW | -10.44 dB |
| SAW TFS1090F (datasheet) | PB1 max 3 dB de perdida absoluta | tip 1.8 dB | PB1 max 3 dB de perdida absoluta | no declarado como BW -3 dB relativo | ver datasheet |
Todas las magnitudes S21 estan en dB absolutos (no se normaliza la perdida). Fuente AC=2 V, Rg=RL=50 ohm: S21=V(out), S11=V(in)-1 (fasores). La mejora en el centro es ~10.89 dB respecto del CS. Se observa que eliminar las perdidas recupera gran parte de la transmision, pero no garantiza la forma Butterworth exacta con los valores redondeados. El ancho relativo por si solo no garantiza la mascara. La aproximacion de perdidas pequenas IL~4.343*sum(g)/(FBW*Qu) estima Qu~504 para IL<=3 dB; no extrapolar esta expresion a gran perdida para obtener una cifra exacta.

Transitorio con la misma RF ideal de Simulink y paso maximo 25 ps, hasta 120 us: primer pulso RMS 28.06 mV (0.15-0.45 us), frente a 10.89 mV del CS anterior. No es comprobacion de sensibilidad, demodulacion o SNR. No se ha medido hardware.

## Archivos
- Hong_Lancaster_Afinado_AC.asc: grafico con equivalente local de la bobina y C nominales.
- Hong_Lancaster_Afinado_Sin_Perdidas.asc: mismos nominales sin Rser, para aislar el efecto de las perdidas.
- Hong_Lancaster_Modelo_Fabricante_AC.cir: modelo mas detallado con Rvar congelada en f0.
- Hong_Lancaster_Afinado_Transitorio.asc: entrada de la trama RF ideal desde Simulink, PWL; cambiar el nombre unicamente para ensayo con ruido.
- RAW y LOG: resultados de las corridas; BOM.csv: referencias comerciales. PDFs base compartidos en ../datasheets, incluida la hoja de familia 0603DC y la del SAW.

## Paso al SAW
El LC afinado no demuestra que toda realizacion LC sea inviable. Muestra que con estas piezas y esta topologia es dificil llegar a la perdida requerida. Elegir tecnologia bajo la misma mascara y verificar fase/retardo de grupo, respuesta temporal, adaptacion y tolerancias. TFS1090F: https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf. PB1 +/-5 MHz, perdida tip 1.8 dB, maxima 3 dB, variacion maxima 1.2 dB; PB2 +/-7 MHz, maxima 3.5 dB. No equiparar PB1/PB2 con BW relativo -3 dB.
Bibliografia para transduccion piezoelectrica: Alper Sisman (2024), A Complete LTspice Simulation Model for SAW Devices, pp 59-69, https://doi.org/10.7240/jeps.1304351, PDF https://dergipark.org.tr/tr/download/article-file/3170622. Documento local: D:/OneDrive/Materias/teoria de circuitos 4/Proyecto/ADS-B-2026/referencias/SAW Filter.pdf. Seccion 1.1 Mason/IDT; 1.2 BVD; 1.3 respuesta impulsional. Para ecuaciones constitutivas: https://www.mdpi.com/2072-666X/13/7/1116 seccion 2.1 ecuaciones 1-4. White y Voltmer (1965), https://www2.eecs.berkeley.edu/Pubs/TechRpts/1965/Archive/ERL-m-132.pdf. El modelo BVD de un resonador no equivale automaticamente al SAW completo de dos puertos; contrastar con S21/S11 del fabricante o medicion.

**Bibliografía PDF canónica:** [../../../../bibliografia/datasheets](../../../../bibliografia/datasheets). Las copias antiguas de fichas se conservan en local y se ignoran para evitar versionar duplicados. Las rutas de las fichas en los BOM históricos pueden referir a esas copias; el índice de bibliografía identifica los mismos PDF.
