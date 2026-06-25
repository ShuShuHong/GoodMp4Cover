# MP4封面酿造台 — PyQt5 控件实现指导意见

> 本文档面向编程智能体，依据"方案C（像素艺术酿造台风格）"参考图，逐区域说明应使用的 PyQt5 控件、布局管理器及样式策略。

---

## 一、整体窗口结构

| 属性 | 建议值 |
|------|--------|
| 基类 | `QMainWindow` 或 `QWidget` |
| 固定尺寸 | `setFixedSize(900, 600)` 或允许最小尺寸 `setMinimumSize(800, 550)` |
| 窗口标题 | `setWindowTitle("MP4封面酿造台")` |
| 背景色 | 通过 `setStyleSheet("QWidget { background-color: #1c1c1c; }")` 设置深色石块底色 |
| 像素字体 | 使用 `QFontDatabase.addApplicationFont()` 加载像素字体（如 Unifont 或 Press Start 2P），或退而使用 `"Consolas"` / `"Courier New"` 加粗模拟 |

**顶层布局：** 使用 `QVBoxLayout` 作为主布局，从上到下依次放置：
1. 标题栏区域
2. 主内容区域（三列）
3. 底部状态栏区域

---

## 二、标题栏区域

**控件：** `QHBoxLayout` 内嵌以下子控件：

- `QLabel`（图标）：加载机器人像素图 `setPixmap(QPixmap("icon.png").scaled(32, 32, Qt.KeepAspectRatio, Qt.FastTransformation))`
- `QLabel`（标题文字）：文本 `"MP4封面酿造台"`，样式设置金黄色像素风格字体

```python
title_label.setStyleSheet("""
    QLabel {
        color: #FFD700;
        font-family: 'Consolas';
        font-size: 22px;
        font-weight: bold;
        letter-spacing: 2px;
    }
""")
```

**外层容器：** `QFrame`，设置深棕色背景 `#2a1f0e`，底部加 2px 石块纹理分隔线。

---

## 三、主内容区域（三列布局）

使用 `QHBoxLayout` 横向排列三个区域，比例建议为 **3 : 4 : 3**（左输入 : 中装置 : 右输出），通过 `setStretch()` 控制。

```python
main_layout = QHBoxLayout()
main_layout.addWidget(left_panel,   stretch=3)
main_layout.addWidget(center_panel, stretch=4)
main_layout.addWidget(right_panel,  stretch=3)
```

---

### 3.1 左侧输入面板（视频 + 封面）

**容器：** `QVBoxLayout`，内含两个独立的"物品槽卡片"，两者之间加 `addSpacing(12)`。

每个"物品槽卡片"结构如下，使用 `QFrame` 作为卡片容器：

```
QFrame (卡片)
├── QLabel         — 区块标题（"视频" / "封面"），金黄色像素字体
├── DropZoneLabel  — 自定义拖拽区（见下方说明）
├── QLabel         — 文件名显示，灰色小字
└── QPushButton    — "选择文件" 按钮
```

**拖拽区 `DropZoneLabel`：** 继承 `QLabel`，重写以下方法：
- `dragEnterEvent`：接受 `mimeData().hasUrls()` 为真的拖拽事件
- `dropEvent`：提取 `event.mimeData().urls()[0].toLocalFile()` 获取文件路径
- `paintEvent`：绘制虚线边框（使用 `QPainter` + `QPen(Qt.DashLine)`）和居中图标

```python
# 拖拽区样式（通过 setStyleSheet）
drop_zone.setStyleSheet("""
    QLabel {
        background-color: #2a2a2a;
        border: 2px dashed #666666;
        border-radius: 4px;
        min-height: 120px;
    }
    QLabel:hover {
        border-color: #FFD700;
        background-color: #333333;
    }
""")
drop_zone.setAcceptDrops(True)
drop_zone.setAlignment(Qt.AlignCenter)
```

**"选择文件"按钮：** `QPushButton`，点击后调用 `QFileDialog.getOpenFileName()`。

```python
btn.setStyleSheet("""
    QPushButton {
        background-color: #4a4a3a;
        color: #FFD700;
        border: 2px solid #888866;
        border-radius: 2px;
        font-family: 'Consolas';
        font-weight: bold;
        padding: 6px 12px;
    }
    QPushButton:hover  { background-color: #5a5a4a; border-color: #FFD700; }
    QPushButton:pressed { background-color: #3a3a2a; }
""")
```

**卡片 `QFrame` 样式：**

```python
card.setStyleSheet("""
    QFrame {
        background-color: #2d2d2d;
        border: 3px solid #555544;
        border-radius: 4px;
    }
""")
```

---

### 3.2 中间酿造台装置面板

**容器：** `QVBoxLayout` + `QHBoxLayout` 组合，实现"+" 符号、酿造台图像、"→" 箭头的排列。

推荐结构：

```
QVBoxLayout (center_panel)
├── QLabel ("+")          — 金黄色大号像素字体，居中
├── QLabel (酿造台图片)    — 加载像素艺术酿造台 PNG，居中对齐
│                            setPixmap + setAlignment(Qt.AlignCenter)
└── QLabel ("→")          — 金黄色大号像素字体，居中
```

酿造台图片建议预先准备一张像素风格的酿造台 PNG（透明背景），通过以下方式加载并缩放：

```python
brewing_img = QLabel()
pixmap = QPixmap("assets/brewing_stand.png")
brewing_img.setPixmap(pixmap.scaled(160, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
brewing_img.setAlignment(Qt.AlignCenter)
```

若要实现**气泡动画效果**，可使用 `QTimer` + `QPropertyAnimation` 驱动自定义 `QWidget` 上的粒子绘制（`paintEvent` + `QPainter`），每帧更新气泡 Y 坐标。

---

### 3.3 右侧输出面板

**容器：** `QVBoxLayout`，内含：

```
QFrame (输出卡片)
├── QLabel ("输出")        — 绿色像素字体标题 (#00FF44)
├── OutputPreviewLabel    — 输出预览区（带绿色发光边框）
├── QLabel ("输出路径")    — 灰色小标签
├── QHBoxLayout
│   ├── QLineEdit         — 路径输入框（只读或可编辑）
│   └── QPushButton       — "浏览" 按钮
```

**输出预览区 `OutputPreviewLabel`：** 继承 `QLabel`，重写 `paintEvent` 绘制绿色像素发光边框（多层 `QPen`，颜色从 `#00FF44` 到 `#004400` 由外向内渐变，模拟发光效果）。默认显示一个像素风格的药水瓶图标。

```python
preview_label.setStyleSheet("""
    QLabel {
        background-color: #1a1a1a;
        border: 3px solid #00FF44;
        min-height: 150px;
    }
""")
```

**路径输入框：**

```python
path_input.setStyleSheet("""
    QLineEdit {
        background-color: #1e1e1e;
        color: #cccccc;
        border: 2px solid #555544;
        border-radius: 2px;
        font-family: 'Consolas';
        font-size: 11px;
        padding: 4px 6px;
    }
    QLineEdit:focus { border-color: #FFD700; }
""")
```

---

## 四、底部状态栏区域

**容器：** `QFrame`（深色底栏背景 `#111111`）+ `QHBoxLayout`，从左到右依次排列：

```
QHBoxLayout (bottom_bar)
├── QLabel ("准备就绪")    — 状态文字，白色像素字体
├── QProgressBar          — 进度条（绿色像素风格）
├── QPushButton ("🔧 一键嵌入")  — 主操作按钮，金橙色
└── QPushButton ("清空")         — 次操作按钮，石灰色
```

**进度条样式（关键）：**

```python
progress_bar.setStyleSheet("""
    QProgressBar {
        background-color: #2a2a2a;
        border: 2px solid #555544;
        border-radius: 2px;
        height: 20px;
        text-align: center;
        color: #ffffff;
        font-family: 'Consolas';
    }
    QProgressBar::chunk {
        background-color: #00cc44;
        /* 像素分段效果：用 margin 模拟格子 */
        margin: 1px;
    }
""")
progress_bar.setRange(0, 100)
progress_bar.setValue(0)
progress_bar.setFormat("%p%")
```

**"一键嵌入"主按钮：**

```python
embed_btn.setStyleSheet("""
    QPushButton {
        background-color: #c87800;
        color: #ffffff;
        border: 3px solid #ffaa00;
        border-radius: 3px;
        font-family: 'Consolas';
        font-size: 16px;
        font-weight: bold;
        padding: 10px 30px;
        min-width: 160px;
    }
    QPushButton:hover  { background-color: #e08800; }
    QPushButton:pressed {
        background-color: #a06000;
        border-color: #cc8800;
        /* 模拟像素按下效果：向右下偏移 */
        padding: 11px 29px 9px 31px;
    }
    QPushButton:disabled { background-color: #555555; color: #888888; border-color: #444444; }
""")
```

**"清空"次按钮：**

```python
clear_btn.setStyleSheet("""
    QPushButton {
        background-color: #3a3a3a;
        color: #cccccc;
        border: 3px solid #666655;
        border-radius: 3px;
        font-family: 'Consolas';
        font-size: 14px;
        font-weight: bold;
        padding: 10px 20px;
        min-width: 80px;
    }
    QPushButton:hover  { background-color: #4a4a4a; border-color: #888877; }
    QPushButton:pressed { background-color: #2a2a2a; }
""")
```

---

## 五、全局像素风格要点

| 要点 | 实现方式 |
|------|----------|
| **石块纹理背景** | 使用 `QPalette` 设置 `BrushRole` 为平铺纹理图，或在 `paintEvent` 中用 `painter.drawTiledPixmap()` 绘制 |
| **像素字体** | 优先加载 `Press Start 2P`（Google Fonts 免费）或 `Unifont`；退而使用 `Consolas Bold` |
| **边框风格** | 所有 `QFrame` / `QLabel` 边框使用 `border: 2px solid` 或 `3px solid`，`border-radius` 不超过 4px，保持方正感 |
| **颜色体系** | 背景 `#1c1c1c`，卡片 `#2d2d2d`，金色强调 `#FFD700`，绿色输出 `#00FF44`，橙色主按钮 `#c87800` |
| **图标资源** | 所有图标使用像素艺术风格 PNG（建议 32×32 或 64×64），通过 `QPixmap.scaled(Qt.FastTransformation)` 保持锯齿感 |
| **禁用抗锯齿** | 像素图标缩放使用 `Qt.FastTransformation` 而非 `Qt.SmoothTransformation`，保留像素风格 |

---

## 六、推荐控件清单汇总

| 区域 | 控件 |
|------|------|
| 主窗口 | `QMainWindow` / `QWidget` |
| 布局 | `QVBoxLayout`, `QHBoxLayout` |
| 标题文字 | `QLabel` |
| 拖拽上传区 | 自定义 `QLabel`（重写 `dragEnterEvent`, `dropEvent`, `paintEvent`） |
| 文件名显示 | `QLabel` |
| 选择文件按钮 | `QPushButton` + `QFileDialog.getOpenFileName()` |
| 酿造台图片 | `QLabel` + `QPixmap` |
| 气泡动画（可选） | 自定义 `QWidget` + `QTimer` + `QPainter` |
| 输出预览区 | 自定义 `QLabel`（重写 `paintEvent` 绘制发光边框） |
| 输出路径输入 | `QLineEdit`（只读）+ `QPushButton` + `QFileDialog.getExistingDirectory()` |
| 进度条 | `QProgressBar` |
| 状态文字 | `QLabel` |
| 主操作按钮 | `QPushButton` |
| 次操作按钮 | `QPushButton` |
| 卡片容器 | `QFrame` |
