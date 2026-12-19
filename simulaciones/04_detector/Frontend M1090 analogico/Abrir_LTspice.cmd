@echo off
setlocal
cd /d "%~dp0"
if not exist "../generados/rf_ideal_recibida.pwl" (
  echo Falta la PWL ideal. Generarla desde Simulink.
  pause
  exit /b 1
)
if not exist "../generados/rf_recibida.pwl" (
  echo Falta la PWL con ruido. Generarla desde Simulink.
  pause
  exit /b 1
)
if not exist "%ProgramFiles%\ADI\LTspice\LTspice.exe" (
  echo No se encontro LTspice en la ruta habitual.
  pause
  exit /b 1
)
start "" "%ProgramFiles%\ADI\LTspice\LTspice.exe" "Frontend_M1090.asc"
