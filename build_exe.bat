@echo off
setlocal
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

echo [1/3] Memasang dependensi...
%PY% -m pip install -r requirements.txt || goto gagal

echo [2/3] Membuat AmpahCoin.exe...
%PY% -m PyInstaller --noconfirm --clean --onefile --noconsole --name "AmpahCoin" --icon "assets\ampah_coin.ico" --add-data "assets;assets" main.py || goto gagal

echo [3/3] Menyiapkan database...
rem Database lama di folder dist TIDAK PERNAH ditimpa.
if exist "dist\ampah_coin.db" (
    echo     dist\ampah_coin.db sudah ada, dibiarkan.
) else if exist "ampah_coin.db" (
    copy "ampah_coin.db" "dist\ampah_coin.db" >nul
    echo     ampah_coin.db disalin ke dist.
) else (
    echo     Database akan dibuat otomatis saat aplikasi dibuka.
)

echo.
echo Selesai. Hasil: %~dp0dist\AmpahCoin.exe
pause
exit /b 0

:gagal
echo.
echo Build GAGAL. Baca pesan error di atas.
pause
exit /b 1
