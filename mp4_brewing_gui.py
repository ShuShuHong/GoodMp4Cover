"""
MP4封面酿造台 — 纯代码 PyQt5 GUI
风格：现代深色双栏布局，全部效果通过代码实现（无需图片资源）
依赖：pip install PyQt5
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QProgressBar, QFrame, QFileDialog,
    QSizePolicy, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QSize, QMimeData, QPoint, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import (
    QColor, QPainter, QPen, QBrush, QLinearGradient, QFont,
    QFontDatabase, QPixmap, QPainterPath, QIcon, QDragEnterEvent, QDropEvent
)


# ─────────────────────────────────────────────
#  全局颜色 / 尺寸常量
# ─────────────────────────────────────────────
BG_MAIN      = "#0f0f1a"   # 窗口背景
BG_CARD      = "#1a1b2e"   # 卡片背景
BG_CARD2     = "#16213e"   # 卡片次色
BORDER_COLOR = "#2a2d4a"   # 卡片边框
ACCENT_BLUE  = "#4f46e5"   # 主色蓝紫
ACCENT_BLUE2 = "#7c3aed"   # 渐变终点紫
ACCENT_GREEN = "#00e676"   # 输出绿
TEXT_PRIMARY = "#e8eaf6"   # 主文字
TEXT_SECOND  = "#7986cb"   # 次文字
TEXT_HINT    = "#4a5080"   # 提示文字
BTN_BLUE     = "#3d5afe"   # 普通蓝色按钮


def drop_shadow(widget, radius=20, color="#000000", opacity=0.6, dx=0, dy=4):
    """为控件添加阴影效果"""
    effect = QGraphicsDropShadowEffect(widget)
    c = QColor(color)
    c.setAlphaF(opacity)
    effect.setColor(c)
    effect.setBlurRadius(radius)
    effect.setOffset(dx, dy)
    widget.setGraphicsEffect(effect)
    return effect


# ─────────────────────────────────────────────
#  自定义：带圆角+边框+阴影的卡片容器
# ─────────────────────────────────────────────
class Card(QFrame):
    def __init__(self, parent=None, radius=16, bg=BG_CARD, border=BORDER_COLOR):
        super().__init__(parent)
        self._radius = radius
        self._bg = QColor(bg)
        self._border = QColor(border)
        self.setStyleSheet("background: transparent;")
        drop_shadow(self, radius=24, color="#000000", opacity=0.55, dx=0, dy=6)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(2, 2, -2, -2)
        path = QPainterPath()
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(),
                            self._radius, self._radius)
        # 填充背景
        painter.fillPath(path, QBrush(self._bg))
        # 绘制边框
        pen = QPen(self._border, 1.5)
        painter.setPen(pen)
        painter.drawPath(path)
        painter.end()


# ─────────────────────────────────────────────
#  自定义：拖拽上传区
# ─────────────────────────────────────────────
class DropZone(QLabel):
    fileDropped = pyqtSignal(str)

    def __init__(self, hint="拖拽或点击选择文件", icon_char="▶", parent=None):
        super().__init__(parent)
        self._hint = hint
        self._icon_char = icon_char
        self._hovering = False
        self.setAcceptDrops(True)
        self.setMinimumHeight(130)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # 背景
        bg_color = QColor("#1e2040") if self._hovering else QColor("#161830")
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, 10, 10)
        painter.fillPath(path, QBrush(bg_color))

        # 虚线边框
        border_color = QColor(ACCENT_BLUE) if self._hovering else QColor(BORDER_COLOR)
        pen = QPen(border_color, 1.5, Qt.DashLine)
        pen.setDashPattern([6, 4])
        painter.setPen(pen)
        painter.drawRoundedRect(3, 3, w - 6, h - 6, 9, 9)

        # 图标字符（大号）
        icon_font = QFont("Segoe UI Symbol", 28)
        painter.setFont(icon_font)
        painter.setPen(QColor(TEXT_SECOND))
        icon_rect = self.rect().adjusted(0, 10, 0, -30)
        painter.drawText(icon_rect, Qt.AlignHCenter | Qt.AlignVCenter, self._icon_char)

        # 提示文字
        hint_font = QFont("Microsoft YaHei", 9)
        painter.setFont(hint_font)
        painter.setPen(QColor(TEXT_HINT))
        hint_rect = self.rect().adjusted(0, h // 2 + 10, 0, 0)
        painter.drawText(hint_rect, Qt.AlignHCenter | Qt.AlignTop, self._hint)

        painter.end()

    def enterEvent(self, event):
        self._hovering = True
        self.update()

    def leaveEvent(self, event):
        self._hovering = False
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.fileDropped.emit("")  # 空字符串触发文件对话框

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._hovering = True
            self.update()

    def dragLeaveEvent(self, event):
        self._hovering = False
        self.update()

    def dropEvent(self, event: QDropEvent):
        self._hovering = False
        self.update()
        urls = event.mimeData().urls()
        if urls:
            self.fileDropped.emit(urls[0].toLocalFile())


# ─────────────────────────────────────────────
#  自定义：输出预览区（带绿色发光边框）
# ─────────────────────────────────────────────
class OutputPreview(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(160)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._pixmap = None

    def setPreviewPixmap(self, pixmap: QPixmap):
        self._pixmap = pixmap
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # 背景
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, 10, 10)
        painter.fillPath(path, QBrush(QColor("#0d1117")))

        if self._pixmap:
            scaled = self._pixmap.scaled(w - 8, h - 8, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (w - scaled.width()) // 2
            y = (h - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        else:
            # 占位图标
            painter.setPen(QColor(TEXT_HINT))
            font = QFont("Segoe UI Symbol", 32)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignCenter, "🎬")
            font2 = QFont("Microsoft YaHei", 9)
            painter.setFont(font2)
            painter.setPen(QColor(TEXT_HINT))
            hint_rect = self.rect().adjusted(0, h // 2 + 10, 0, 0)
            painter.drawText(hint_rect, Qt.AlignHCenter | Qt.AlignTop, "输出预览")

        # 绿色发光边框（三层叠加模拟发光）
        glow_colors = [
            (QColor(0, 230, 118, 30), 3.5),
            (QColor(0, 230, 118, 80), 2.0),
            (QColor(0, 230, 118, 200), 1.2),
        ]
        for color, width in glow_colors:
            pen = QPen(color, width)
            painter.setPen(pen)
            painter.drawRoundedRect(int(width), int(width),
                                    int(w - width * 2), int(h - width * 2), 9, 9)
        painter.end()


# ─────────────────────────────────────────────
#  自定义：渐变主按钮
# ─────────────────────────────────────────────
class GradientButton(QPushButton):
    def __init__(self, text, parent=None,
                 color1=ACCENT_BLUE, color2=ACCENT_BLUE2,
                 radius=12, font_size=15):
        super().__init__(text, parent)
        self._c1 = QColor(color1)
        self._c2 = QColor(color2)
        self._radius = radius
        self._font_size = font_size
        self._pressed = False
        self._hovered = False
        self.setMinimumHeight(48)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("background: transparent; border: none;")
        drop_shadow(self, radius=18, color=color1, opacity=0.45, dx=0, dy=4)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        grad = QLinearGradient(0, 0, w, 0)
        if self._pressed:
            c1 = self._c1.darker(120)
            c2 = self._c2.darker(120)
        elif self._hovered:
            c1 = self._c1.lighter(115)
            c2 = self._c2.lighter(115)
        else:
            c1, c2 = self._c1, self._c2
        grad.setColorAt(0, c1)
        grad.setColorAt(1, c2)

        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, self._radius, self._radius)
        painter.fillPath(path, QBrush(grad))

        font = QFont("Microsoft YaHei", self._font_size, QFont.Bold)
        painter.setFont(font)
        painter.setPen(QColor("#ffffff"))
        painter.drawText(self.rect(), Qt.AlignCenter, self.text())
        painter.end()

    def enterEvent(self, e):
        self._hovered = True
        self.update()

    def leaveEvent(self, e):
        self._hovered = False
        self.update()

    def mousePressEvent(self, e):
        self._pressed = True
        self.update()
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._pressed = False
        self.update()
        super().mouseReleaseEvent(e)


# ─────────────────────────────────────────────
#  自定义：次级按钮（描边风格）
# ─────────────────────────────────────────────
class OutlineButton(QPushButton):
    def __init__(self, text, parent=None, color=TEXT_SECOND, radius=10):
        super().__init__(text, parent)
        self._color = QColor(color)
        self._radius = radius
        self._hovered = False
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("background: transparent; border: none;")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        bg = QColor("#1e2040") if self._hovered else QColor("#161830")
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, self._radius, self._radius)
        painter.fillPath(path, QBrush(bg))

        pen = QPen(self._color, 1.5)
        painter.setPen(pen)
        painter.drawPath(path)

        font = QFont("Microsoft YaHei", 11, QFont.Bold)
        painter.setFont(font)
        painter.setPen(self._color)
        painter.drawText(self.rect(), Qt.AlignCenter, self.text())
        painter.end()

    def enterEvent(self, e):
        self._hovered = True
        self.update()

    def leaveEvent(self, e):
        self._hovered = False
        self.update()


# ─────────────────────────────────────────────
#  自定义：进度条
# ─────────────────────────────────────────────
class StyledProgressBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self.setFixedHeight(8)

    def setValue(self, v):
        self._value = max(0, min(100, v))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # 轨道
        track = QPainterPath()
        track.addRoundedRect(0, 0, w, h, h / 2, h / 2)
        painter.fillPath(track, QBrush(QColor("#1e2040")))

        # 填充
        if self._value > 0:
            fill_w = int(w * self._value / 100)
            grad = QLinearGradient(0, 0, fill_w, 0)
            grad.setColorAt(0, QColor(ACCENT_BLUE))
            grad.setColorAt(1, QColor(ACCENT_BLUE2))
            fill = QPainterPath()
            fill.addRoundedRect(0, 0, fill_w, h, h / 2, h / 2)
            painter.fillPath(fill, QBrush(grad))
        painter.end()


# ─────────────────────────────────────────────
#  输入区块（视频 / 封面）
# ─────────────────────────────────────────────
class InputBlock(QWidget):
    fileSelected = pyqtSignal(str)

    def __init__(self, title, icon, hint, file_filter, parent=None):
        super().__init__(parent)
        self._filter = file_filter
        self._file_path = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 卡片
        card = Card(radius=14)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 16)
        card_layout.setSpacing(10)

        # 标题行
        title_row = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"color: {ACCENT_BLUE}; font-size: 16px; background: transparent;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 13px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        title_row.addWidget(icon_lbl)
        title_row.addWidget(title_lbl)
        title_row.addStretch()
        card_layout.addLayout(title_row)

        # 拖拽区
        self.drop_zone = DropZone(hint=hint, icon_char=icon, parent=card)
        self.drop_zone.fileDropped.connect(self._on_file)
        card_layout.addWidget(self.drop_zone)

        # 文件名徽章
        self.name_badge = QLabel("未选择文件")
        self.name_badge.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 10px; font-family: 'Microsoft YaHei';"
            f" background: transparent; padding: 2px 0;"
        )
        self.name_badge.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(self.name_badge)

        # 选择按钮
        self.select_btn = QPushButton(f"  选择{title}")
        self.select_btn.setMinimumHeight(38)
        self.select_btn.setCursor(Qt.PointingHandCursor)
        self.select_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BTN_BLUE};
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
                font-family: 'Microsoft YaHei';
            }}
            QPushButton:hover  {{ background-color: #5c6fff; }}
            QPushButton:pressed {{ background-color: #2d46d6; }}
        """)
        self.select_btn.clicked.connect(self._open_dialog)
        card_layout.addWidget(self.select_btn)

        layout.addWidget(card)

    def _open_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择文件", "", self._filter)
        if path:
            self._set_file(path)

    def _on_file(self, path):
        if path:
            self._set_file(path)
        else:
            self._open_dialog()

    def _set_file(self, path):
        self._file_path = path
        name = path.split("/")[-1].split("\\")[-1]
        self.name_badge.setText(name)
        self.name_badge.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 10px; font-family: 'Microsoft YaHei';"
            f" background: transparent; padding: 2px 0;"
        )
        self.fileSelected.emit(path)

    def get_path(self):
        return self._file_path

    def clear(self):
        self._file_path = ""
        self.name_badge.setText("未选择文件")
        self.name_badge.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 10px; font-family: 'Microsoft YaHei';"
            f" background: transparent; padding: 2px 0;"
        )


# ─────────────────────────────────────────────
#  主窗口
# ─────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MP4封面酿造台")
        self.setMinimumSize(920, 620)
        self.resize(960, 660)

        # 窗口背景色
        self.setStyleSheet(f"QMainWindow {{ background-color: {BG_MAIN}; }}")

        central = QWidget()
        central.setStyleSheet(f"background-color: {BG_MAIN};")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(28, 20, 28, 20)
        root.setSpacing(18)

        # ── 标题区 ──────────────────────────────
        title_row = QHBoxLayout()
        title_row.setAlignment(Qt.AlignCenter)

        robot_lbl = QLabel("🤖")
        robot_lbl.setStyleSheet("font-size: 28px; background: transparent;")

        title_lbl = QLabel("MP4封面酿造台")
        title_lbl.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 26px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )

        sub_lbl = QLabel("视频封面嵌入工具")
        sub_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 11px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        title_row.addWidget(robot_lbl)
        title_row.addSpacing(10)
        title_row.addLayout(title_col)
        root.addLayout(title_row)

        # ── 主内容区（左60% + 右40%）────────────
        content_row = QHBoxLayout()
        content_row.setSpacing(16)

        # 左栏：视频输入 + 封面输入
        left_col = QVBoxLayout()
        left_col.setSpacing(14)

        self.video_block = InputBlock(
            title="视频", icon="🎬",
            hint="拖拽或点击选择视频文件",
            file_filter="视频文件 (*.mp4 *.mkv *.avi *.mov *.wmv)"
        )
        self.cover_block = InputBlock(
            title="封面", icon="🖼",
            hint="拖拽或点击选择封面图片",
            file_filter="图片文件 (*.jpg *.jpeg *.png *.bmp *.webp)"
        )
        left_col.addWidget(self.video_block)
        left_col.addWidget(self.cover_block)

        # 右栏：输出设置
        right_card = Card(radius=14)
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(16, 14, 16, 16)
        right_layout.setSpacing(12)

        # 右栏标题
        out_title_row = QHBoxLayout()
        out_icon = QLabel("⚙")
        out_icon.setStyleSheet(f"color: {ACCENT_BLUE}; font-size: 16px; background: transparent;")
        out_title = QLabel("输出设置")
        out_title.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 13px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        out_title_row.addWidget(out_icon)
        out_title_row.addWidget(out_title)
        out_title_row.addStretch()
        right_layout.addLayout(out_title_row)

        # 输出预览
        preview_lbl = QLabel("输出预览")
        preview_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 11px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(preview_lbl)

        self.preview = OutputPreview()
        drop_shadow(self.preview, radius=16, color=ACCENT_GREEN, opacity=0.25, dx=0, dy=0)
        right_layout.addWidget(self.preview)

        # 输出路径
        path_lbl = QLabel("输出路径")
        path_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 11px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(path_lbl)

        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("选择输出文件夹...")
        self.path_input.setReadOnly(True)
        self.path_input.setMinimumHeight(36)
        self.path_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: #161830;
                color: {TEXT_PRIMARY};
                border: 1.5px solid {BORDER_COLOR};
                border-radius: 8px;
                font-size: 11px;
                font-family: 'Microsoft YaHei';
                padding: 0 10px;
            }}
            QLineEdit:focus {{ border-color: {ACCENT_BLUE}; }}
        """)
        browse_btn = QPushButton("📁")
        browse_btn.setFixedSize(36, 36)
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #1e2040;
                color: {TEXT_SECOND};
                border: 1.5px solid {BORDER_COLOR};
                border-radius: 8px;
                font-size: 16px;
            }}
            QPushButton:hover {{ background-color: #2a2d50; border-color: {ACCENT_BLUE}; }}
        """)
        browse_btn.clicked.connect(self._browse_output)
        path_row.addWidget(self.path_input)
        path_row.addWidget(browse_btn)
        right_layout.addLayout(path_row)

        right_layout.addStretch()

        # 进度区
        prog_lbl = QLabel("处理进度")
        prog_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 11px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(prog_lbl)

        prog_row = QHBoxLayout()
        self.progress = StyledProgressBar()
        self.pct_lbl = QLabel("0%")
        self.pct_lbl.setFixedWidth(36)
        self.pct_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.pct_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 11px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        prog_row.addWidget(self.progress)
        prog_row.addWidget(self.pct_lbl)
        right_layout.addLayout(prog_row)

        self.status_lbl = QLabel("准备就绪")
        self.status_lbl.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 10px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(self.status_lbl)

        # 一键嵌入按钮
        self.embed_btn = GradientButton(
            "🔧  一键嵌入",
            color1=ACCENT_BLUE, color2=ACCENT_BLUE2,
            radius=12, font_size=14
        )
        self.embed_btn.setMinimumHeight(50)
        self.embed_btn.clicked.connect(self._on_embed)
        right_layout.addWidget(self.embed_btn)

        # 清空按钮
        self.clear_btn = OutlineButton("清空所有", color=TEXT_SECOND, radius=10)
        self.clear_btn.setMinimumHeight(36)
        self.clear_btn.clicked.connect(self._on_clear)
        right_layout.addWidget(self.clear_btn)

        # 组装左右栏
        content_row.addLayout(left_col, stretch=6)
        content_row.addWidget(right_card, stretch=4)
        root.addLayout(content_row)

    # ── 槽函数 ──────────────────────────────────
    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.path_input.setText(folder)

    def _on_embed(self):
        video = self.video_block.get_path()
        cover = self.cover_block.get_path()
        out_dir = self.path_input.text()

        if not video:
            self.status_lbl.setText("⚠ 请先选择视频文件")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 10px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return
        if not cover:
            self.status_lbl.setText("⚠ 请先选择封面图片")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 10px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return
        if not out_dir:
            self.status_lbl.setText("⚠ 请先选择输出文件夹")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 10px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return

        # 此处接入实际处理逻辑（ffmpeg 等）
        self.status_lbl.setText("处理中...")
        self.status_lbl.setStyleSheet(
            f"color: {ACCENT_BLUE}; font-size: 10px; font-family: 'Microsoft YaHei'; background: transparent;"
        )
        self._set_progress(50)  # 示例

    def _on_clear(self):
        self.video_block.clear()
        self.cover_block.clear()
        self.path_input.clear()
        self.preview.setPreviewPixmap(None)
        self._set_progress(0)
        self.status_lbl.setText("准备就绪")
        self.status_lbl.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 10px; font-family: 'Microsoft YaHei'; background: transparent;"
        )

    def _set_progress(self, value: int):
        self.progress.setValue(value)
        self.pct_lbl.setText(f"{value}%")


# ─────────────────────────────────────────────
#  入口
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 全局字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
