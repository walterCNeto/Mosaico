@echo off
rem Arraste a pasta do scanner para cima deste arquivo, ou de dois cliques para usar a pasta padrao.
rem Ajuste as duas linhas abaixo uma vez.
set ENTRADA=%USERPROFILE%\Desktop\Mosaico-scanner
set SAIDA=G:\Meu Drive\Mosaico - digitalizacoes
set PYTHONNOUSERSITE=1
if not "%~1"=="" set ENTRADA=%~1
"%USERPROFILE%\anaconda3\envs\mosaico\python.exe" "%~dp0curadoria.py" "%ENTRADA%" --saida "%SAIDA%"
pause
