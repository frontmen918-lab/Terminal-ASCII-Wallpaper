@echo off
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*wallpaper.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"