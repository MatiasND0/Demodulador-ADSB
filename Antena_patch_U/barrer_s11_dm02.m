% Direct S11 sweep of dm_02 using the saved Antenna Toolbox pcbStack.
folder = fileparts(mfilename('fullpath'));
model = load(fullfile(folder,'dm02_pcbStack.mat'),'dm02');
frequencyMHz = unique([800:20:1200, 930, 1090]).';
mesh(model.dm02,'MaxEdgeLength',4e-3);
fprintf('Solving %d frequency points on a 4 mm maximum-edge mesh.\n',numel(frequencyMHz));
s11_dm02_sweep = sparameters(model.dm02,frequencyMHz*1e6,50);
gamma = squeeze(s11_dm02_sweep.Parameters);
s11Db = 20*log10(abs(gamma));
results = table(frequencyMHz,s11Db,real(gamma),imag(gamma), ...
    'VariableNames',{'Frequency_MHz','S11_dB','S11_real','S11_imag'});
disp(results);
writetable(results,fullfile(folder,'dm02_S11_800_1200.csv'));
rfwrite(s11_dm02_sweep,fullfile(folder,'dm02_S11_800_1200.s1p'));
f = figure('Name','dm_02 S11 sweep (800-1200 MHz)','NumberTitle','off','Color','w');
lineHandle = rfplot(s11_dm02_sweep);
set(lineHandle,'Marker','o','MarkerSize',4);
hold on;
yline(-10,'--','Objetivo -10 dB');
xline(.930,':','930 MHz');
xline(1.090,':','1090 MHz');
xlabel('Frecuencia (GHz)');
xlim([.8 1.2]);
title('S_{11} de dm\_02 | 50 \Omega | malla 4 mm');
savefig(f,fullfile(folder,'dm02_S11_800_1200.fig'));
exportgraphics(f,fullfile(folder,'dm02_S11_800_1200.png'),'Resolution',160);
fprintf('TC4_SWEEP_READY\n');
