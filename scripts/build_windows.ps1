# Run from the repository root in Windows PowerShell after installing requirements.
# The result is dist\JARVIS\JARVIS.exe and can be wrapped by an installer later.
pyinstaller --noconfirm --clean --windowed --name JARVIS `
  --add-data "apps\backend\static;apps\backend\static" `
  apps\desktop\main.py
