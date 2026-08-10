# Contexto técnico — Receptor ADS-B 1090 MHz para CubeSat LEO

## 1. Objetivo general

Se está diseñando el front-end RF y la etapa de demodulación de un receptor ADS-B embarcado en un CubeSat en órbita LEO.

La misión debe recibir transmisiones ADS-B emitidas por aeronaves en:

* Frecuencia nominal: `1090 MHz`
* Potencia pico de transmisión de referencia: `500 W`
* Potencia equivalente:

[
P_{TX}=10\log_{10}\left(\frac{500}{1,mW}\right)
]

[
P_{TX}\approx 57\ dBm
]

El receptor utiliza un detector logarítmico `AD8313`.

La arquitectura general actualmente considerada es:

```text
Aeronave ADS-B
      │
      ▼
Espacio libre
      │
      ▼
Patch 1090 MHz
      │
      ▼
LNA
      │
      ▼
SAW 1090 MHz
      │
      ▼
LNA
      │
      ▼
SAW 1090 MHz
      │
      ▼
[Ganancia adicional si es necesaria]
      │
      ▼
Adaptación
      │
      ▼
AD8313
      │
      ▼
LPF de banda base
      │
      ▼
MCP6566
      │
      ▼
Salida digital
      │
      ▼
MCU / decodificador ADS-B
```

---

# 2. Presupuesto de enlace preliminar

## 2.1 Potencia transmitida

Se toma como referencia:

[
P_{TX}=500,W\approx57,dBm
]

La potencia recibida se calcula mediante:

[
P_{RX}
======

P_{TX}
+
G_{TX}
+
G_{RX}
------

## L_{FS}

L_{otros}
]

donde:

* `GTX`: ganancia de la antena de la aeronave en dirección al satélite.
* `GRX`: ganancia de la antena del CubeSat.
* `LFS`: pérdida de espacio libre.
* `Lotro`: pérdidas por polarización, orientación, conectores, adaptación, etc.

La pérdida de espacio libre utilizada es:

[
L_{FS}
======

32.44
+
20\log_{10}(f_{MHz})
+
20\log_{10}(d_{km})
]

---

## 2.2 Caso preliminar de referencia

Se utilizó inicialmente:

```text
Frecuencia:                1090 MHz
Altitud CubeSat:           550 km
Altitud aeronave:          ~10 km
Ganancia TX preliminar:    0 dBi
Ganancia RX preliminar:    3 dBi
Pérdidas adicionales:      6 dB
```

Para una aeronave aproximadamente debajo del satélite:

[
d\approx540\ km
]

[
L_{FS}\approx147.8\ dB
]

Entonces:

[
P_{RX}
\approx
57+0+3-147.8-6
]

[
P_{RX}\approx-93.8\ dBm
]

Para geometrías mucho más alejadas se obtuvieron valores próximos a:

[
P_{RX}\approx-105\text{ a }-109\ dBm
]

Por lo tanto, como envolvente preliminar de diseño se está considerando:

[
\boxed{
P_{\text{antena}}\approx-90\text{ a }-105\ dBm
}
]

con un caso conservador:

[
\boxed{
P_{\text{antena,min}}\approx-109\ dBm
}
]

Estos valores todavía son preliminares y dependen fuertemente de:

* Altitud orbital definitiva.
* Ganancia real de la patch.
* Patrón de radiación de la patch.
* Orientación del CubeSat.
* Patrón de radiación de la antena de la aeronave.
* Polarización.
* Distancia inclinada.
* Pérdidas reales de RF.

---

# 3. Antena patch

Se utilizará una antena patch sintonizada alrededor de:

[
f_0=1090\ MHz
]

La patch posee selectividad natural debido a su resonancia, pero **no se considera sustituto de un filtro RF**.

La antena puede ser considerada:

```text
Elemento radiante
+
preselector natural de baja selectividad
```

pero no se debe asumir un rechazo determinado en frecuencias como:

```text
1030 MHz
```

sin medir o simular su:

* `S11(f)`
* ganancia realizada.
* patrón de radiación.
* eficiencia.

Por lo tanto se mantiene el uso de filtros SAW dedicados.

---

# 4. Amplificadores RF

Los amplificadores seleccionados son:

```text
BLB01
```

La cadena comercial tomada como referencia utiliza una arquitectura:

```text
LNA
 ↓
SAW
 ↓
LNA
 ↓
SAW
 ↓
Adaptador
```

Se busca reutilizar conceptualmente esta estructura.

El BLB01 trabaja con impedancias de entrada y salida nominales de:

[
50\ \Omega
]

Alrededor de 1090 MHz se está tomando preliminarmente una ganancia aproximada del orden de:

[
G_{BLB01}\approx18\ dB
]

por etapa cuando se alimenta alrededor de 3 V.

La cantidad definitiva de BLB01 todavía debe determinarse mediante el presupuesto completo de ganancia.

---

# 5. Ganancia requerida

Inicialmente se había utilizado como objetivo:

[
P_{AD8313}\approx-40\ dBm
]

Sin embargo, **no es necesario que todas las señales lleguen exactamente a -40 dBm**.

El AD8313 posee un rango dinámico suficientemente amplio para detectar señales por debajo de ese nivel.

Ejemplo con una cadena:

```text
BLB01
SAW
BLB01
SAW
BLB01
```

Suponiendo:

```text
BLB01: +18 dB cada uno
SAW:   -2 dB cada uno
```

se obtiene:

[
G_{total}
=========

18-2+18-2+18
]

[
G_{total}\approx50\ dB
]

Entonces:

| Entrada antena | Entrada AD8313 aprox. |
| -------------: | --------------------: |
|        -90 dBm |               -40 dBm |
|        -95 dBm |               -45 dBm |
|       -100 dBm |               -50 dBm |
|       -105 dBm |               -55 dBm |
|       -109 dBm |               -59 dBm |

Esto sugiere que **tres BLB01 podrían ser suficientes**, dependiendo del rango real de detección requerido.

Anteriormente también se evaluó una cadena de cuatro BLB01 con aproximadamente 68 dB de ganancia máxima, pero actualmente no se considera automáticamente necesaria.

Debe evitarse agregar ganancia únicamente para conseguir siempre `-40 dBm`, ya que:

* puede reducir el margen frente a interferentes;
* puede producir saturación;
* aumenta consumo;
* aumenta riesgo de oscilaciones;
* aumenta complejidad RF.

---

# 6. Arquitectura RF actualmente preferida

Arquitectura base:

```text
PATCH 1090 MHz
      │
      ▼
BLB01 #1
      │
      ▼
SAW #1
1090 MHz
      │
      ▼
BLB01 #2
      │
      ▼
SAW #2
1090 MHz
      │
      ▼
BLB01 #3
si resulta necesario
      │
      ▼
Adaptación 50 Ω
      │
      ▼
AD8313
```

No se descarta dejar huella PCB para:

```text
BLB01 adicional
```

o:

```text
atenuador / bypass
```

aunque inicialmente no esté poblado.

---

# 7. Posición de los filtros SAW

La arquitectura comercial analizada utiliza:

```text
LNA → SAW → LNA → SAW
```

Esta configuración tiene una ventaja importante frente a:

```text
SAW → LNA
```

porque la pérdida de inserción del primer SAW no degrada directamente la figura de ruido del receptor.

Por Friis, una pérdida colocada antes del primer LNA tiene un efecto mucho mayor sobre:

[
NF_{total}
]

Por eso la arquitectura preferida es:

```text
Patch
 ↓
primer LNA de bajo ruido
 ↓
SAW
```

La desventaja es que el primer LNA queda expuesto a señales fuera de banda.

La selectividad natural de la patch ayuda parcialmente en este punto.

Si posteriormente se detectan interferentes suficientemente intensos como para comprimir el primer BLB01, podría incorporarse antes de él un preselector de muy baja pérdida.

---

# 8. Filtros SAW

Los SAW trabajan en RF alrededor de:

[
1090\ MHz
]

y deben distinguirse claramente del LPF ubicado después del AD8313.

Los filtros SAW cumplen:

```text
Filtrado RF / selección de banda
```

Mientras que el LPF posterior cumple:

```text
Filtrado de la envolvente / banda base
```

---

# 9. Especificación preliminar del filtro RF

Como punto de partida se está considerando:

[
f_0=1090\ MHz
]

con un ancho de banda preliminar del orden de:

[
BW\approx5\text{ a }10\ MHz
]

Un ejemplo utilizado para análisis fue:

[
f_L=1087\ MHz
]

[
f_H=1093\ MHz
]

[
BW=6\ MHz
]

[
f_0\approx1090\ MHz
]

El ancho de banda fraccional correspondiente es:

[
FBW=
\frac{6}{1090}
]

[
FBW\approx0.0055
]

[
FBW\approx0.55%
]

Estos valores todavía deben verificarse contra la forma temporal real de los pulsos ADS-B y el SAW comercial seleccionado.

---

# 10. Aproximaciones Butterworth / Chebyshev

Se quiere poder justificar matemáticamente la respuesta requerida del filtro usando aproximaciones clásicas.

La idea es utilizar:

```text
Butterworth
Chebyshev
Bessel
etc.
```

como **funciones objetivo**, no como representación física directa del SAW.

Ejemplo para un pasa-banda Butterworth:

[
\Omega(f)=
\left|
\frac{f^2-f_0^2}
{BW\cdot f}
\right|
]

y:

[
|H(f)|^2
========

\frac{1}
{1+\Omega(f)^{2n}}
]

Esto permite calcular:

* orden necesario;
* rechazo;
* ripple;
* transición;
* respuesta ideal.

Una posible máscara preliminar sería:

```text
f0                  = 1090 MHz
BW                  = 6–10 MHz
Ripple en banda     = <= 0.5–1 dB
Rechazo @ 1030 MHz  = objetivo a determinar
```

Chebyshev puede resultar conveniente si se busca mayor pendiente fuera de banda para un mismo orden.

---

# 11. Diferencia entre aproximación matemática y SAW

No debe asumirse:

```text
Butterworth
   ↓
calcular L y C
   ↓
obtener físicamente un SAW
```

Un filtro SAW utiliza propagación acústica sobre un material piezoeléctrico y su diseño físico depende de parámetros como:

* velocidad acústica;
* longitud de onda;
* transductores interdigitales;
* cantidad y separación de electrodos;
* reflectores;
* coeficiente de acoplamiento;
* material piezoeléctrico.

La aproximación Butterworth/Chebyshev sirve para definir la **respuesta objetivo**.

El SAW real debe seleccionarse o sintetizarse para aproximarse a esa respuesta.

---

# 12. Modelo circuital de un resonador SAW

Un resonador SAW puede representarse mediante el modelo:

```text
Butterworth–Van Dyke
BVD
```

Importante:

> Butterworth–Van Dyke no significa que la respuesta del filtro sea una aproximación Butterworth.

El modelo BVD básico es:

```text
               C0
        ┌──────||──────┐
        │              │
IN ─────┤              ├──── OUT
        │              │
        └── Rm─Lm─Cm ──┘
```

Equivalentemente:

[
Z_{SAW}
=======

C_0
\parallel
(R_m+L_m+C_m)
]

Los parámetros representan:

```text
C0 = capacitancia estática de los electrodos
Cm = capacitancia motional
Lm = inductancia motional
Rm = pérdidas acústicas/eléctricas
```

---

# 13. Relaciones del modelo BVD

La frecuencia de resonancia serie es aproximadamente:

[
f_s
===

\frac{1}
{2\pi\sqrt{L_mC_m}}
]

La resonancia paralela:

[
f_p
\approx
f_s
\sqrt{
1+\frac{C_m}{C_0}
}
]

Si se conocen:

```text
fs
fp
C0
```

se puede calcular:

[
C_m
===

C_0
\left[
\left(\frac{f_p}{f_s}\right)^2-1
\right]
]

y:

[
L_m
===

\frac{1}
{(2\pi f_s)^2C_m}
]

Si también se conoce el factor de calidad:

[
Q
=

\frac{\omega_sL_m}{R_m}
]

entonces:

[
R_m
===

\frac{2\pi f_sL_m}{Q}
]

Por lo tanto es posible obtener un modelo circuital explícito:

```text
Rm
Lm
Cm
C0
```

para simulación SPICE.

---

# 14. Modelo de un filtro SAW completo

Un filtro SAW real normalmente requiere varios resonadores.

Puede representarse aproximadamente mediante una estructura ladder:

```text
                    Resonador serie
IN ───────────────────[SAW]──────────────┬── OUT
                                         │
                                     [SAW]
                                         │
                                        GND
```

Cada bloque SAW puede sustituirse por un modelo BVD.

Ejemplo con varias secciones:

```text
IN
 │
 ▼
Resonador serie #1
 │
 ├── Resonador shunt #1 ── GND
 │
 ▼
Resonador serie #2
 │
 ├── Resonador shunt #2 ── GND
 │
 ▼
OUT
```

Cada resonador tiene sus propios:

```text
Rm
Lm
Cm
C0
```

Una versión más precisa puede utilizar:

```text
mBVD
```

Modified Butterworth–Van Dyke.

---

# 15. Modelado desde S-parameters

Para un filtro SAW comercial, la representación más realista es utilizar su archivo:

```text
.s2p
```

que contiene:

[
S_{11}(f)
]

[
S_{21}(f)
]

[
S_{12}(f)
]

[
S_{22}(f)
]

Esto permite representar:

* pérdidas reales;
* return loss;
* adaptación;
* transmisión;
* fase;
* interacción con las etapas de 50 Ω.

La estrategia preferida para simulación final es:

```text
SAW comercial
      │
      ▼
archivo .s2p
      │
      ▼
simulación RF
```

Cuando se necesite un modelo circuital equivalente, se puede realizar:

```text
S-parameters
     ↓
Vector fitting / Rational fitting
     ↓
Polos y residuos
     ↓
Modelo equivalente
```

y aproximar la respuesta mediante:

[
S(s)
\approx
D+
\sum_{k=1}^{N}
\frac{R_k}{s-p_k}
]

---

# 16. Estrategia propuesta para justificar el SAW

El diseño puede manejar tres niveles de modelo.

## Nivel 1 — Modelo matemático ideal

Utilizar una aproximación clásica:

```text
Butterworth / Chebyshev
```

para obtener:

```text
Hobjetivo(s)
```

a partir de requisitos como:

* frecuencia central;
* ancho de banda;
* ripple;
* rechazo;
* orden.

---

## Nivel 2 — Modelo circuital equivalente

Representar el SAW mediante:

```text
BVD / mBVD
```

utilizando:

```text
Rm
Lm
Cm
C0
```

y una red de varios resonadores.

---

## Nivel 3 — Componente comercial real

Utilizar:

```text
archivo Touchstone .s2p
```

del filtro seleccionado.

Comparar:

[
|S_{21,ideal}|
]

[
|S_{21,BVD}|
]

[
|S_{21,real}|
]

Esto permite separar claramente:

```text
requisitos matemáticos
vs.
modelo físico equivalente
vs.
componente real
```

---

# 17. AD8313

El detector RF seleccionado es:

```text
AD8313
```

Opera como detector logarítmico de RF.

Su entrada nominal puede aproximarse mediante:

[
900\ \Omega
\parallel
1.1\ pF
]

No debe interpretarse como:

[
900\ \Omega-jX_C
]

sino como una combinación en paralelo.

A:

[
f=1090\ MHz
]

la reactancia de:

[
C=1.1\ pF
]

es aproximadamente:

[
X_C
===

-\frac{1}
{2\pi fC}
]

[
X_C\approx-132.7\ \Omega
]

Entonces:

[
Z_{IN}
======

900
\parallel
(-j132.7)
]

aproximadamente:

[
\boxed{
Z_{IN}
\approx
19-j130\ \Omega
}
]

La adaptación final puede simplificarse utilizando una terminación cercana a 50 Ω recomendada para el dispositivo, en lugar de intentar adaptar directamente toda la impedancia compleja.

---

# 18. Modelo LTspice del AD8313

No se dispone de un macromodelo SPICE oficial completo.

Se desarrolló conceptualmente un modelo comportamental basado en:

```text
Pendiente nominal:       ~18 mV/dB
Intercepto aproximado:   alrededor de -100 dBm
Respuesta de salida:     orden de ~12 MHz
Tiempo de respuesta:     decenas de ns
```

Transferencia simplificada:

[
V_{OUT}
\approx
0.018
\left(
P_{IN,dBm}+100
\right)
]

Ejemplo:

[
P_{IN}=-40\ dBm
]

produce aproximadamente:

[
V_{OUT}
\approx1.08\ V
]

El modelo sirve para:

* estudiar envolvente;
* niveles;
* pulsos;
* LPF posterior;
* comparador.

No debe utilizarse para:

* adaptación RF precisa;
* S-parameters;
* PCB;
* parasíticos;
* ruido RF preciso.

---

# 19. Salida del AD8313

Después del AD8313 se utiliza:

```text
LPF
 ↓
MCP6566
```

El AD8313 convierte la amplitud RF en una tensión de banda base.

Conceptualmente:

```text
Entrada RF:

///////       ///////
1090 MHz      1090 MHz


AD8313:

    ┌─────┐
____│     │________
    envolvente


MCP6566:

    ┌─────┐
____│     │________
      0/1
```

---

# 20. LPF posterior al AD8313

Este filtro **no es un filtro de 1090 MHz**.

Trabaja sobre la banda base / envolvente de los pulsos.

Como punto inicial se está considerando:

[
f_c\approx3\text{ a }5\ MHz
]

Un ejemplo RC simple:

[
R=1,k\Omega
]

[
C=47,pF
]

produce:

[
f_c
===

\frac{1}{2\pi RC}
]

[
f_c\approx3.39\ MHz
]

Esto todavía debe optimizarse para preservar correctamente los pulsos ADS-B.

No conviene elegir una frecuencia excesivamente baja porque se redondearían los flancos y se distorsionarían los tiempos de los pulsos.

Para esta etapa puede ser interesante estudiar:

```text
Butterworth
Bessel
```

Bessel puede resultar especialmente atractivo si se prioriza preservar la forma temporal y el retardo de grupo.

---

# 21. Comparador MCP6566

Después del LPF se utiliza:

```text
MCP6566
```

Su función es convertir la señal analógica demodulada en una señal digital.

Conceptualmente:

```text
                   ┌──────── HIGH
Vin > VTH ─────────┤
                   └──────── LOW
```

El umbral:

[
V_{TH}
]

no debería fijarse necesariamente en:

[
V_{CC}/2
]

porque la salida del AD8313 representa potencia RF.

Se busca que el umbral pueda relacionarse con una potencia mínima detectable.

Debido a la transferencia aproximadamente logarítmica:

[
\Delta V
\approx
18\ mV/dB
]

por lo que modificar el umbral algunos cientos de milivoltios equivale a cambiar significativamente el nivel RF detectado.

Es deseable considerar un umbral ajustable mediante:

```text
divisor resistivo
DAC
PWM filtrado
```

El MCP6566 posee salida open-drain, por lo que requiere un:

```text
pull-up
```

hacia la tensión lógica del MCU.

Valores preliminares posibles:

```text
2.2 kΩ – 4.7 kΩ
```

pero deben verificarse según velocidad de flanco y consumo.

---

# 22. Cadena completa de señales

## RF

```text
ADS-B aeronave
      │
      ▼
1090 MHz
      │
      ▼
Patch
      │
      ▼
BLB01
      │
      ▼
SAW
      │
      ▼
BLB01
      │
      ▼
SAW
      │
      ▼
BLB01 opcional
      │
      ▼
Adaptación
```

## Detección

```text
RF amplificada y filtrada
      │
      ▼
AD8313
      │
      ▼
Envolvente analógica
```

## Banda base

```text
AD8313 VOUT
      │
      ▼
LPF ~MHz
      │
      ▼
MCP6566
      │
      ▼
Pulso digital
```

## Procesamiento

```text
Pulso digital
      │
      ▼
MCU / FPGA
      │
      ▼
detección preámbulo
      │
      ▼
decodificación PPM
      │
      ▼
mensaje ADS-B
```

---

# 23. Puntos que todavía deben cerrarse

Los siguientes parámetros permanecen como decisiones de diseño o `TBC`:

### Link budget

```text
Altitud orbital definitiva
Ganancia real de la patch
Patrón de radiación
Pérdidas de polarización
Pérdidas de orientación
Cobertura mínima requerida
Potencia mínima real en antena
```

### Amplificación

```text
Cantidad definitiva de BLB01
Ganancia total necesaria
Necesidad de atenuador o bypass
Margen frente a compresión
Figura de ruido total
Estabilidad con >50 dB de ganancia
```

### SAW

```text
Componente SAW comercial definitivo
Ancho de banda
Pérdida de inserción
Rechazo a 1030 MHz
Rechazo fuera de banda
Return loss
S-parameters
Modelo BVD/mBVD
```

### AD8313

```text
Matching definitivo
Nivel RF objetivo
Rango dinámico realmente utilizado
Carga de VOUT
```

### LPF

```text
Orden
Aproximación
Frecuencia de corte
Butterworth vs Bessel
Respuesta a pulsos ADS-B
```

### MCP6566

```text
VTH
Histéresis
Pull-up
Tensión de alimentación
Retardo de propagación
Compatibilidad temporal con ADS-B
```

---

# 24. Filosofía de simulación

No se busca representar todo el receptor mediante un único tipo de modelo.

Se propone:

```text
Patch
→ modelo S-parameter / EM

BLB01
→ modelo S-parameter o fabricante

SAW
→ .s2p para modelo real
→ BVD/mBVD para modelo circuital equivalente

AD8313
→ modelo comportamental

LPF
→ componentes RLC reales

MCP6566
→ modelo SPICE del fabricante si está disponible
```

Esto permite mantener un equilibrio entre:

* fidelidad;
* capacidad de cálculo;
* explicación matemática;
* velocidad de simulación.

---

# 25. Objetivo inmediato del diseño

La cadena que actualmente debe estudiarse es aproximadamente:

```text
               RF FRONT-END

Patch 1090 MHz
      │
      ▼
BLB01
      │
      ▼
SAW #1
      │
      ▼
BLB01
      │
      ▼
SAW #2
      │
      ▼
BLB01 opcional
      │
      ▼
Matching / adaptación
      │
      ▼

               DEMODULADOR

AD8313
      │
      ▼
LPF
      │
      ▼
MCP6566
      │
      ▼
Salida digital ADS-B
```

El análisis debe permitir determinar cuantitativamente:

[
P_{RX}
\rightarrow
G_{RF}
\rightarrow
P_{AD8313}
\rightarrow
V_{AD8313}
\rightarrow
V_{LPF}
\rightarrow
V_{COMP}
]

para diferentes niveles de potencia recibida.

También interesa comparar matemáticamente el filtro objetivo con el SAW real mediante:

[
H_{ideal}(f)
]

[
H_{BVD}(f)
]

[
S_{21,SAW}(f)
]

---

# 26. Consideraciones importantes

1. `-40 dBm` no debe interpretarse necesariamente como una condición rígida de entrada al AD8313. Es un objetivo nominal.

2. La ganancia debe dimensionarse en función del rango dinámico completo y no de un único punto de potencia.

3. La primera etapa de amplificación domina la figura de ruido.

4. La pérdida antes del primer LNA debe minimizarse.

5. La patch aporta cierta selectividad pero no reemplaza un SAW.

6. Los SAW trabajan sobre RF a 1090 MHz.

7. El LPF posterior al AD8313 trabaja en banda base.

8. Un SAW no se sintetiza directamente como un Butterworth LC convencional.

9. Butterworth/Chebyshev pueden utilizarse para definir una respuesta objetivo.

10. BVD/mBVD puede utilizarse como modelo eléctrico equivalente de los resonadores SAW.

11. El `.s2p` del SAW comercial debe considerarse la referencia principal para simulación RF realista.

12. A 1090 MHz los parásitos de PCB, encapsulados, componentes y líneas de transmisión son relevantes.

13. Una cadena con varias etapas de aproximadamente 18 dB requiere especial cuidado con aislamiento y estabilidad para evitar realimentación y oscilaciones.

14. El diseño debe verificarse tanto en frecuencia como en dominio temporal debido a la naturaleza pulsada de ADS-B.
