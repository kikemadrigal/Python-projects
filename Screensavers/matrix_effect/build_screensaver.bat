@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"

title Constructor Matrix Rain Screensaver
color 0A

echo.
echo  ============================================
echo   MATRIX RAIN  -  Constructor de screensaver
echo  ============================================
echo.
echo   1^) Compilar screensaver (.scr)
echo   2^) Compilar e instalar en Windows
echo   3^) Probar en ventana (sin compilar)
echo   4^) Probar a pantalla completa
echo   5^) Abrir configuracion
echo   6^) Limpiar archivos de compilacion
echo   7^) Salir
echo.

set /p "OPC=  Elige una opcion [1-7]: "
if "%OPC%"=="1" goto BUILD
if "%OPC%"=="2" goto BUILD_INSTALL
if "%OPC%"=="3" goto TEST_WINDOW
if "%OPC%"=="4" goto TEST_FULL
if "%OPC%"=="5" goto CONFIG
if "%OPC%"=="6" goto CLEAN
if "%OPC%"=="7" goto END
echo  Opcion no valida.
pause
goto END

:FIND_PYTHON
where py >nul 2>&1
if %errorlevel%==0 (
    set "PY=py -3"
    exit /b 0
)
where python >nul 2>&1
if %errorlevel%==0 (
    set "PY=python"
    exit /b 0
)
echo.
echo  [ERROR] No se encontro Python 3.
echo  Instala Python desde https://www.python.org/downloads/
echo  y marca "Add python.exe to PATH".
pause
exit /b 1

:SETUP
call :FIND_PYTHON
if errorlevel 1 exit /b 1
echo.
echo  [*] Comprobando dependencias...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo  [ERROR] Fallo la instalacion de dependencias.
    pause
    exit /b 1
)
exit /b 0

:COMPILE
call :SETUP
if errorlevel 1 exit /b 1
echo.
echo  [*] Compilando ejecutable unico...
if exist "%~dp0build" rmdir /s /q "%~dp0build"
if exist "%~dp0dist" rmdir /s /q "%~dp0dist"
if exist "%~dp0MatrixRain.spec" del /q "%~dp0MatrixRain.spec"

%PY% -m PyInstaller --noconfirm --clean --onefile --noconsole --name "MatrixRain" "%~dp0main.py"
if errorlevel 1 (
    echo  [ERROR] PyInstaller no pudo compilar el screensaver.
    pause
    exit /b 1
)

if not exist "%~dp0dist\MatrixRain.exe" (
    echo  [ERROR] No se genero dist\MatrixRain.exe
    pause
    exit /b 1
)

copy /y "%~dp0dist\MatrixRain.exe" "%~dp0MatrixRain.scr" >nul
echo.
echo  [OK] Screensaver creado:
echo       %~dp0MatrixRain.scr
exit /b 0

:BUILD
call :COMPILE
if errorlevel 1 goto END
echo.
echo  Para instalarlo a mano: clic derecho en MatrixRain.scr ^> Instalar
echo.
pause
goto END

:BUILD_INSTALL
call :COMPILE
if errorlevel 1 goto END
echo.
echo  [*] Instalando screensaver en Windows...
rundll32.exe desk.cpl,InstallScreenSaver "%~dp0MatrixRain.scr"
if errorlevel 1 (
    echo  [AVISO] No se pudo invocar el instalador automatico.
    echo  Abre MatrixRain.scr con el boton derecho y elige Instalar.
    pause
    goto END
)
echo  [OK] Windows deberia mostrar el selector de protectores de pantalla.
pause
goto END

:TEST_WINDOW
call :SETUP
if errorlevel 1 goto END
echo  [*] Abriendo en ventana. Cierra la ventana o pulsa una tecla para salir.
%PY% "%~dp0main.py" /w
goto END

:TEST_FULL
call :SETUP
if errorlevel 1 goto END
echo  [*] Pantalla completa. Mueve el raton o pulsa una tecla para salir.
%PY% "%~dp0main.py" /s
goto END

:CONFIG
call :FIND_PYTHON
if errorlevel 1 goto END
%PY% "%~dp0main.py" /c
goto END

:CLEAN
echo.
echo  Se van a borrar los archivos generados por la compilacion:
echo    - carpeta build\
echo    - carpeta dist\
echo    - MatrixRain.spec
echo    - MatrixRain.scr
echo    - __pycache__
echo.
set /p "CONF=  Confirmar limpieza [S/N]: "
if /i not "%CONF%"=="S" (
    echo  Limpieza cancelada.
    pause
    goto END
)
echo.
echo  [*] Limpiando...
if exist "%~dp0build" rmdir /s /q "%~dp0build"
if exist "%~dp0dist" rmdir /s /q "%~dp0dist"
if exist "%~dp0__pycache__" rmdir /s /q "%~dp0__pycache__"
if exist "%~dp0MatrixRain.spec" del /q "%~dp0MatrixRain.spec"
if exist "%~dp0MatrixRain.scr" del /q "%~dp0MatrixRain.scr"
del /q "%~dp0*.pyc" >nul 2>&1
echo  [OK] Archivos de compilacion eliminados.
echo       main.py, el constructor y requirements.txt se han conservado.
echo.
pause
goto END

:END
endlocal
exit /b 0
