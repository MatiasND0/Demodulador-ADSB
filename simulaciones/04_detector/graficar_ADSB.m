% Visualización de la entrada de Detector_9dB.asc. MATLAB sin toolboxes.
% El archivo de señales debe estar en la misma carpeta que este script.
ventana_us = [3 16];  % Cambiar, por ejemplo, a [12 20] para ver ocho bits.
carpeta = fileparts(mfilename('fullpath'));
fuentes = fileread(fullfile(carpeta, 'Trama_9dB.inc'));
[tI, I] = leerPWL(fuentes, 'Vvi');
[tQ, Q] = leerPWL(fuentes, 'Vvq');
[tRef, referencia] = leerPWL(fuentes, 'Vref');
assert(isequal(tI,tQ), 'Las componentes I y Q tienen tiempos diferentes.');
t_us = tI;
envolvente = hypot(I,Q);
% LTspice mantiene el último nivel hasta el final del transitorio.
tRef = [tRef; 128];
referencia = [referencia; referencia(end)];

verde = [0 0.40 0.45];
naranja = [0.85 0.31 0.08];
azul = [0.13 0.30 0.65];
morado = [0.55 0.20 0.60];
fig = figure('Color','w','Name','ADS-B | Entrada de LTspice', ...
    'NumberTitle','off','Position',[50 50 1180 820]);
panel = tiledlayout(fig,3,1,'TileSpacing','compact','Padding','compact');
title(panel,'ADS-B a 1090 MHz   |   Banda base equivalente   |   SNR de 9 dB');

completa = nexttile(panel);
plot(t_us,envolvente,'Color',verde);
xlim([0 128]); ylim([0 6]); grid on
xline(4,'--','Inicio','LabelOrientation','horizontal','LabelHorizontalAlignment','left');
xline(12,'--','Datos','LabelOrientation','horizontal');
title('Trama completa: 8 µs de preámbulo y 112 µs de datos');
ylabel('Amplitud normalizada'); xlabel('Tiempo (µs)');

detalle = nexttile(panel);
yyaxis left
curva = plot(t_us,envolvente,'Color',verde,'LineWidth',1.15);
ylabel('Amplitud normalizada'); ylim([0 5.5]);
yyaxis right
ideal = plot(tRef,referencia,'Color',naranja,'LineWidth',1.4);
ylabel('Referencia (V)'); ylim([0 5.5]); yticks([0 3.3]);
detalle.YAxis(1).Color = verde;
detalle.YAxis(2).Color = naranja;
title('Envolvente y pulsos de referencia'); grid on
legend([curva ideal],{'Envolvente con ruido','PPM ideal'}, ...
    'Location','northwest','Orientation','horizontal');

componentes = nexttile(panel);
plot(t_us,I,'Color',azul,'LineWidth',1);
hold on
plot(t_us,Q,'Color',morado,'LineWidth',1);
title('Componentes de la señal a la entrada del detector');
ylabel('Amplitud normalizada'); xlabel('Tiempo (µs)'); grid on
legend('I (en fase)','Q (en cuadratura)','Location','northwest','Orientation','horizontal');
linkaxes([detalle componentes],'x');
xlim(componentes,ventana_us);

function [tiempo_us,valor] = leerPWL(texto,nombre)
    patron = ['(?m)^' nombre '\s+\S+\s+0\s+PWL\(([^)]*)\)'];
    bloque = regexp(texto,patron,'tokens','once');
    assert(~isempty(bloque),'Falta la fuente %s.',nombre);
    % En esta trama los tiempos están en ns y las líneas continúan con +.
    datos = regexprep(bloque{1},'(?m)^\+\s*','');
    pares = sscanf(strrep(datos,'n',''),'%f',[2 Inf]);
    tiempo_us = pares(1,:).' / 1000;
    valor = pares(2,:).';
    assert(all(diff(tiempo_us)>0),'Tiempos inválidos en %s.',nombre);
end
