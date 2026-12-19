try
  p = 'D:\TC4\Demodulador-ADSB-MatiasND0\simulaciones';
  folder = fullfile(p,'02_portadora_awgn');
  generated = fullfile(p,'04_detector','generados');
  if ~isfolder(generated), mkdir(generated); end
  original = fullfile(folder,'ADSB_RF_AWGN.slx');
  model = 'ADSB_RF_AWGN_PWL';
  target = fullfile(folder,[model '.slx']);
  assert(~isfile(target),'The PWL model already exists; refusing overwrite.');
  copyfile(original,target);
  load_system(target);
  block = [model '/Exportar RF a LTspice'];
  add_block('simulink/Sinks/To File',block,'Position',[1080 405 1220 450], ...
    'FileName',fullfile(generated,'rf_recibida.mat'),'MatrixName','rf_recibida','SaveFormat','Array','Decimation','1','SampleTime','-1');
  add_line(model,'Canal AWGN/1','Exportar RF a LTspice/1','autorouting','on');
  init = get_param(model,'InitFcn');
  stop = get_param(model,'StopFcn');
  set_param(model,'InitFcn',[init newline ...
    'pwlDir = fullfile(fileparts(fileparts(get_param(bdroot, ''FileName''))), ''04_detector'', ''generados'');' newline ...
    'if ~isfolder(pwlDir), mkdir(pwlDir); end' newline ...
    'pwlBlock = [bdroot ''/Exportar RF a LTspice'']; pwlMat = fullfile(pwlDir,''rf_recibida.mat'');' newline ...
    'if ~strcmp(get_param(pwlBlock,''FileName''),pwlMat), set_param(pwlBlock,''FileName'',pwlMat); end']);
  cb = [stop newline ...
    'pwlMat = get_param([bdroot ''/Exportar RF a LTspice''],''FileName'');' newline ...
    'pwlData = load(pwlMat,''rf_recibida''); pwlV = pwlData.rf_recibida;' newline ...
    'assert(size(pwlV,1)==2 && size(pwlV,2)>1 && all(isfinite(pwlV(:))) && all(diff(pwlV(1,:))>0),''PWL: invalid recorded signal'');' newline ...
    'pwlOut = fullfile(fileparts(pwlMat),''rf_recibida.pwl''); pwlTmp = [pwlOut ''.tmp''];' newline ...
    'pwlFid = fopen(pwlTmp,''w''); assert(pwlFid>=0,''PWL: cannot open export file'');' newline ...
    'fprintf(pwlFid,''%.17e %.17e\n'',pwlV); fclose(pwlFid); movefile(pwlTmp,pwlOut,''f'');' newline ...
    'fprintf(''PWL export: %d samples -> %s\n'',size(pwlV,2),pwlOut);'];
  set_param(model,'StopFcn',cb);
  save_system(model,target);
  open_system(model);
  sim(model);
  assert(isfile(fullfile(generated,'rf_recibida.pwl')),'PWL was not created');
  disp('TRACKER_TEST_PWL_OK');
  open_system(model);
catch ME
  disp(getReport(ME,'extended','hyperlinks','off'));
  disp('TRACKER_TEST_PWL_ERROR');
end
