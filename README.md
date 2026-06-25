# MP4封面酿造台

一款为 MP4 视频添加封面的图形界面工具，支持 20+ 种视频格式，内置视频定帧截取功能。

## ✨ 功能特性

- 🎬 **多格式支持**：支持 MP4、MKV、AVI、MOV、WMV、FLV、WebM 等 20+ 种视频格式
- 🖼️ **封面嵌入**：一键将图片嵌入为视频封面，在资源管理器中可见
- 📷 **截取定帧**：内置视频帧提取器，支持精确到帧的画面截取
- 🔄 **智能去重**：自动移除旧封面后再嵌入新封面，避免多封面冲突
- 📅 **文件命名**：输出文件名自动添加时间戳，避免重名覆盖
- 🎨 **现代界面**：深色双栏布局，支持拖拽上传，界面简洁大方
- 💻 **跨平台**：Windows 10/11 可用

## 🚀 快速开始

### 下载 EXE（推荐）

如果你只是想快速使用，无需安装任何开发环境，直接从 [Releases](https://github.com/yourusername/GoodMp4Cover/releases) 页面下载打包好的 `MP4封面酿造台.exe`，双击即可运行。

### 命令行方式（极简版）

其实给视频加封面很简单，一行 ffmpeg 命令就能搞定：

```bash
ffmpeg -i 测试视频.mp4 -i 你的封面.jpg -map 0 -map 1 -c copy -c:v:1 mjpeg -disposition:v:1 attached_pic 完美封面视频.mp4
```

如果你熟悉命令行，这就是最直接高效的方式。本工具只是做了个图形界面，让操作更友好。

### 源码运行

如果你想自己编译或修改代码：

```bash
pip install -r requirements.txt
```

依赖清单：
- PyQt5 >= 5.15
- imageio-ffmpeg >= 0.5.0（自动管理 ffmpeg 二进制）

### 运行程序

```bash
python main.py
```

### 打包为 EXE

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icons/app_icon.ico --name="MP4封面酿造台" main.py
```

## 📖 使用说明

### 1. 选择视频
- 点击"选择视频"按钮，或直接拖拽视频文件到视频卡片
- 支持格式：`.mp4 .m4v .mov .mkv .avi .wmv .flv .f4v .webm .ts .m2ts .mpeg .mpg .vob .3gp .ogv` 等

### 2. 选择封面
- **方式一**：点击"选择封面"选择本地图片
- **方式二**：点击"截取定帧"从视频中截取画面
  - 支持播放/暂停、进度拖动
  - 前/后 5秒、1秒、5帧、1帧
  - 首帧、中间帧、尾帧快速跳转
  - 静音控制
  - 截图后自动应用为封面

### 3. 输出设置
- 默认输出到原视频同目录
- 文件名格式：`原视频名_带封面_YYYYMMDD_HHMMSS.mp4`
- 点击"浏览"可选择输出目录

### 4. 一键嵌入
- 点击"一键嵌入"开始处理
- 实时显示进度条
- 完成后自动提示

## ⚙️ 技术架构

```
┌─────────────────────────────────────────────────────┐
│                  PyQt5 图形界面                      │
│  ┌────────────┐  ┌─────────┐  ┌──────────────────┐ │
│  │  视频输入   │  │ 封面输入 │  │   输出预览区      │ │
│  │  + 定帧器  │  │ + 下载  │  │  + 路径 + 进度   │ │
│  └────────────┘  └─────────┘  └──────────────────┘ │
└─────────────────────────────────────────────────────┘
                        │
                        ▼
              ┌───────────────────┐
              │   ffmpeg 引擎     │
              │  (imageio-ffmpeg) │
              └───────────────────┘
```

## 📜 开源许可

### 本项目代码

本项目代码采用 **MIT License**，详见 [LICENSE](LICENSE)。

### FFmpeg 声明

本软件使用了 FFmpeg 多媒体框架，FFmpeg 遵循 **LGPL v2.1 及更高版本**（部分组件为 GPL v2+）许可。

- FFmpeg 官网：https://ffmpeg.org/
- FFmpeg 源码：https://ffmpeg.org/download.html
- FFmpeg 许可详情：https://ffmpeg.org/legal.html

本软件通过命令行方式调用 FFmpeg 二进制程序，属于动态调用，不包含对 FFmpeg 源码的修改。FFmpeg 的完整源代码可从其官方网站获取。

### FFmpeg 版权声明

```
FFmpeg is free software; you can redistribute it and/or
modify it under the terms of the GNU Lesser General Public
License as published by the Free Software Foundation; either
version 2.1 of the License, or (at your option) any later version.

FFmpeg is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
Lesser General Public License for more details.

You should have received a copy of the GNU Lesser General Public
License along with FFmpeg; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA
```

完整的 FFmpeg 许可证文本见 [FFMPEG_LICENSE.txt](FFMPEG_LICENSE.txt)。

## 📝 更新日志

### v1.0.0
- 初始版本发布
- 支持视频封面嵌入
- 内置视频定帧截取器
- 支持 20+ 种视频格式
- 自动移除旧封面
- 时间戳命名避免重名

## ⚠️ 关于 Issue 和 PR

抱歉，这个项目只是我个人的 Vibe Coding 产物，我并没有能力处理你们的 Issue 和 Pull Request。如果你遇到问题，建议自己查资料解决，或者直接使用命令行方式（上面有完整命令）。

## 关注我

**点赞 收藏 散会**

[快手](https://v.kuaishou.com/5eo8Cv)

[抖音]( https://v.douyin.com/CeiJMCp3o)

[小红书](https://www.xiaohongshu.com/user/profile/60ed03f7000000000100bf52)

[哔哩](https://b23.tv/jITjmL8)

![B站.png](qr/B站.png)![快手.png](qr/快手.png)![抖音.png](qr/抖音.png)![红书.png](qr/红书.png)![视频号.png](qr/视频号.png)
