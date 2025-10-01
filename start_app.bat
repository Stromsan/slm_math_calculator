@echo off
REM Versuche, das Verzeichnis mit pushd zu wechseln
pushd "%~dp0" 2>nul
if errorlevel 1 (
    echo UNC-Pfad erkannt oder Zugriff nicht moeglich.
    echo Versuche, UNC-Pfad manuell als Laufwerk Z: zu mappen...
    
    REM Netzlaufwerk Z: mappen - anpassen falls Z: schon belegt ist
    net use Z: "%~dp0" /persistent:no >nul 2>&1
    if errorlevel 1 (
        echo Fehler beim Mapping des Netzlaufwerks. Skript wird beendet.
        pause
        exit /b 1
    )
    
    REM Wechsel zu Laufwerk Z:
    pushd Z:\
)

echo ===============================
echo  Math-Sign-Assistant wird gestartet
echo  Ordner: %CD%
echo ===============================

call .venv\Scripts\activate.bat
python -m streamlit run app_streamlit.py

popd

REM Laufwerk Z: wieder trennen, falls gemappt
net use Z: /delete >nul 2>&1

pause
