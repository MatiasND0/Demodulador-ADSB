# TFS1090F - modelo equivalente BVD de nueve resonadores

Reproduccion de los componentes equivalentes proporcionados por Alan, con cinco resonadores serie, cuatro shunt y dos inductores de adaptacion de 40 nH **en derivacion** en los puertos. El modelo sin adaptacion o con inductores serie no reproduce la perdida/rechazo comunicados. Se usa Rser=2*pi*1090e6*40e-9/50 (5.479 ohm), constante para LTspice; QL=50 nominal en f0. Q acustico nominal 1300; los valores de Ra, La y Ca estan redondeados tal como fueron proporcionados.

Fuente de limites: Microchip, TFS1090F v1.1, 28/07/2021, pp. 1-2, https://ww1.microchip.com/downloads/aemdocuments/documents/RFSP/ProductDocuments/DataSheets/TFS1090F.pdf . Modelo BVD: Gimenez Bonastre (2016), cap. 2, https://hdl.handle.net/10803/399512 .

Abrir TFS1090F_BVD_9_propuesto.asc en LTspice y ejecutar AC. Fuente 2 V AC con Rg=RL=50 ohm: S21=dB(V(out)); S11=dB(V(in)-1); retardo de grupo = -d(phi)/d(omega). El .cir es la netlist equivalente. Ejecutar python reproducir_9.py (NumPy) para regenerar resultados y curvas. La mascara de 10 MHz a 3 GHz se comprueba numericamente con paso 0.1 MHz; banda principal con paso 10 kHz. Candidatos.json contiene otros ajustes independientes, no forman parte del esquema proporcionado.

Modelo ilustrativo, no modelo oficial del dispositivo. Sin S2P complejos o informacion de la estructura interna no se identifica univocamente el TFS1090F. Los parasitos, modos espurios, dependencia de Q y tolerancias reales quedan sin validar. No demuestra fabricabilidad ni cumplimiento garantizado.

## Resultados de la reproduccion

{
  "IL_1090_dB": 1.1980364791346785,
  "ILmax_PB1_dB": 1.7990420931989966,
  "ILmax_PB2_dB": 3.1345614738529592,
  "ripple_PB1_dB": 0.6973899793109919,
  "RLmin_PB1_dB": 20.81752743185753,
  "RLmin_PB2_dB": 14.791485752448285,
  "GD_ripple_PB1_ns": 29.365552746459286,
  "rej_1030_dB": 51.8176747667313,
  "mascara": [
    {
      "lo_MHz": 10,
      "hi_MHz": 1020,
      "limit_dB": 40,
      "min_dB": 49.35070670649759,
      "freq_min_MHz": 968.9,
      "pass_model": true
    },
    {
      "lo_MHz": 1020,
      "hi_MHz": 1040,
      "limit_dB": 45,
      "min_dB": 50.59186668656121,
      "freq_min_MHz": 1020.0,
      "pass_model": true
    },
    {
      "lo_MHz": 1040,
      "hi_MHz": 1060,
      "limit_dB": 40,
      "min_dB": 54.64871273737742,
      "freq_min_MHz": 1040.0,
      "pass_model": true
    },
    {
      "lo_MHz": 1060,
      "hi_MHz": 1065,
      "limit_dB": 30,
      "min_dB": 46.39752413478853,
      "freq_min_MHz": 1065.0,
      "pass_model": true
    },
    {
      "lo_MHz": 1115,
      "hi_MHz": 1120,
      "limit_dB": 30,
      "min_dB": 94.28285154334264,
      "freq_min_MHz": 1115.0,
      "pass_model": true
    },
    {
      "lo_MHz": 1120,
      "hi_MHz": 1700,
      "limit_dB": 40,
      "min_dB": 46.53634036539216,
      "freq_min_MHz": 1700.0,
      "pass_model": true
    },
    {
      "lo_MHz": 1700,
      "hi_MHz": 2000,
      "limit_dB": 37,
      "min_dB": 45.774689929417995,
      "freq_min_MHz": 2000.0,
      "pass_model": true
    },
    {
      "lo_MHz": 2000,
      "hi_MHz": 3000,
      "limit_dB": 32,
      "min_dB": 45.03039440056297,
      "freq_min_MHz": 2970.9,
      "pass_model": true
    }
  ]
}


## Comparacion de variantes y modelo seleccionado

- [Reproduccion del modelo inicial](TFS1090F_BVD_9_propuesto.asc): 9 resonadores y adaptacion inductiva; ancho absoluto de 20.57 MHz y variacion de retardo de 29.37 ns.
- [Variante 9 optimizada](Variante%209%20optimizada/README.md): mejora el retardo, aunque conserva una banda demasiado ancha para el objetivo adicional.
- [Variante de 14 MHz](Variante%2014MHz/README.md): referencia circuital actual. Ancho a -3 dB absoluto de 14.206 MHz (1082.902 a 1097.109 MHz); ancho relativo al maximo de 17.824 MHz. Perdida a 1090 MHz: 1.632 dB; perdida maxima PB1/PB2: 2.043/2.925 dB; ondulacion PB1: 0.415 dB; RL minimo PB1/PB2: 17.434/10.076 dB; variacion del retardo PB1: 11.313 ns; rechazo a 1030 MHz: 46.772 dB. Mascara satisfecha por el modelo numerico muestreado. Verificacion de la netlist grafica en LTspice: 16 001 puntos, discrepancia de S21 inferior a 0.000001 dB.

El objetivo de 14 MHz a -3 dB absoluto es adicional; PB1 y PB2 de la hoja de datos no definen directamente el ancho a -3 dB. La adaptacion PB2 queda con un margen reducido. Los resultados son simulaciones, no mediciones ni garantia de fabricabilidad. Referencia consultable: [Gimenez Bonastre (2016), tesis, cap. 2 y 4](../../../bibliografia/saw/Gimenez_Bonastre_2016_Sintesis_Filtros_Acusticos.pdf).
