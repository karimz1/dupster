<div align="center">

[English](README.md) | [Deutsch](README.de.md) | **中文**

# Dupster

**适用于 Windows、macOS 和 Linux 的开源重复文件与重复照片清理工具。**

<img src="images/dupster-logo.svg" alt="Dupster 重复文件查找工具标志" width="320"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![平台](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-Desktop%20%26%20CLI-0ea5e9)](https://dupster.karimzouine.com/download)

<img src="docs/images/results-list-chinese.webp" alt="Dupster 桌面应用简体中文界面：重复文件组、缩略图、可释放空间和移到回收站按钮" width="100%"/>

</div>

Dupster 通过 **SHA-256** 校验文件内容来查找完全相同的重复文件和照片（绝不只看文件名）。你可以先预览对照，再把多余副本移入**回收站或废纸篓**（支持一键**撤销**），确认无误后再永久释放磁盘空间。提供桌面应用，也支持终端界面（TUI）和命令行（CLI）。

## 下载

**便捷下载：** **[dupster.karimzouine.com/download](https://dupster.karimzouine.com/download)**（按系统和版本直观选择）— 或直接前往[最新发布页面](https://github.com/karimz1/dupster/releases/latest)下载独立包（内置 Python、Qt 和字体）。

| 系统 | 下载 | 说明 |
| --- | --- | --- |
| **Windows 10/11**（安装包） | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | 支持单用户或全局安装；可添加开始菜单和资源管理器右键菜单。 |
| **Windows 10/11**（便携版） | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | 单个可执行文件，双击即可运行。 |
| **macOS 14+** | [Apple 芯片](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | 打开 `.dmg` 并拖入“应用程序”。 |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | 执行 `chmod +x` 后运行 AppImage。 |

> 应用尚未代码签名（Windows 请点 **更多信息 → 仍要运行**；macOS 请右键选择 **打开**）。每个版本均附带 `SHA256SUMS.txt`。系统要求、`pip` 安装以及 Wayland/FUSE/虚拟机问题排查请参阅 [FAQ（英文）](docs/faq.md#system-requirements--troubleshooting)。

## 桌面应用

1. **选择文件夹** — 拖放文件夹、打开最近扫描记录，或在 Windows 资源管理器中右键扫描。支持按文件类型（照片、视频、音乐、文档）和最小体积筛选。
2. **扫描** — 实时进度显示，分阶段校验（文件大小 → inode → 前中后 4 KB 哈希 → 完整 SHA-256），在 SSD/NVMe 上自动并行读取。
3. **检查** — 支持列表、缩略图网格和并排对比视图（支持 HEIC/AVIF/PSD/RAW/TIFF 照片及文本/代码预览）。自动选择可保留最旧、最新或路径最短的副本。
4. **清理** — 副本先移入回收站或废纸篓，支持**撤销**、导出清理报告（HTML、TXT、JSON）、可选清理空文件夹，并在永久删除前二次确认。

- 内置 **简体中文**、**English** 和 **Deutsch**，支持**浅色**与**深色**模式。
- 所有扫描均在本地完成；除可选的更新检查外（可在 **关于** 中关闭），无任何数据联网。

| | |
| --- | --- |
| <img src="docs/images/compare-photo.webp" alt="Dupster 并排对比照片和 SHA-256 哈希"/> | <img src="docs/images/results-grid.webp" alt="Dupster 重复照片缩略图网格"/> |

完整界面截图、深色模式、安装选项及多语言效果请参阅 **[截图导览](docs/screenshots.md)**。

## 终端界面（TUI）与命令行（CLI）

习惯在终端或 SSH 环境下工作？Dupster 还提供基于同一扫描引擎的 Textual TUI 与 CLI。

<p align="center">
  <img src="images/demo.gif" alt="Dupster 终端界面扫描文件夹并用键盘浏览重复文件组" width="100%"/>
</p>

```bash
# Homebrew（macOS / Linux）
brew tap karimz1/tap && brew install karimz1/tap/dupster-cli

# 或使用 Python 3.15+
pip install "dupster-cli[gui]"

# 启动 TUI 或直接导出 JSON
dupster ~/Downloads
dupster ~/Downloads --export-json duplicates.json
```

独立 CLI 二进制下载、常用参数（`--verify`、`--workers`、`--min-size`、`--follow-symlinks`）、快捷键和主题配置请参阅 **[终端与 CLI 指南（英文）](docs/cli-and-tui.md)**。

## 文档导航

- **[终端与 CLI 指南](docs/cli-and-tui.md)** — 安装方式、参数、快捷键、JSON 导出、主题 *(英文)*
- **[截图导览](docs/screenshots.md)** — 桌面端流程、预览格式、深色模式、多语言 *(英文)*
- **[常见问题与性能基准](docs/faq.md)** — 回收站与撤销机制、故障排除、分阶段扫描基准 *(英文)*
- **[开发指南](DEVELOPMENT.md)** — `uv` 环境、测试、NSIS/PyInstaller 打包、翻译 *(英文)*
- **[更新日志](CHANGELOG.md)** — 版本记录 *(英文)*

## 社区与支持

- **[参与贡献](CONTRIBUTING.md)** · **[行为准则](CODE_OF_CONDUCT.md)** · **[安全政策](SECURITY.md)**
- 收录于 [![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster) [![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis) [![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/) [![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder) [![Dupster on AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

由 [Karim Zouine](https://github.com/karimz1) 制作。如果 Dupster 帮你释放了磁盘空间，欢迎点个 Star，或通过 [GitHub Sponsors](https://github.com/sponsors/karimz1)、[PayPal](https://www.paypal.com/paypalme/KarimZouine972)、[Buy Me a Coffee](https://buymeacoffee.com/karimz1) 支持开发。

基于 [Apache 2.0 协议](LICENSE)开源。
