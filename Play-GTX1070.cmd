@echo off
setlocal
cd /d "%~dp0"

if not exist "target\release\victory.exe" (
    echo Compiling victory.exe via Cargo...
    cargo build --release
)
copy /Y "pascal-proxy\d3d12.dll" "target\release\" >nul
if not exist "target\release\meshemu" xcopy /E /I /Y "pascal-proxy\meshemu" "target\release\meshemu" >nul

set "GAME_EXE=%~1"
if "%GAME_EXE%"=="" (
    set /p "GAME_EXE=Drag and drop game_scarlett_master.exe here and press Enter: "
)
set "GAME_EXE=%GAME_EXE:"=%"

set "VICTORY_RELAY=0"
set "VICTORY_THIN=0"
set "VICTORY_VRAM_BUDGET_MB=6500"
set "VICTORY_MESH_TEST=keep:0123456789ab"
set "VICTORY_AMBIENT=0"
set "VICTORY_AMBIENT_SPECULAR=0"
set "VICTORY_EARLY_DEPTH=1"
set "VICTORY_CARD_AWAKE=1"

target\release\victory.exe play "%GAME_EXE%"
pause
