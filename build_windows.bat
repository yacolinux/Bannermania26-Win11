@echo off
setlocal
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name BannerMania-Win11 ^
  --exclude-module PyQt6.QtQml ^
  --exclude-module PyQt6.QtQuick ^
  --exclude-module PyQt6.QtSql ^
  --exclude-module PyQt6.QtNetwork ^
  --exclude-module PyQt6.QtMultimedia ^
  launch_bannermania.py
echo Build finished: dist\BannerMania-Win11.exe
endlocal
