# Douya Frequency Log

**In 3 seconds:** An offline Windows desktop app for amateur-radio learners to log heard frequencies, stations, and signal strength, then review their listening history.

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](../LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](https://www.microsoft.com/windows)

## Features

- Native tkinter window for Windows; works offline with no backend.
- Log frequency, date/time, 1–5 bar signal strength, callsign/station, notes, optional location, and FM/AM mode.
- Add, edit, delete, combine frequency/callsign/date filters, and sort by time or signal.
- Review total logs, most active frequency, and a Canvas signal heatmap.
- Import/export JSON backups and export a self-contained offline HTML report with inline styling, data, and Canvas charts.
- JSON data lives at `%LOCALAPPDATA%\\DouyaFreqLog\\logs.json`, outside the installation directory.

## 📥 Download the installer

Visit [GitHub Releases](https://github.com/yzxhha/douya-freq-log/releases) and download `DouyaFreqLog-Setup.exe` from a published release. The product-specific filename avoids the Windows compatibility-shim risk triggered by a generic `Setup.exe` name. If no release or installer asset is available yet, check back later; do not download installers from untrusted sources.

## 📂 Source code

The complete source code and packaging configuration are in `源代码/`; tests are in `测试/` and project documentation is in `文档/`.

## 🚀 Quick start

1. Download `DouyaFreqLog-Setup.exe` from Releases and run it. The installed application does not require Python.
2. Launch “豆芽守听日志” from the Start menu.
3. Select “新增记录” (Add record), enter the frequency, time, signal strength, and station details, then save.
4. Combine frequency, callsign/station, and date filters above the list. Click the time or signal column heading to change sort order.
5. Review total logs, the most active frequency, and the signal heatmap below the list.
6. Use “导出 JSON” to back up and “导入 JSON” to restore; use “导出 HTML 报告” to create a single offline report.

Records are saved locally after each add, edit, or delete. Imports are validated; records with IDs already present are skipped. Keep exported JSON backups somewhere safe.

## 🛠️ Build from source

Requires Windows, Python 3.8+ with tkinter, PyInstaller, and NSIS installed separately. PyInstaller is a build-only tool; the installed application does not require Python.

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r "源代码\requirements.txt"
python -m unittest discover -s "测试" -v
New-Item -ItemType Directory -Force "build\installer" | Out-Null
pyinstaller --noconfirm --clean --distpath "build\dist" --workpath "build\work" "源代码\打包配置\build_exe.spec"
Push-Location "源代码\打包配置"
makensis installer.nsi
Pop-Location
```

The standalone executable is created at `build/dist/DouyaFreqLog.exe`; the installer is created at `build/installer/DouyaFreqLog-Setup.exe`. If `makensis` is not found, install NSIS and add its command to PATH. Build with a Python interpreter matching the target Windows architecture.

## Tests

Run `python -m unittest discover -s "测试" -v`. Storage tests cover JSON round-trips, Chinese text, import validation, malformed files, and preserving existing data after invalid writes.

## License

Released under the MIT License. See [`LICENSE`](../LICENSE).
