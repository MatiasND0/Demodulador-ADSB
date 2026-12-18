function exportar_pwl(archivoMat, archivoPwl, variable)
% Exporta un MAT con tiempo [s] y tension [V] a PWL de LTspice.
% exportar_pwl(archivoMat, archivoPwl) requiere una sola variable.
if nargin < 3
    w = whos('-file',archivoMat);
    assert(isscalar(w),'Indicar el nombre de la variable como tercer argumento.');
    variable = w.name;
end
s = load(archivoMat,variable);
x = s.(variable);
if isa(x,'timeseries')
    x = [x.Time(:), x.Data(:)].';
elseif isnumeric(x) && size(x,1) ~= 2 && size(x,2) == 2
    x = x.';
end
assert(isnumeric(x) && isreal(x) && size(x,1)==2 && size(x,2)>1, ...
    'El MAT debe contener tiempo y tension en formato 2xN o Nx2.');
assert(all(isfinite(x(:))) && x(1,1)>=0 && all(diff(x(1,:))>0), ...
    'El tiempo debe estar en segundos, ser finito y estrictamente creciente.');
assert(~isfile(archivoPwl),'El PWL ya existe. Elegir otro nombre para no sobreescribirlo.');
carpeta = fileparts(archivoPwl);
if isempty(carpeta), carpeta = pwd; end
tmp = [tempname(carpeta) '.tmp'];
fid = fopen(tmp,'wt');
assert(fid>=0,'No se pudo crear el archivo temporal.');
fprintf(fid,'%.17e %.17e\n',x);
assert(fclose(fid)==0,'No se pudo guardar el PWL.');
[ok,msg] = movefile(tmp,archivoPwl);
assert(ok,'%s',msg);
fprintf('PWL: %d muestras, %.12g a %.12g s, paso mediano %.12g s, %s\n', ...
    size(x,2),x(1,1),x(1,end),median(diff(x(1,:))),archivoPwl);
end
