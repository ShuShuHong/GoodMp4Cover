# MP4封面酿造台 v1.0.0

一款为 MP4 视频添加封面的图形界面工具，支持 20+ 种视频格式，内置视频定帧截取功能。

## 🎯 功能亮点

- **多格式支持**：MP4、MKV、AVI、MOV、WMV、FLV、WebM 等 20+ 种视频格式
- **封面嵌入**：一键将图片嵌入为视频封面，在资源管理器中可见
- **截取定帧**：内置视频帧提取器，支持精确到帧的画面截取
- **智能去重**：自动移除旧封面后再嵌入新封面，避免多封面冲突
- **文件命名**：输出文件名自动添加时间戳，避免重名覆盖
- **现代界面**：深色双栏布局，支持拖拽上传

## 📦 下载

直接下载打包好的 EXE，无需安装任何依赖：

- **MP4封面酿造台.exe** - 单文件，双击即可运行

## 🖥️ 系统要求

- Windows 10 / 11
- 无需安装 ffmpeg（内置）

## 📖 使用方式

### 方式一：图形界面（推荐）

1. 双击 `MP4封面酿造台.exe`
2. 选择视频文件
3. 选择封面图片（或从视频截取）
4. 点击"一键嵌入"

### 方式二：命令行

如果你熟悉 CLI，一行命令搞定：

```bash
ffmpeg -i 测试视频.mp4 -i 你的封面.jpg -map 0 -map 1 -c copy -c:v:1 mjpeg -disposition:v:1 attached_pic 完美封面视频.mp4
```

## 📷 界面预览

![界面预览](https://github.com/ShuShuHong/GoodMp4Cover/assets/xxx/xxx)

## 📜 开源许可

- 本项目代码：MIT License
- FFmpeg：LGPL v2.1+（通过 imageio-ffmpeg 自动管理）

## ⚠️ 说明

这是一个个人 Vibe Coding 项目，作者没有能力处理 Issue 和 PR。如果你遇到问题，建议自行解决或使用命令行方式。

## 📧 关注我

[快手](https://v.kuaishou.com/5eo8Cv) | [抖音](https://v.douyin.com/CeiJMCp3o) | [小红书](https://www.xiaohongshu.com/user/profile/60ed03f7000000000100bf52) | [哔哩](https://b23.tv/jITjmL8)
