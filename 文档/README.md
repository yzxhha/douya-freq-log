# 豆芽守听日志

**3 秒了解：**Windows 离线桌面应用，帮业余无线电学习者记录听到的频率、呼号与信号强度，并用筛选和热图回看守听历程。

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](../LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](https://www.microsoft.com/windows)

## 功能一览

- 使用 tkinter 的原生 Windows 窗口，离线运行，不连接后端。
- 记录频率、日期时间、1–5 格信号强度、呼号/台站、备注、位置和 FM/AM 模式。
- 新增、编辑、删除，组合筛选频率/呼号/日期，并按时间或信号排序。
- 查看总日志、最活跃频率和 Canvas 信号热图。
- 导入或导出 JSON 备份；导出内嵌样式、数据与 Canvas 图表的离线 HTML 报告。
- JSON 数据保存在 `%LOCALAPPDATA%\\DouyaFreqLog\\logs.json`，不写入安装目录。

## 📥 下载安装程序

前往 [GitHub Releases](https://github.com/yzxhha/douya-freq-log/releases)，在已发布版本的附件中下载 `DouyaFreqLog-Setup.exe`（Windows 安装程序）。使用含产品名的安装程序文件名，避免通用 `Setup.exe` 文件名触发 Windows 兼容性垫片风险。若尚无 Release 或安装程序附件，请稍后查看；不要下载来源不明的安装包。

## 📂 源代码位置

完整源代码和打包配置位于仓库的 `源代码/` 文件夹；测试在 `测试/`，项目文档在 `文档/`。

## 🚀 快速开始

1. 从 Releases 下载并双击 `DouyaFreqLog-Setup.exe`，按安装向导完成安装；最终应用无需单独安装 Python。
2. 从开始菜单启动「豆芽守听日志」。
3. 点击「新增记录」，填写频率、时间、信号强度、呼号/台站等信息并保存。
4. 在列表上方组合输入频率、呼号/台站和日期范围，再点「筛选」；点击日期时间或信号列标题切换排序。
5. 在列表下方查看总日志、最活跃频率及信号热图。
6. 用「导出 JSON」备份并在新环境通过「导入 JSON」恢复；用「导出 HTML 报告」生成可离线打开和分享的单文件报告。

应用每次新增、编辑或删除后会自动保存到本机 JSON 文件。导入会校验完整文件；相同记录编号会跳过。备份时请将 JSON 文件另存到安全位置。

## 🛠️ 从源码构建

需要 Windows、Python 3.8+（含 tkinter）、PyInstaller，以及单独安装的 NSIS。PyInstaller 只用于构建，安装后的程序不需要 Python。

在仓库根目录打开 PowerShell：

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

独立可执行文件会生成在 `build/dist/DouyaFreqLog.exe`，安装程序生成在 `build/installer/DouyaFreqLog-Setup.exe`。如系统找不到 `makensis`，请先安装 NSIS 并将其命令加入 PATH。PyInstaller 构建时使用的 Python 应与目标 Windows 架构匹配。

## 测试

运行 `python -m unittest discover -s "测试" -v`。存储测试覆盖 JSON 保存/读取、中文往返、导入校验、损坏文件和无效写入不覆盖已有数据。

## 许可证

本项目以 MIT License 发布，详见 [`LICENSE`](../LICENSE)。
