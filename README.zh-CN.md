<div align="center">

[English](README.md) | [Deutsch](README.de.md) | **中文**

# dupster

**免费的重复文件查找工具，适用于 Windows、macOS 和 Linux：安全查找并删除重复的照片和文件。**

<img src="images/dupster-logo.svg" alt="Dupster 标志：两份重叠的文档" width="360"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![Windows | macOS | Linux](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-desktop%20app-0ea5e9)](#下载)
[![Donate with PayPal](https://img.shields.io/badge/Donate-PayPal-00457C.svg?logo=paypal)](https://www.paypal.com/paypalme/KarimZouine972)

<img src="docs/images/results-list-chinese.webp" alt="Dupster 桌面应用简体中文界面：24 组重复文件及缩略图、可释放的空间，以及移到回收站按钮" width="100%"/>

</div>

## 它能做什么

Dupster 会扫描一个文件夹，找出内容完全相同的文件（用 SHA-256 校验内容，而不是按文件名），并把它们并排展示，方便你决定保留哪一份。被移除的副本会先进入回收站或废纸篓，避免误删；确认无误后再点一下，即可真正释放磁盘空间。它是一款普通的桌面应用，有四个步骤的引导窗口。无需账号，没有广告，也不用另外安装依赖。如果你更习惯终端，同一套引擎还提供快速的 TUI 和命令行工具。

## 功能

- **设计上就安全**：每份文件都会至少保留一份副本。多余的副本先进入回收站或废纸篓。**撤销**可以把它们还原（包括你一并删除的空文件夹）。**已删除的内容**会列出每个文件、对应保留的副本以及 SHA-256，并可保存为网页、纯文本或 JSON。**释放空间**只会在再次确认后，永久删除 Dupster 刚刚移入回收站的那些副本——此后不再提供撤销。
- **只认完全相同的重复文件**：按内容比较（先比大小，再比部分哈希，最后做完整 SHA-256），同名但内容不同的文件不会被混在一起。
- **删除前先看清楚**：列表、缩略图网格，或并排比较。支持照片预览（JPEG、PNG、HEIC/HEIF、AVIF、WebP、TIFF、PSD、GIF、BMP、ICO、SVG、相机 RAW），文档和代码还有文本视图。
- **自动选择**可保留最旧、最新或路径最短的那一份，也可以自己勾选。可搜索，并按照片、视频、音乐和文档筛选。检查页会显示本次扫描使用的筛选条件，改完可以重新扫描。
- **English、Deutsch、简体中文**：跟随系统语言，也可随时在“关于”中切换。支持浅色和深色模式。
- **最近使用的文件夹**：重新打开以前扫描过的文件夹；可删除单个条目或清空列表（支持撤销）。
- **同时删除已变空的文件夹**（默认关闭，会记住你的选择）：清理完成后，里面已经没有其他内容的文件夹也会进入回收站，但绝不会删除你扫描的根文件夹本身。
- **集成到 Windows 资源管理器**：右键单击文件夹，选择 **用 Dupster 查找重复文件**。
- **更新检查**：有新版本时会提醒你；便携版 Windows exe 和 Linux AppImage 可以自行更新（对照该版本的 SHA256SUMS 校验）。
- **速度快**：分阶段读取，跳过大部分数据；SSD / NVMe 会并行读取。
- 免费开源（Apache 2.0）。除可选的更新检查外，任何数据都不会离开你的电脑。

## 下载

请到[最新版本](https://github.com/karimz1/dupster/releases/latest)选择适合你系统的文件。运行所需的一切都已打包在内（Python、Qt、字体）：**无需再安装其他软件**。

| 系统 | 下载 | 如何启动 |
| --- | --- | --- |
| **Windows 10/11**（安装包） | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | 运行安装程序。可只为当前用户安装（无需管理员权限），也可为所有用户安装；会添加开始菜单项和资源管理器文件夹菜单。 |
| **Windows 10/11**（便携版） | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | 单个文件，双击即可运行。 |
| **macOS 14+** | [Apple 芯片](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | 打开 .dmg，将 Dupster 拖到“应用程序”。 |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | 对 AppImage 执行 `chmod +x` 后运行。 |

应用尚未代码签名，因此系统会在首次运行时询问一次：Windows 请选择 **更多信息 → 仍要运行**，macOS 请右键单击应用并选择 **打开**。每个版本都附有 `SHA256SUMS.txt`，可用于校验下载文件。

<details>
<summary>系统要求和故障排除</summary>

Windows 10 或 11；macOS 14 Sonoma 或更新版本；Linux 在 x64 上需要 glibc 2.35+（Ubuntu 22.04+、Debian 12+、Fedora 36+），在 ARM64 上需要 glibc 2.39+（Ubuntu 24.04+），以及带 OpenGL/EGL 驱动的 X11 或 Wayland 桌面（桌面安装通常都有），直接运行 AppImage 还需要 FUSE（否则可用 `--appimage-extract-and-run`）。如果 OpenGL 不可用（部分虚拟机和远程会话），请用 `QT_QUICK_BACKEND=software` 启动。

若已安装 Python 3.15+，也可以用 pip 安装：`pip install "dupster-cli[gui]"`，然后运行 `dupster gui ~/Pictures`。

</details>

<p align="center">
  <img src="docs/images/installer-components.png" alt="Dupster Windows 安装程序：选择开始菜单快捷方式、桌面快捷方式和资源管理器文件夹菜单项" width="460"/>
</p>

## 使用方法

1. **选择文件夹**：把文件夹拖到窗口上，从常用位置或最近使用的文件夹中选择，或在资源管理器中右键单击文件夹。也可以只扫描照片、视频、音乐或文档，并跳过小文件。
2. **扫描**：实时显示进度，可随时取消。
3. **检查**：查看每一组完全相同的文件及预览。可用自动选择决定保留哪一份，也可以自己选。
4. **清理**：副本会进入回收站或废纸篓。**撤销**可将它们还原，**已删除的内容**可查看并导出报告。然后 **立即释放空间** 只会清空这些副本，并显示你收回了多少空间。

底层实现上，Dupster 先按大小分组，合并硬链接，再比较文件开头、中间和末尾各 4 KB，只有仍然匹配的文件才会计算完整 SHA-256，因此大多数文件根本不会被完整读取。

## 截图

| | |
| --- | --- |
| <img src="docs/images/start.webp" alt="开始界面：拖放文件夹、图片和下载等常用位置，以及最近使用的文件夹"/> | <img src="docs/images/scanning.webp" alt="正在扫描文件夹，并实时显示进度"/> |
| **开始**：拖放文件夹或重新打开最近用过的文件夹 | **扫描**：实时进度 |
| <img src="docs/images/results-grid.webp" alt="以缩略图网格展示重复照片"/> | <img src="docs/images/compare-photo.webp" alt="比较视图：两张相同的照片并排显示，并带有 SHA-256 指纹"/> |
| **网格**：一眼看清重复照片 | **比较**：并排对照，并显示 SHA-256 指纹 |
| <img src="docs/images/compare-psd.webp" alt="比较视图预览 Photoshop PSD 文件"/> | <img src="docs/images/compare-text.webp" alt="比较视图显示两份相同文档的文本"/> |
| **预览**：PSD、TIFF、HEIC、RAW 等 | **文本比较**：适用于文档和代码 |
| <img src="docs/images/done-trash.webp" alt="完成界面：副本已移到回收站，提供撤销、已删除的内容和立即释放空间"/> | <img src="docs/images/free-up-space-confirm.webp" alt="永久删除回收站中这些副本前的确认提示"/> |
| **完成**：副本已在回收站中——可撤销或导出报告 | **释放空间**：再确认一次 |
| <img src="docs/images/space-freed.webp" alt="完成界面：已释放 404 MB，每份文件仍保留一份副本"/> | <img src="docs/images/results-list-dark.webp" alt="深色模式下的重复文件列表"/> |
| **已释放空间** | **深色模式** |
| <img src="docs/images/results-list.webp" alt="Dupster 英文界面：列表视图中的重复文件"/> | <img src="docs/images/results-list-german.webp" alt="Dupster 德文界面：列表视图中的重复文件"/> |
| **English** | **Deutsch** |

## 常见问题

**Dupster 是免费的吗？**
是的。它在 Apache 2.0 许可下免费开源，没有广告、账号或使用限制。如果它帮你腾出了空间，可以通过 [PayPal 请我喝杯咖啡](https://www.paypal.com/paypalme/KarimZouine972)。

**安全吗？会永久删除文件吗？**
桌面应用不会立刻删除：被移除的副本会进入回收站或废纸篓，并且每份文件都会至少保留一份。完成页上的 **撤销** 可以把它们还原（若目标位置已有同名文件，或该文件已不在回收站中，会跳过并在报告中说明）。只有当你选择 **立即释放空间** 并确认后，这些副本才会被永久删除，此后不再提供撤销。你还可以选择把已变空的文件夹一并移入回收站。系统文件夹永远不会被改动。桌面应用没有试运行选项；终端和脚本仍然提供。终端 TUI 会在自己的确认步骤之后永久删除。

**支持哪些操作系统？**
Windows 10 和 11（x64 和 ARM64）、macOS 14 或更新版本（Apple 芯片和 Intel），以及 Linux（x64 和 ARM64）的 AppImage。终端版本也可以在服务器上运行。

**真的能释放磁盘空间吗？**
可以，等副本离开回收站之后就会释放。Dupster 的 **立即释放空间** 正是针对它刚刚移入的那些副本，并会显示你收回了多少空间。硬链接共享同一份数据，删除它们并不会额外腾出空间。

**它如何判断两个文件是重复的？**
按内容，而不是按名称或日期：只有 SHA-256 哈希相同的两个文件才会被判定为重复。在终端中还可以加上 `--verify`，再做逐字节校验。

## 进阶用法：终端（TUI/CLI）

<p align="center">
  <img src="images/demo.gif" alt="Dupster 终端界面：扫描文件夹并用键盘浏览重复文件组" width="100%">
</p>

同一套引擎，做成可用键盘和鼠标操作的终端界面，基于 Textual，适用于 macOS、Linux、Windows 和服务器。我做它是因为希望在删除前亲眼看到重复文件，而不必离开终端，也不用去记一堆参数。支持主题（默认 Catppuccin Mocha）、复制完整路径、打开文件、导出 JSON，以及为每一组提供 SHA-256 证明。

### 安装终端版本

**Homebrew** 会安装对应平台的发行版二进制文件，并内置 Python。

```bash
brew tap karimz1/tap
brew install karimz1/tap/dupster-cli
```

如果之前是从旧的 `karimz1/dupster` tap 安装的，请切换一次：

```bash
brew tap karimz1/tap
brew info karimz1/tap/dupster-cli
brew uninstall karimz1/dupster/dupster-cli
brew install karimz1/tap/dupster-cli
```

**独立终端程序**

每个[版本](https://github.com/karimz1/dupster/releases/latest)都会为各平台提供单个可执行文件，并自带 Python 运行时，因此不必预先安装 Python。

| 平台 | x86-64（Intel / AMD） | ARM64 |
| --- | --- | --- |
| Linux | `dupster-linux-amd64` | `dupster-linux-arm64` |
| macOS | `dupster-darwin-amd64` | `dupster-darwin-arm64`（Apple 芯片） |
| Windows | `dupster-windows-amd64.exe` | `dupster-windows-arm64.exe` |

下载与你的系统匹配的文件。Windows 下双击 EXE，输入文件夹路径并按 Enter 即可扫描。文件夹栏为空时按 `q` 可立即退出。也可以用下面的示例在终端中运行该可执行文件。

每个版本都附有 `SHA256SUMS.txt`，可用于校验下载。

这些二进制文件尚未代码签名，因此操作系统可能在首次运行时发出警告：

- **macOS：** Gatekeeper 会拦截浏览器下载的文件。请执行一次 `xattr -d com.apple.quarantine ./dupster-darwin-arm64`，或在“系统设置 > 隐私与安全性”中允许。
- **Windows：** SmartScreen 可能会显示“Windows 已保护你的电脑”。请选择 **更多信息**，然后选择 **仍要运行**。独立二进制文件中的 Windows 支持还比较新，如遇异常请反馈。

**从源码安装**

需要 Python 3.15 或更新版本。

```bash
git clone https://github.com/karimz1/dupster.git
cd dupster
pip install .
```

#### 终端用法

**Windows 独立程序（PowerShell）**

```powershell
.\dupster-windows-amd64.exe "$env:USERPROFILE\Downloads"
.\dupster-windows-amd64.exe --help
```

**Linux 和 macOS 独立程序**

如果你下载的文件名不是 `dupster-linux-amd64`，请替换为实际文件名。

```bash
chmod +x dupster-linux-amd64
./dupster-linux-amd64 ~/Downloads
./dupster-linux-amd64 --help
```

**已安装的命令行工具**

```bash
dupster ~/Downloads
dupster ~/Pictures --verify
dupster /mnt/backup --workers 1
dupster ~/src --min-size 1048576
dupster ~/src --follow-symlinks
dupster --help
```

#### TUI 快捷键

- `s`：重新扫描。
- `?`：显示或隐藏右侧帮助和快捷键面板。
- `h` / `l` 或左右方向键：在重复文件组和文件之间移动。
- `g`：跳到当前列表顶部。
- `G`：跳到当前列表底部。
- `ctrl+p`：搜索命令。
- `t`：更换主题。
- `v`：在默认紧凑行和详细行之间切换，用于重复文件组和文件。
- `o`：打开选中的文件。
- `c`：复制选中文件的完整路径。
- `e`：将已完成的扫描导出为 JSON。也可以用 `ctrl+p` 找到 **Export Results as JSON**。
- `i`：选择要保留的一个文件，然后预览删除该组中的重复项。
- `d`：预览删除所有组中的重复项，每组保留一个文件。
- `q`：退出。

页脚默认保持紧凑，只显示最常用的快捷键。按 `?` 可打开右侧帮助和快捷键面板。空间足够时，页脚还会显示版本号，以及可点击的 `karimz1/dupster` GitHub 按钮。

#### 导出扫描结果

运行扫描并保存结果，无需打开 TUI：

```bash
dupster ~/Downloads --export-json duplicates.json
```

在 TUI 中，扫描完成后按 `e`，输入目标路径并按 Enter。两种方式会生成相同的报告，包含扫描根目录、文件数和组数、SHA-256 哈希、各组的字节大小，以及文件的绝对路径。若目标文件已存在，请另选一个文件名。

#### 主题

Dupster 支持 Textual 主题，默认使用 Catppuccin Mocha。按 `t` 打开主题选择器。在列表中移动时，稍作停顿后会在整个 TUI 中预览该主题，浏览起来更流畅。按 Enter 保留主题，按 Escape 恢复上一个主题。

所选主题会保存在 `~/.config/dupster/config.json`。

#### 推荐的终端

> [!TIP]
> Dupster 可以在任何现代终端中运行，但在 GPU 加速的终端模拟器里，TUI 体验最好。我本人使用并推荐 [Ghostty](https://ghostty.org/)，界面快速、清晰、现代。

#### 自 0.0.8 起的性能

`0.0.8` 版本让 Dupster 快了很多：对不可能是重复文件的内容不再完整读取。分阶段扫描器会先检查大小、inode 和部分哈希，最后才计算完整 SHA-256。基准测试表明，新扫描器得到的重复文件组与旧的完整读取方式一致。

| 语料 | 文件数 | `0.0.8` 之前 | `0.0.8` 之后 | 加速比 | 读取字节数 |
| -------- | ------- | ---------------- | --------------- | --------- | ------------ |
| `~/Downloads`，以大型安装包和媒体为主 | 167 | 5.59 秒 | **0.07 秒** | **79.9 倍** | 从 8.3 GB 降到 13.9 MB |
| 生成的混合目录树 | 8,003 | 6.06 秒 | **0.67 秒** | **9.1 倍** | 从 4.5 GB 降到 647.3 MB |
| pnpm 项目树，最差情况 | 81,377 | 15.14 秒 | **5.64 秒** | **2.7 倍** | 从 1.8 GB 降到 986 MB |

在生成的基准测试中，Dupster 读取的文件数据减少了 7.2 倍，同一会话中的热缓存重新扫描只需 0.30 秒。

你可以在本地验证这一性能：

```bash
uv run tools/benchmark.py --generate temp/bench --files 8000
```

#### 说明

- TUI 在确认后会永久删除文件。桌面应用会把文件移到回收站或废纸篓。
- 默认跳过符号链接。如需跟随，请使用 `--follow-symlinks`。
- 硬链接可能会以重复组的形式出现，但删除它们不会额外释放磁盘空间。
- SSD 和 NVMe 会并发读取；机械硬盘使用单个有序读取器。可用 `--workers` 或 `DUPSTER_DEVICE_TYPE=hdd` 覆盖。
- 对于超大规模、非交互的批量任务，也可以比较 [fclones](https://github.com/pkolaczk/fclones)、[fdupes](https://github.com/adrianlopezroche/fdupes) 和 [rdfind](https://github.com/pauldreik/rdfind) 等工具。

## 曾被收录于

[![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster)
[![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis)
[![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/)
[![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder)
[![Dupster | AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

## 开发

开发和构建需要 Python 3.15 或更新版本。仓库和 GitHub Actions 使用 [`.python-version`](.python-version) 中固定的精确版本。如果本地没有该版本，`uv sync` 可以下载它。

```bash
uv sync --extra dev
uv run pytest -v
uv sync --extra dev --extra gui --extra gui-test   # 桌面应用及其界面测试
QT_QPA_PLATFORM=offscreen uv run pytest tests/gui -v
uv run tools/generate_gui_demo.py temp/demo-home     # 需要 Pillow
xvfb-run -a uv run tools/gui_screenshots.py temp/demo-home temp/screenshots
uv run tools/i18n.py update && uv run tools/i18n.py release   # 修改界面文案后
uv pip install pyinstaller && uv run tools/build_gui.py       # 为当前系统构建桌面应用
uv run tools/benchmark.py ~/Downloads
uv run tools/benchmark.py --generate temp/bench --files 8000
```

扫描器测试会把分阶段流水线与暴力参考实现，在生成的对抗目录树上进行比较。

要构建独立可执行文件，请使用 Python 3.15 或更新版本以及 PyInstaller。完成后的可执行文件会内置 Python。

在 Windows 上，请在仓库根目录的 PowerShell 中运行（需已安装 `uv`）：

```powershell
.\build.ps1
```

该脚本会准备固定版本的 Python、安装 PyInstaller，并在 `dist\` 中构建和冒烟测试 EXE。

如果 PowerShell 执行策略阻止了脚本，可仅对此次调用覆盖策略：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
```

在 Linux 和 macOS 上，请在仓库根目录运行（需已安装 `uv`）：

```bash
bash build.sh
```

结果会写入 `dist/`，文件名为 `dupster-<os>-<arch>`。[Standalone Binaries](.github/workflows/standalone-binaries.yml) 工作流在发布标签时使用同一套脚本构建全部六个目标。也可以在 Actions 标签页中手动运行，以测试打包流程。

## 支持与作者

由 [Karim Zouine](https://github.com/karimz1) 制作。如果 Dupster 对你有帮助，欢迎通过 [PayPal 捐赠](https://www.paypal.com/paypalme/KarimZouine972)、[在 GitHub 上赞助](https://github.com/sponsors/karimz1) 或 [请我喝杯咖啡](https://buymeacoffee.com/karimz1)，并为仓库点一颗星。感谢每一位试用、打包、加星和分享 Dupster 的人。

**许可证：** [Apache 2.0](LICENSE)
