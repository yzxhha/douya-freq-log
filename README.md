# 豆芽守听日志

**3 秒了解：**Windows 离线桌面应用，帮业余无线电学习者记录听到的频率、呼号与信号强度，并用筛选和热图回看守听历程。

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](https://www.microsoft.com/windows)

## 📥 下载安装程序

前往 [GitHub Releases](https://github.com/yzxhha/douya-freq-log/releases)，下载 `DouyaFreqLog-Setup.exe`。它是包含产品名的 Windows 安装程序文件名，可避免通用 `Setup.exe` 带来的 Windows 兼容性垫片风险。

## 📂 源代码位置

源代码和打包配置在 [`源代码/`](源代码/)；完整中文说明见 [`文档/README.md`](文档/README.md)，英文版见 [`文档/README_EN.md`](文档/README_EN.md)。

## 🚀 快速开始

1. 从 Releases 下载并运行 `DouyaFreqLog-Setup.exe`；安装后的应用无需 Python。
2. 从开始菜单启动「豆芽守听日志」，新增守听记录并填写频率、时间、信号、呼号/台站和备注。
3. 组合筛选频率、呼号和日期，点击日期或信号列标题排序，并在列表下查看统计与热图。
4. 导出 JSON 备份供恢复，或导出自包含 HTML 离线报告。

日志保存在 `%LOCALAPPDATA%\\DouyaFreqLog\\logs.json`，不需要网络或后端。

## 🛠️ 从源码构建

需要 Windows、Python 3.8+（含 tkinter）、PyInstaller 和 NSIS。运行 `python -m pip install -r "源代码\\requirements.txt"`、`python -m unittest discover -s "测试" -v`，再依照 [`文档/README.md`](文档/README.md) 中的完整步骤构建 EXE 与安装程序。最终安装后的应用无需 Python。

## 许可证

MIT License，详见 [`LICENSE`](LICENSE)。
