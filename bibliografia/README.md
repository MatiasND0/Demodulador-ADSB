# Bibliografía técnica de TC4 — 18/12/2026

Fuentes usadas y referencias incorporadas para la siguiente etapa. [Listado general](../referencias.md). Los resultados propios están en [simulaciones](../simulaciones/README.md).

## Síntesis
- Steve Winder, Analog and Digital Filter Design, 2.ª ed., 2002, pp. 54–56, 173–180 y 256: aproximación, síntesis y transformación. PDF en consulta_local/Winder_2002_Analog_and_Digital_Filter_Design.pdf (consulta local).
- Díaz, Blanco, D'elia y Castro, Teoría moderna de filtros, UNLaM, 2C 2024, pp. 4–8, 22, 39. Informe de 43 páginas en consulta_local/UNLaM_TC4_2024_Teoria_Moderna_de_Filtros.pdf.
- Hong y Lancaster, Microstrip Filters for RF/Microwave Applications, 2001, cap. 8, [Coupled Resonator Circuits](https://doi.org/10.1002/0471221619.ch8): síntesis con k y Q externo; capítulo original en consulta_local.
- M. Steer, Microwave and RF Design IV: Modules, 3.ª ed., [§2.7 Butterworth y Chebyshev](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Microwave_and_RF_Design_IV:_Modules_(Steer)/02:_Filters/2.07:_Butterworth_and_Chebyshev_Filters) y [§2.9 transformaciones](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Electronics/Microwave_and_RF_Design_IV:_Modules_(Steer)/02:_Filters/2.09:_Filter_Transformations).

## Normas y señal
- [ITU-R M.2413-0](normas/ITU_R_M2413_0_2017.pdf), tabla 1, figura 1, tabla A3-1.
- [ETSI EN 303 363-1](normas/ETSI_EN303363_1_V1_1_1.pdf), V1.1.1, 2022, p. 8.
- [Programa TC4 UNLaM](https://ingenieria.unlam.edu.ar/descargas/601_3715TeoriaCircuitosIV.pdf) (descarga rechazada por servidor).
- OACI Anexo 10 vol. IV, RTCA DO-260B/DO-181: citados en informe general, restringidos; no se adjuntan copias.
- [ADSBee 1090U rev. D](datasheets/ADSBee_1090U_revD_esquematico.pdf): 6 MHz anotados no equivalen a ENBW o BW relativo medido del M1090.
- [Trama de ejemplo](https://mode-s.org/1090mhz/content/ads-b/3-airborne-position.html); [PWL LTspice](https://www.analog.com/en/resources/technical-articles/ltspice-piecewise-linear-functions-for-voltage-current-sources.html).

## RF
[datasheets](datasheets/): Coilcraft 0603CS, 0603DC, 1008CS y modelos SPICE, Murata GJM/LQP03TG, AVX Accu-P, KEMET C0G, Microchip TFS1090F y BeRex BLB01. Enlaces exactos de las piezas en BOM de cada variante.
- [Coilcraft 0603DC-3N3](https://www.coilcraft.com/en-us/products/rf/ceramic-core-chip-inductors/0603-(1608)/0603dc/0603dc-3n3/), [modelo SPICE](https://www.coilcraft.com/getmedia/9c0c540c-1001-4706-a81a-e45fbfd579ca/spice_0603dc.pdf).
- [Selección RF](https://www.coilcraft.com/en-us/resources/application-notes/key-parameters-for-selecting-rf-inductors/), [parámetros S](https://www.coilcraft.com/en-us/models/howto/s-parameters-for-high-frequency-circuit-simulation/).
- [TFS1090F](datasheets/Microchip_TFS1090F.pdf), [BLB01](datasheets/BeRex_BLB01_v6_6.pdf), [AD8313](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8313.pdf) (descarga no completada).

- [Anatech AM1090B1477 cerámico](datasheets/Anatech_AM1090B1477_Ceramic.pdf), 1085–1095 MHz, pérdida máxima 6 dB, 40,64 × 20,32 × 10,16 mm: comparación tecnológica; no seleccionado. [Original](https://anatechelectronics.com/media/pdf/AM1090B1477.pdf).

## SAW
- Ken-ya Hashimoto (2000), [Surface Acoustic Wave Devices in Telecommunications: Modelling and Simulation](https://doi.org/10.1007/978-3-662-04223-6), Springer. Cap. 1 pp. 1–23: ondas acústicas; cap. 3 pp. 47–85: IDT; cap. 4 pp. 87–122: filtros transversales; cap. 5 pp. 123–161: resonadores; cap. 6 pp. 163–190: sustratos; cap. 7 pp. 191–235: COM. Referencia para fundamentar el modelo físico del SAW; no implica conocer el diseño interno del TFS1090F. Copia completa para consulta local: consulta_local/Hashimoto_2000_Surface_Acoustic_Wave_Devices_in_Telecommunications.pdf (la página de copyright reserva derechos; no publicar en el repositorio público sin permiso).
- A. Şişman (2024), [A Complete LTspice Simulation Model for SAW Devices](saw/Sisman_2024_LTspice_Model_SAW_Devices.pdf), pp. 59–69, [DOI](https://doi.org/10.7240/jeps.1304351). §1.1 Mason/IDT; §1.2 BVD, eq. 18–23; §1.3 respuesta impulsional. El modelo validado ~39 MHz no es el TFS1090F.
- White y Voltmer (1965), [PDF UC Berkeley](saw/White_Voltmer_1965_Direct_Piezoelectric_Coupling.pdf), pp. 1–2 y fig. 1: transductor interdigital.
- Li et al. 2022, [artículo](https://www.mdpi.com/2072-666X/13/7/1116) y [PDF](saw/Li_2022_Piezoelectric_Constitutive_Equations.pdf), §2.1 eq. 1–4: ecuaciones piezoeléctricas.
- Li et al. 2023, [artículo](https://www.mdpi.com/2072-666X/14/12/2205) y [PDF](saw/Li_2023_COM_P_matrix.pdf), §2.1 COM y P-matrix.
- **Nueva referencia aportada por Alan:** Alfred Raul Giménez Bonastre (2016), [RF Filters and Multiplexers Based on Acoustic Wave Technologies with Ladder-Type and Cross-Coupled Topologies](saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf), tesis doctoral UAB, [registro](https://hdl.handle.net/10803/399512). Cap. 1 pp. 4–9 SAW/BAW; §2.1 pp. 16–24 BVD/equivalentes/ladder; §2.4 pp. 36–40 Q/acoplamiento; cap. 4 pp. 99–128 síntesis pasabanda. Referencia muy pertinente para justificar la transición; no identifica la red interna del TFS1090F. PDF oficial 172 páginas, mismo tamaño que el adjunto.

## Publicación
Libros/capítulos comerciales y trabajo de equipo se conservan para consulta local, ignorados por Git, no redistribuir sin permiso. Revisar licencias de documentos abiertos antes de publicar (tesis CC). PDFs duplicados en las antiguas carpetas de simulación quedan locales para compatibilidad. [Estado de descargas](fuentes_descargadas.csv).
