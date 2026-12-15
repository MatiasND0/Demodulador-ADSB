---
title: "Sintonía y adaptación de la antena dm_02"
lang: es
header-includes:
  - |
    <style>
    body{max-width:52rem;margin:auto;padding:2rem;color:#192f42;line-height:1.6;font:18px/1.6 Georgia,serif}
    h1,h2,h3,figcaption,nav,table{font-family:Calibri,Arial,sans-serif}
    h2,h3{line-height:1.2;color:#154c60;break-after:avoid}
    nav{background:#eff5f6;padding:1rem;font-size:16px}
    table{width:100%;font-size:16px;border-collapse:collapse}
    td,th{padding:.32rem;border-bottom:1px solid #ccd6de}
    th{background:#edf3f5}
    figure,table,math{break-inside:avoid}
    figure{margin:1.4em auto;text-align:center}
    figcaption{font-size:16px;color:#385361}
    math[display=block]{overflow-x:auto;padding:.65rem 0}
    img,svg{max-width:100%}
    @media print{body{font-size:11pt;padding:0}nav{break-after:page}table{font-size:10pt}figure{max-width:85%}}
    </style>
---

## Introducción

Se busca determinar qué dimensiones de la antena permiten ajustar las frecuencias de trabajo y qué parámetros controlan la transferencia de potencia desde un puerto de 50 Ω. Se exige $|S_{11}|^2\le0.1$ simultáneamente en 930 y 1090 MHz. Primero se resuelve el problema de puerto, luego se estudia la cavidad rectangular y finalmente se comprueba un equivalente circuital con muestras independientes del barrido.

<figure>
<svg viewBox="0 0 720 345" width="100%" role="img" aria-label="Vista superior del parche y ampliación de la ranura U, en milímetros">
<rect x="25" y="15" width="288" height="288" fill="#eef4f2" stroke="#264c52"/>
<rect x="55" y="62.7" width="228" height="192.6" fill="#e0b576" stroke="#704324"/>
<path d="M157 72.75V87H181V72.75" fill="none" stroke="white" stroke-width="4.5"/>
<path d="M169 20V296 M30 159H305" stroke="#455366" stroke-dasharray="4 4"/>
<circle cx="226" cy="213" r="4" fill="#982d18"/>
<g font-size="15" text-anchor="middle" fill="#183753">
<text x="169" y="49">76 mm</text><text x="169" y="327">Placa de 96 × 96 mm</text>
<text x="208" y="238">Sonda (19, −18)</text><text x="292" y="151">x</text><text x="181" y="30">y</text>
<text x="40" y="160" transform="rotate(-90 40 160)">64,2 mm</text>
<text x="533" y="38">Detalle de la U en mm</text>
<rect x="373" y="65" width="320" height="212" fill="#e0b576"/>
<path d="M453 147V227H613V147" stroke="white" stroke-width="30" fill="none"/>
<path d="M453 147V227H613V147" stroke="#183753" stroke-dasharray="4 3" fill="none"/>
<text x="533" y="117">8 entre ejes</text><text x="533" y="187">4 de alto</text>
<text x="534" y="263">y = 24</text><text x="533" y="309">Ancho de corte 1,5 mm</text>
</g></svg>
<figcaption>Figura 1. Geometría de dm_02. El origen coincide con el centro de la placa. El detalle usa otra escala.</figcaption>
</figure>

## 1. Condiciones de adaptación del puerto

El puerto de 50 Ω excita un parche PEC de $a=76$ mm en $x$ y $b=64.2$ mm en $y$, centrado sobre FR4 de $96\times96$ mm, $h=1.6$ mm, $\epsilon_r=4.4$, $\tan\delta=0.02$. El plano inferior es masa. La sonda de MATLAB mide 1 mm de diámetro y está en $(19,-18)$ mm. La U abre hacia $+y$, con línea central inferior en $y=24$ mm, brazos de 4 mm, separación entre ejes de 8 mm y corte de 1.5 mm. Se usa la convención $e^{j\omega t}$.

Por superposición de ondas incidentes y reflejadas, $V=V^++V^-$ e $I=(V^+-V^-)/Z_0$. Dividiendo por $V^+$ y despejando con $Z=V/I=R+jX$,

$$
Z=Z_0\frac{1+\Gamma}{1-\Gamma},\quad
S_{11}=\Gamma=\frac{Z-Z_0}{Z+Z_0},\quad
F=|\Gamma|^2=\frac{(R-Z_0)^2+X^2}{(R+Z_0)^2+X^2}.
$$

La potencia aceptada es $P_i(1-F)$ por balance en la línea. Incluye pérdidas y radiación. La condición $10\log_{10}F\le-10$ implica $F\le q=0.1$. Multiplicando por el denominador positivo, agrupando y completando cuadrados,

$$
(1-q)(R^2+X^2+Z_0^2)-2(1+q)RZ_0\le0,
$$
$$
\left(R-Z_0\frac{1+q}{1-q}\right)^2+X^2
\le \frac{4qZ_0^2}{(1-q)^2}.
$$

El círculo admisible tiene centro $61.11+j0$ Ω y radio 35.14 Ω. Con $X=0$ admite $25.97\le R\le96.25$ Ω. Para MATLAB con malla de 4 mm, a 930 MHz $Z=5.46-j3.66$ Ω y a 1090 MHz $Z=17.35-j14.53$ Ω. Aun cancelando exactamente $X$ en serie se obtendrían aproximadamente −1.91 y −6.29 dB. Hay que modificar también la resistencia vista en el puerto.

## 2. Origen de las dos escalas de frecuencia

En una región homogénea sin fuentes, $\nabla\times E=-j\omega\mu H$ y $\nabla\times H=j\omega\epsilon E$. Al tomar otro rotor y usar $\nabla\cdot E=0$ resulta $\nabla^2E+\omega^2\mu\epsilon E=0$. En un parche delgado, el modelo de cavidad aproxima $E$ por su componente vertical, prácticamente uniforme en altura. Las placas PEC anulan el campo eléctrico tangencial. Al aproximar los bordes abiertos por paredes magnéticas, $H_t=0$ implica $\partial_n E_z=0$ en el contorno lateral.

En coordenadas $u=x+a/2$, $v=y+b/2$, escribir $E_z=U(u)V(v)$ da $U''/U+V''/V=-k^2$. Cada cociente depende de una sola variable y por ello es constante. De $U''+k_x^2U=0$ y $U'(0)=0$ queda $U=A\cos k_xu$. De $U'(a)=0$ se deduce $k_xa=m\pi$. Análogamente $k_yb=n\pi$. Así,

$$
E_{mn}=E_0\cos(m\pi u/a)\cos(n\pi v/b),\qquad
f_{mn}=\frac{c}{2\sqrt{\epsilon_r}}\sqrt{(m/a)^2+(n/b)^2}.
$$

Se excluye el modo estático. Las dos longitudes distintas permiten dos familias ortogonales incluso sin U. Para estimar el efecto de los bordes usamos el modelo empírico de línea de transmisión del capítulo 14 de Balanis. Para cada eje se toma $L$ longitudinal, $W$ transversal, $r=W/h$,

$$
e=\frac{\epsilon_r+1}{2}+\frac{\epsilon_r-1}{2}(1+12/r)^{-1/2},
\quad d=0.412h\frac{(e+0.3)(r+0.264)}{(e-0.258)(r+0.8)},
\quad f=\frac{c}{2(L+2d)\sqrt e}.
$$

La longitud $L+2d$ proviene de prolongar ambos extremos para incluir el campo de borde. Los coeficientes son ajustes empíricos. Con $c=299792458$ m/s,

|Eje|L (mm)|W (mm)|e|d (mm)|f (MHz)|pendiente longitudinal (MHz/mm)|
|---|---:|---:|---:|---:|---:|---:|
|x|76|64.2|4.1915|0.7429|944.89|−12.19|
|y|64.2|76|4.2189|0.7437|1110.98|−16.91|

Son estimaciones del rectángulo intacto. Identificar los modos reales requiere inspeccionar corrientes y seguirlas al variar la geometría.

## 3. Sensibilidad dimensional y del sustrato

Tomando logaritmos y diferenciando con $D=L+2d$,

$$
\frac{df}{f}=-\frac{dL+2\,\mathrm d d}{D}-\frac{\mathrm d e}{2e},
\quad \mathrm dr=\frac{\mathrm dW}{h}-r\frac{\mathrm dh}{h}.
$$

Para evitar ambigüedad, $\mathrm d d$ representa el diferencial de la extensión de borde. Sea $t=(1+12/r)^{-1/2}$. Por regla de la cadena,

$$
\mathrm d e=\frac{1+t}{2}\mathrm d\epsilon_r+
\frac{3(\epsilon_r-1)t^3}{r^2}\mathrm dr,
$$
$$
\frac{\mathrm d d}{d}=\frac{\mathrm dh}{h}+
\left(\frac1{e+0.3}-\frac1{e-0.258}\right)\mathrm d e+
\left(\frac1{r+0.264}-\frac1{r+0.8}\right)\mathrm dr.
$$

Fijando $W,h,\epsilon_r$ resulta $\partial_L f=-f/D$, usada en la tabla. Aumentar $a$ también cambia el ancho transversal del modo $y$. La matriz de sensibilidades tiene términos cruzados. Un aumento de 1 % en $e$ con $D$ fijo baja aproximadamente 0.5 % la frecuencia. Al variar $h$ compiten la extensión y el confinamiento dieléctrico. Para un escalado uniforme por $\alpha$ de todas las longitudes en medios sin dispersión, $\nabla$ se divide por $\alpha$ y Maxwell exige $f'=f/\alpha$. Trasladar 900 a 930 exigiría $\alpha=0.96774$ y 1080 a 1090 exigiría $0.99083$. Estos ejemplos usan muestras del barrido, con incertidumbre en la posición de ambos mínimos.

### 3.1 Cálculo completo de la matriz de sensibilidad

Para evitar confundir un cambio longitudinal con uno transversal, llamemos $\ell=d$ a la prolongación de **un** borde. Dados $p\in\{L,W,h,\epsilon_r\}$ y $r=W/h$, se necesitan cuatro derivadas. Con $\delta_{pq}=1$ si $p=q$ y cero en otro caso, definimos

$$
r_p=\frac{\delta_{pW}-r\delta_{ph}}{h},\quad
e_p=\frac{1+t}{2}\delta_{p\epsilon_r}+
\frac{3(\epsilon_r-1)t^3}{r^2}r_p.
$$

Al agrupar las diferencias de recíprocos de la expresión anterior se obtiene

$$
\ell_p=\ell\left[\frac{\delta_{ph}}h-
\frac{0.558e_p}{(e+0.3)(e-0.258)}
+\frac{0.536r_p}{(r+0.264)(r+0.8)}\right].
$$

Luego se deriva $f=(c/2)D^{-1}e^{-1/2}$ por la regla del producto,

$$
f_p=-\frac{cD_p}{2D^2\sqrt e}-\frac{ce_p}{4De^{3/2}}
=-f\left(\frac{\delta_{pL}+2\ell_p}{D}+\frac{e_p}{2e}\right).
$$

En el primer modo, para $p=L$, los dos términos $e_p$ y $\ell_p$ se anulan. Queda $-944.893/(76+2\cdot0.74285)=-12.194$ MHz/mm. Para $p=W$, en cambio, $r_p=1/1.6$ y deben conservarse los dos términos. Intercambiando $L,W$ al pasar al segundo modo y manteniendo el orden físico de columnas se obtiene

$$
\begin{bmatrix}\Delta f_x\\\Delta f_y\end{bmatrix}
\simeq
\begin{bmatrix}
-12.194&-0.304&0.857&-105.266\\
-0.267&-16.913&-3.020&-123.912
\end{bmatrix}
\begin{bmatrix}\Delta a\\\Delta b\\\Delta h\\\Delta\epsilon_r\end{bmatrix}.
$$

Las tres primeras columnas se expresan en MHz/mm y la cuarta en MHz por unidad de permitividad relativa. El error de linealización es de segundo orden para perturbaciones pequeñas. Dentro de este modelo, aumentar $h$ en 0.1 mm desplaza los modos en sentidos opuestos, aproximadamente +0.086 y −0.302 MHz. Aumentar $\epsilon_r$ en 0.1 produce −10.53 y −12.39 MHz. Estas derivadas corresponden al rectángulo de referencia.

### 3.2 Problema inverso y tolerancias

Fijados el sustrato y su espesor, llamemos $A$ al bloque de las dos primeras columnas. Multiplicando la primera ecuación por $A_{22}$ y la segunda por $A_{12}$ y restando, se elimina $\Delta b$. Eliminando luego $\Delta a$ en forma análoga,

$$
\Delta a=\frac{A_{22}\Delta f_x-A_{12}\Delta f_y}{\det A},
\qquad
\Delta b=\frac{A_{11}\Delta f_y-A_{21}\Delta f_x}{\det A}.
$$

Para trasladar **las predicciones del rectángulo** de 944.89 y 1110.98 MHz a 930 y 1090 MHz se pide $(-14.89,-20.98)$ MHz. Con $\det A\simeq206.16$ se obtiene aproximadamente $(+1.19,+1.22)$ mm. Aplicar esa corrección al parche ranurado sería injustificado. Los mínimos muestreados del modelo de 4 mm están por debajo de las frecuencias objetivo y la predicción rectangular está por encima.

Para tolerancias acotadas $|\Delta p_j|\le t_j$, la desigualdad triangular da $|\Delta f_i|\lesssim\sum_j|A_{ij}|t_j$ usando ahora la matriz completa. Por ejemplo, si ambas dimensiones tienen tolerancia de 0.1 mm y se fija el sustrato, las cotas de primer orden son 1.25 y 1.72 MHz. Si las variaciones son aleatorias, al centrar el vector y multiplicar por su traspuesto, $\Sigma_f\simeq A\Sigma_p A^T$. Las tolerancias del ejemplo son ilustrativas.

## 4. Alimentación, pérdidas y síntesis de la impedancia

Por reciprocidad, la excitación de un modo por una corriente impresa es proporcional a $\int J_f\cdot E_{mn}\,dV$. Para una sonda vertical delgada se aproxima por $IhE_{mn}(u_f,v_f)$. La tensión inducida en esa misma sonda aporta un segundo factor modal. En una expansión de modos independientes, cada término de impedancia contiene por ello el cuadrado del factor espacial. Usando un transformador ideal de relación $n_i$ para representar ese acoplamiento, $V_p=n_iV_i$, $I_i=n_i I_p$, por tanto $Z_p=n_i^2 Z_i$. Una aproximación local de dos modos es

$$
Z_{\mathrm{in}}=R_s+j\omega L_s+\sum_i\frac{n_i^2}{G_i+j(\omega C_i-1/(\omega L_i))}.
$$

La suma de admitancias en cada denominador se deduce de Kirchhoff para ramas R, L y C en paralelo. $L_s$ representa la sonda, $G_i$ incluye radiación y disipación. En el rectángulo ideal $n_x^2\propto\sin^2(\pi x_f/a)$ y $n_y^2\propto\sin^2(\pi y_f/b)$. En dm_02 los factores son 0.500 y aproximadamente 0.594. Derivando el primero se obtiene $(\pi/a)\sin(2\pi x_f/a)$, igual a 0.0413 por mm. Esto explica cómo un cambio de alimentación altera el peso relativo de los modos. Una sonda de diámetro finito promedia el campo y modifica su inductancia. La masa finita modifica las corrientes de retorno y la radiación de bordes.

Anulando la susceptancia $B_i$ se obtiene $\omega_i=1/\sqrt{L_i C_i}$. Con $s$ complejo, $Z_i(s)=sL_i/(1+sL_iG_i+s^2L_iC_i)$. Los polos son

$$
s_\pm=-\frac{G_i}{2C_i}\pm\sqrt{\left(\frac{G_i}{2C_i}\right)^2-\frac1{L_iC_i}}.
$$

Para corriente fija la potencia en $G_i$ cae a la mitad cuando $B_i^2=G_i^2$. Resolviendo $C_i\omega^2\mp G_i\omega-1/L_i=0$ y restando las raíces positivas resulta $\Delta\omega=G_i/C_i$ y $Q_i=\omega_i C_i/G_i$. Esta banda de media potencia difiere en general de la banda de adaptación del puerto. Por aditividad de potencias y $Q=\omega U/P$,

$$
Q^{-1}=Q_{\mathrm{rad}}^{-1}+Q_{\mathrm{diel}}^{-1}+Q_{\mathrm{cond}}^{-1},\qquad
\eta_{\mathrm{rad}}=\frac{G_{\mathrm{rad}}}{G_{\mathrm{rad}}+G_{\mathrm{diel}}+G_{\mathrm{cond}}}.
$$

Con fasores pico, $P_d=\frac{\omega}{2}\int\epsilon'\tan\delta |E|^2dV$. En resonancia $U\simeq 2U_e=\frac12\int\epsilon'|E|^2dV$ para medios débilmente dispersivos. Si la fracción de energía eléctrica en el FR4 es $p$, $Q_d^{-1}\simeq p\tan\delta$. La conductividad equivalente fija de openEMS da $\tan\delta(f)=0.02(1\,{\mathrm{GHz}}/f)$, mientras el modelo de MATLAB usa 0.02 constante. La alimentación y la discretización también difieren.

### 4.1 Deducción de la función de reflexión de una rama

<figure>
<svg viewBox="0 0 640 205" width="100%" role="img" aria-label="Rama RLC en paralelo alimentada por una corriente de puerto">
<g fill="none" stroke="#183753" stroke-width="2.5">
<path d="M65 38H548V89 M65 166H548V111 M207 38V60l-11 7 22 14-22 14 22 14-22 14 11 7V166 M376 38V61c-34 0-34 20 0 20c-34 0-34 20 0 20c-34 0-34 20 0 20c-34 0-34 20 0 20V166 M519 89H577 M519 111H577 M104 30l16 8-16 8"/>
<circle cx="60" cy="38" r="5"/><circle cx="60" cy="166" r="5"/></g>
<g font-size="18" fill="#183753"><text x="93" y="23">I</text><text x="30" y="48">+</text><text x="28" y="108">V</text><text x="30" y="171">−</text><text x="235" y="104">R = 1/G</text><text x="392" y="104">L</text><text x="585" y="106">C</text><text x="156" y="192">Iᵣ</text><text x="324" y="192">Iₗ</text><text x="490" y="192">I꜀</text></g>
</svg>
<figcaption>Figura 2. Rama modal referida al puerto. Las tres corrientes se toman desde el nodo superior al inferior.</figcaption>
</figure>

Partimos de una rama aislada con parámetros ya referidos al puerto y condiciones iniciales nulas. Por la ley de corrientes y las relaciones constitutivas,

$$
I=I_R+I_L+I_C,\quad I_R=GV,\quad V=sLI_L,\quad I_C=sCV.
$$

Reemplazando y multiplicando por $sL$,

$$
sLI=(sLG+1+s^2LC)V,\qquad
Z(s)=\frac{V}{I}=\frac{sL}{s^2LC+sLG+1}.
$$

Para obtener la función observable desde la línea, se sustituye en $(Z-Z_0)/(Z+Z_0)$ y se divide numerador y denominador por $Z_0LC$. Definiendo $G_0=1/Z_0$ y $\omega_0^2=1/(LC)$,

$$
\Gamma(s)=-\frac{s^2+s(G-G_0)/C+\omega_0^2}
{s^2+s(G+G_0)/C+\omega_0^2}.
$$

Esta expresión distingue los polos propios de $Z$ de los polos cargados de $\Gamma$. Los últimos son las raíces del denominador con amortiguamiento $(G+G_0)/(2C)$. Los ceros se obtienen sustituyendo la suma por la diferencia. Para $G=G_0$ los ceros son $\pm j\omega_0$. Además $\Gamma(0)=-1$ y $\Gamma(\infty)=-1$, coherentes con los cortocircuitos que presentan sucesivamente el inductor y el capacitor en esos límites.

### 4.2 Ancho de banda para una especificación de retorno

Con $Y=G+jB$ y $B=\omega C-1/(\omega L)$,

$$
|\Gamma|^2=\frac{(G-G_0)^2+B^2}{(G+G_0)^2+B^2}.
$$

Su derivada respecto de $B^2$ es $4GG_0/[(G+G_0)^2+B^2]^2>0$ para conductancias positivas constantes. Por ello en esta rama se alcanza el mínimo en $B=0$. Exigir $|\Gamma|^2\le q$ equivale a

$$
(1-q)B^2\le q(G+G_0)^2-(G-G_0)^2.
$$

Si el miembro derecho es negativo no existe banda admisible. Si es positivo, sea $B_m$ la raíz del cociente entre ese miembro y $1-q$. Dado que $dB/d\omega=C+1/(\omega^2L)>0$, los bordes corresponden respectivamente a $-B_m$ y $+B_m$. Multiplicando por $\omega$ y tomando las raíces positivas,

$$
\omega_{1,2}=\frac{\sqrt{B_m^2+4C/L}\mp B_m}{2C},\qquad
\omega_1\omega_2=\omega_0^2,\quad \omega_2-\omega_1=B_m/C.
$$

En adaptación exacta, $G=G_0$, $q=0.1$, queda $B_m=2G/3$. El ancho fraccional es $2/(3Q_i)$ para $Q_i=\omega_0 C/G$. La deducción requiere una rama aislada y ausencia de reactancia serie adicional.

## 5. Ranura y acoplamiento

La U elimina $1.5(8+2\cdot4+1.5)=26.25$ mm². Su borde superior queda a $32.1-28.75=3.35$ mm del borde del parche. Al retirar metal se elimina la condición PEC local. Se redistribuyen la corriente superficial $J_s=\hat n\times H$ y la carga, vinculadas por $\nabla_s\cdot J_s=-j\omega\rho_s$ en zonas sin inyección. La trayectoria de corriente modifica la energía magnética, y el campo entre labios modifica la eléctrica. De $U_m=L|I|^2/4$, $U_e=C|V|^2/4$ y la resonancia LC se sigue

$$
\frac{\partial_p f_i}{f_i}=-\frac12\left(\frac{\partial_p L_i}{L_i}+\frac{\partial_p C_i}{C_i}\right).
$$

Para $p$ igual a ancho, altura, abertura o posición de la ranura, el signo exige conocer ambos cambios. Una mayor longitud de brazos puede desviar corrientes intensas o quedar en una zona casi inactiva. La abertura cambia la capacidad entre labios y el área conductora. Desplazar la U cambia la superposición con cada campo. Para estimar una capacidad cuasiestática entre labios a tensión fija se requiere resolver el campo, pues $C=\int\epsilon'|E|^2\,dV/|V|^2$ incluye el aporte de todo el espacio circundante.

Para dos osciladores conservativos normalizados, la energía potencial cuadrática tiene matriz simétrica $K$ con diagonal $A=\omega_1^2,B=\omega_2^2$ y término mutuo $k$. De $\ddot q+Kq=0$ resulta $(A-\lambda)(B-\lambda)-k^2=0$ con $\lambda=\omega^2$. Por fórmula cuadrática,

$$
\lambda_\pm=\frac{A+B}{2}\pm\sqrt{\frac{(A-B)^2}{4}+k^2},\qquad
\partial_p\lambda_\pm=\frac{A'+B'}2\pm
\frac{(A-B)(A'-B')/4+kk'}{\sqrt{(A-B)^2/4+k^2}}.
$$

Aquí las primas indican derivadas respecto de $p$ y se excluye degeneración exacta. A diagonal fija crece la separación con $|k|$. En una estructura simétrica en $x$, los modos pares e impares no se acoplan por una perturbación par, pues el integrando es impar. La sonda desplazada rompe esa simetría. Dos mínimos por sí solos no identifican un modo de ranura. Para contrastarlo se debe comparar la misma placa con y sin corte, manteniendo puerto y malla equivalentes.

## 6. Criterio exacto de sintonía y cálculo de sensibilidades

Sea $D_z=(R+Z_0)^2+X^2$. Como $F=1-4Z_0R/D_z$, por derivación respecto de cualquier variable $p$,

$$
F_p=\frac{4Z_0}{D_z^2}[(R^2-X^2-Z_0^2)R_p+2RXX_p].
$$

Un mínimo interior regular satisface $F_f=0$, $F_{ff}>0$. Si $X=0$ queda $(R^2-Z_0^2)R_f=0$. Así un cruce de reactancia por cero puede diferir del mínimo. Derivando implícitamente $F_f(f_*(p),p)=0$ se obtiene

$$
\frac{df_*}{dp}=-\frac{F_{fp}}{F_{ff}},\qquad
\frac{dF(f_*,p)}{dp}=F_p.
$$

Para un cruce simple $X(f_r,p)=0$ se obtiene en cambio $df_r/dp=-X_p/X_f$. Las fórmulas fallan al fusionarse extremos o cambiar la rama elegida.

En el modelo discretizado de Maxwell, $M(p,f)i=b(p,f)$ y $Z=c^Ti+z_s$ para excitación normalizada. Derivando el sistema lineal,

$$
i_p=M^{-1}(b_p-M_pi),\qquad Z_p=c_p^Ti+c^Ti_p+z_{s,p}.
$$

Si solo se dispone de resultados de puerto, evaluar $Z(p\pm h_p)$ en la misma frecuencia. Al restar las expansiones de Taylor desaparecen los términos pares,

$$
\frac{Z(p+h_p)-Z(p-h_p)}{2h_p}=Z_p+\frac{h_p^2}{6}Z_{ppp}+O(h_p^4).
$$

Repetir con medio paso y refinar malla. Un error numérico acotado por $\eta$ en cada solución puede aportar hasta $\eta/h_p$ a la derivada. Antes de optimizar se requiere estabilidad de esas diferencias. Para dos frecuencias objetivo formar $r=(R_1-50,X_1,R_2-50,X_2)^T/50$ y $J_{ij}=\partial r_i/\partial p_j$ con parámetros escalados por sus tolerancias. Al minimizar $\|r+J\Delta p\|^2+\lambda\|\Delta p\|^2$, igualar el gradiente a cero da

$$
(J^TJ+\lambda I)\Delta p=-J^Tr.
$$

Para $\lambda>0$ la forma cuadrática es positiva definida. Un paso debe respetar límites geométricos y verificarse con una nueva simulación. Cuatro condiciones reales independientes requieren rango cuatro para corregir arbitrariamente el residual local. El objetivo de −10 dB admite toda la región del círculo.

## 7. Alcance de la evidencia

|Malla máxima MATLAB (mm)|930 MHz (dB)|1090 MHz (dB)|
|---:|---:|---:|
|8|−0.73|−0.75|
|6|−6.32|−5.54|
|4|−1.90|−5.70|
|3|−0.98|−1.37|

La diferencia 4 a 3 mm alcanza 4.33 dB en 1090 MHz. No hay convergencia demostrada. El barrido de 4 mm encontró −19.68 dB en 900 MHz y −10.95 dB en 1080 MHz. El muestreo de 20 MHz con dos puntos adicionales deja indeterminadas las frecuencias exactas de mínimo y los anchos de banda. Los resultados describen simulaciones, pendientes de validación por VNA.

![Figura 3. Barrido directo de MATLAB a 50 Ω con malla de 4 mm. Los círculos representan las frecuencias calculadas.](dm02_S11_800_1200.png)

### 7.1 Identificación de un circuito a partir de muestras complejas

El módulo por sí solo no permite recuperar la impedancia. Para $\Gamma=u+jv$, multiplicando numerador y denominador de $Z_0(1+\Gamma)/(1-\Gamma)$ por $1-u+jv$,

$$
R=Z_0\frac{1-u^2-v^2}{(1-u)^2+v^2},\qquad
X=Z_0\frac{2v}{(1-u)^2+v^2}.
$$

A 930 MHz se tiene $u=-0.795186$, $v=-0.118372$. El denominador vale aproximadamente 3.237 y se recupera $Z=5.463-j3.657$ Ω. Invirtiendo, $G=R/(R^2+X^2)$ y $B=-X/(R^2+X^2)$. La tabla se calculó con los datos complejos guardados antes del redondeo.

|MHz|R (Ω)|X (Ω)|G (mS)|B (mS)|
|---:|---:|---:|---:|---:|
|880|15.866|31.726|12.609|−25.214|
|900|42.397|−5.873|23.142|3.206|
|920|9.284|−8.046|61.513|53.308|
|930|5.463|−3.657|126.398|84.611|
|1060|29.885|23.328|20.792|−16.230|
|1080|30.639|−12.685|27.862|11.535|
|1090|17.347|−14.525|33.888|28.374|
|1100|10.275|−11.601|42.785|48.307|

Se plantea una prueba independiente para cada valle. Se reservan 900 y 1080 MHz como puntos de control y se usan solo los extremos de cada intervalo para identificar una rama. En cada extremo $i$ se cumple, por hipótesis, $\omega_i B_i=C\omega_i^2-1/L$. Restando ambas ecuaciones y despejando,

$$
C=\frac{\omega_bB_b-\omega_aB_a}{\omega_b^2-\omega_a^2},
\qquad L=\frac{1}{C\omega_a^2-\omega_aB_a}.
$$

Para la parte real, minimizar $E=(G-G_a)^2+(G-G_b)^2$ da $E'=4G-2(G_a+G_b)=0$ y $E''=4>0$. Por lo tanto $G=(G_a+G_b)/2$. Las frecuencias deben convertirse a rad/s y las admitancias a siemens. Para 880 y 920 MHz, por ejemplo,

$$
C=\frac{920(0.053308)-880(-0.025214)}
{2\pi\,10^6(920^2-880^2)}
\simeq157.46\,\mathrm{pF}.
$$

|Extremos (MHz)|C (pF)|L (nH)|G (mS)|$f_0$ del RLC (MHz)|
|---|---:|---:|---:|---:|
|880 y 920|157.46|0.2019|37.061|892.65|
|1060 y 1100|129.58|0.1708|31.789|1069.92|

### 7.2 Verificación en las muestras reservadas

Para cada frecuencia de control se calcula $B_c=2\pi f_cC-1/(2\pi f_cL)$ y se sustituye en la expresión de reflexión de la sección 4.2 con $G_0=20$ mS.

|Control|$B_c$ (mS)|RLC (dB)|MATLAB (dB)|Diferencia (dB)|
|---|---:|---:|---:|---:|
|900 MHz|14.480|−8.40|−19.68|+11.28|
|1080 MHz|16.335|−8.61|−10.95|+2.34|

En los dos puntos el circuito cambia la decisión de cumplimiento. La hipótesis de conductancia constante ya es incompatible con los extremos, especialmente entre 880 y 920 MHz. Los elementos extraídos son parámetros efectivos de esta prueba y no permiten atribuir una inductancia física a la ranura. Haría falta contrastar un modelo de dos modos con reactancia de alimentación y más muestras independientes para justificar esa interpretación.

## 8. Conclusiones

En la malla de 4 mm, para una resistencia fija $R>0$, la derivada de $F$ respecto de $X^2$ es $4RZ_0/[(R+Z_0)^2+X^2]^2>0$. El mejor resultado posible mediante una reactancia serie ideal ocurre en $X=0$. Ambas resistencias objetivo quedan por debajo del límite de 25.97 Ω. Por lo tanto ninguna reactancia serie aislada permite satisfacer la especificación en estos dos puntos.

La hipótesis de dos familias de modos se fundamenta en el problema de contorno rectangular. Para determinar cuánto desplaza cada modo la ranura se requieren simulaciones apareadas con y sin U, cálculo de corrientes y control de convergencia. La identificación del apartado 7 demuestra por qué extrapolar una rama RLC aislada conduce a una decisión equivocada incluso cerca de los mínimos observados.

## Fuentes y reproducción

- [Balanis, Antenna Theory, capítulo 14, sección 14.2](https://rf-opto.etti.tuiasi.ro/docs/files/Antenna%20Theory_Wiley_2nd%20-%20BALANIS_cap14.pdf). Cavidad, líneas y extensión de borde.
- [Borchardt y LaPointe, U-Slot Patch Principle and Design Methodology](https://arxiv.org/abs/1906.00252). Referencia de modos acoplados para una geometría clásica. La identificación modal de dm_02 queda abierta.
- [MathWorks, sparameters](https://www.mathworks.com/help/antenna/ref/cavity.sparameters.html). Cálculo de puerto y paralelismo.
- Datos locales en `results/dm_02/parameters.json`, `simulate.py`, `probar_dm02_matlab.m` y `dm02_S11_800_1200.csv`. La bibliografía de redes aportada orienta la exposición por ecuaciones de puerto, polos y síntesis. No se consultaron esas ediciones.


