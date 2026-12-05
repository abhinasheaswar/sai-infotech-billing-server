@echo off
title Build SAI INFOTECH Billing EXE & Installer
if exist dist\*.exe attrib -R dist\*.exe
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name SAI_INFOTECH_Billing --icon "assets\sai_infotech_logo.ico" --add-data "assets;assets" --add-data "..\server\.env.local;." --collect-submodules psycopg --collect-binaries psycopg_binary sai_infotech_billing.py
pyinstaller --noconfirm --clean --onefile --windowed --name SAI_INFOTECH_Billing_v14_Setup --icon "assets\sai_infotech_logo.ico" --add-data "dist\SAI_INFOTECH_Billing.exe;payload" --add-data "assets\sai_infotech_logo.ico;assets" --add-data "assets\installer_logo.png;assets" --exclude-module PIL --exclude-module reportlab --exclude-module psycopg installer_setup.py
echo.
echo Build complete. Both EXEs are in the dist folder:
echo   - dist\SAI_INFOTECH_Billing.exe (Standalone portable app)
echo   - dist\SAI_INFOTECH_Billing_v14_Setup.exe (Windows Setup Installer)
pause
