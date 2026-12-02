$ErrorActionPreference = 'Stop'
python -m pip install -r requirements.txt pyinstaller
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m PyInstaller --noconfirm --windowed --name KamiguchiTechManager --icon assets/app.ico --add-data "assets;assets" --collect-all reportlab main.py
exit $LASTEXITCODE
