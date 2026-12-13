@echo off
chcp 65001 >nul
echo ============================================
echo   Anstion .EXE Olusturucu
echo ============================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python bulunamadi. Lutfen python.org uzerinden Python yukleyin.
    pause
    exit /b 1
)

echo [1/2] PyInstaller kontrol ediliyor / yukleniyor...
python -m pip install --upgrade pyinstaller

echo.
echo [2/2] .EXE derleniyor (Bu islem 15-30 saniye surebilir)...
if exist "anstion.ico" (
    python -m PyInstaller --noconfirm --onefile --windowed --icon="anstion.ico" --add-data "anstion.ico;." --name "Anstion" main.py
) else (
    python -m PyInstaller --noconfirm --onefile --windowed --name "Anstion" main.py
)

if errorlevel 1 (
    echo [HATA] Derleme basarisiz oldu.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   ISLEM TAMAMLANDI!
echo   Dosyaniz: dist\Anstion.exe
echo ============================================
echo Not: Uygulama sadece %%LOCALAPPDATA%%\anstion
echo      klasorundeki kendi dosyalarini kullanir;
echo      disaridaki hicbir dosyayi taramaz.
echo.
pause
