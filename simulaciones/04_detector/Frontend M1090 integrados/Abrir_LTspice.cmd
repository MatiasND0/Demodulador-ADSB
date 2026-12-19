@echo off
setlocal
cd /d "%~dp0"
if not exist "entrada_12us.pwl" (
  py -3 regenerar_entrada.py
  if errorlevel 1 (
    echo No se pudo regenerar la PWL. Generar rf_ideal_recibida.pwl en Simulink.
    pause
    exit /b 1
  )
)
if not exist "%ProgramFiles%\ADI\LTspice\LTspice.exe" (
  echo No se encontro LTspice en la ruta habitual.
  pause
  exit /b 1
)
start "" "%ProgramFiles%\ADI\LTspice\LTspice.exe" "Frontend_M1090_integrados.asc"
