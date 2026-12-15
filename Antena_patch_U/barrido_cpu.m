function [T,seconds] = barrido_cpu(workers,edgeMM,mhz)
% barrido_cpu(2,4,800:5:1200) | workers=0 para serie.
arguments
    workers (1,1) double {mustBeInteger,mustBeNonnegative} = 0
    edgeMM (1,1) double {mustBePositive,mustBeFinite} = 4
    mhz (1,:) double {mustBePositive,mustBeFinite} = 800:5:1200
end
folder = fileparts(mfilename('fullpath'));
load(fullfile(folder,'dm02_pcbStack.mat'),'dm02');
mhz = unique(mhz(:));
meshInfo = mesh(dm02,'MaxEdgeLength',edgeMM*1e-3);
if workers > 0
    pool = gcp('nocreate');
    if isempty(pool)
        pool = parpool('Processes',workers);
        cleanup = onCleanup(@() delete(pool));
    elseif pool.NumWorkers ~= workers
        error('Ya hay un pool activo con %d workers.',pool.NumWorkers);
    end
end
timerStart = tic;
S = sparameters(dm02,mhz.'*1e6,50,UseParallel=workers>0);
seconds = toc(timerStart);
g = reshape(S.Parameters,[],1);
db = 20*log10(abs(g));
T = table(mhz,db,real(g),imag(g),'VariableNames',{'MHz','S11_dB','Real','Imag'});
disp(T);
fprintf('Workers %d, solver %.2f s\n',workers,seconds);
if nargout == 0
    output = fullfile(folder,sprintf('S11_%gmm_%s',edgeMM,datestr(now,'yyyymmdd_HHMMSS')));
    writetable(T,[output '.csv']);
    rfwrite(S,[output '.s1p']);
    figure('Name','dm02 | S11');
    plot(mhz,db,'-o','MarkerSize',3);
    grid on;
    xlabel('Frecuencia (MHz)');
    ylabel('S_{11} (dB)');
    yline(-10,'--');
    xline(930,':');
    xline(1090,':');
    title(sprintf('dm02 | 50 Ohm | malla %g mm',edgeMM));
    savefig(gcf,[output '.fig']);
end
end
