import sys
import os
import subprocess
import re

try:
    from imageio_ffmpeg import get_ffmpeg_exe
except ImportError:
    get_ffmpeg_exe = None

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QProgressBar, QFrame, QFileDialog,
    QSizePolicy, QGraphicsDropShadowEffect, QMessageBox, QDialog, QSlider
)
from PyQt5.QtCore import Qt, QSize, QMimeData, QPoint, QRect, pyqtSignal, QPropertyAnimation, QEasingCurve, QThread, QTimer
from PyQt5.QtGui import (
    QColor, QPainter, QPen, QBrush, QLinearGradient, QFont,
    QFontDatabase, QPixmap, QPainterPath, QIcon
)
from datetime import datetime
import tempfile

BG_MAIN      = "#0f0f1a"
BG_CARD      = "#1a1b2e"
BG_CARD2     = "#16213e"
BORDER_COLOR = "#2a2d4a"
ACCENT_BLUE  = "#4f46e5"
ACCENT_BLUE2 = "#7c3aed"
ACCENT_GREEN = "#00e676"
TEXT_PRIMARY = "#e8eaf6"
TEXT_SECOND  = "#7986cb"
TEXT_HINT    = "#4a5080"
BTN_BLUE     = "#3d5afe"


def drop_shadow(widget, radius=20, color="#000000", opacity=0.6, dx=0, dy=4):
    effect = QGraphicsDropShadowEffect(widget)
    c = QColor(color)
    c.setAlphaF(opacity)
    effect.setColor(c)
    effect.setBlurRadius(radius)
    effect.setOffset(dx, dy)
    widget.setGraphicsEffect(effect)
    return effect


def get_resource_path(filename):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    candidate = os.path.join(base, filename)
    if os.path.exists(candidate):
        return candidate
    candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    return candidate


def get_video_thumbnail(video_path, ffmpeg_path):
    try:
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, f"video_thumb_{int(datetime.now().timestamp() * 1000)}.jpg")

        seek_times = ["30", "10", "5", "1", "0"]
        for seek_time in seek_times:
            cmd = [
                ffmpeg_path,
                '-ss', seek_time,
                '-i', video_path,
                '-vframes', '1',
                '-q:v', '2',
                '-y',
                '-an',
                temp_file
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
                timeout=15
            )

            if result.returncode == 0 and os.path.exists(temp_file) and os.path.getsize(temp_file) > 0:
                break

        if os.path.exists(temp_file) and os.path.getsize(temp_file) > 0:
            pixmap = QPixmap(temp_file)
            try:
                os.remove(temp_file)
            except:
                pass
            if not pixmap.isNull():
                return pixmap
        return None
    except Exception as e:
        print(f"缩略图提取失败: {e}")
        return None


class QrPopup(QWidget):
    def __init__(self, pixmap, parent=None):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._pixmap = pixmap
        self.resize(260, 260)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 14, 14)
        painter.fillPath(path, QBrush(QColor("#1a1b2e")))
        pen = QPen(QColor("#4f46e5"), 2)
        painter.setPen(pen)
        painter.drawPath(path)
        if self._pixmap and not self._pixmap.isNull():
            pw = self.width() - 20
            ph = self.height() - 20
            scaled = self._pixmap.scaled(pw, ph, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        painter.end()


class AvatarButton(QLabel):
    def __init__(self, avatar_path, qr_path, size=96, parent=None):
        super().__init__(parent)
        self._size = size
        self._avatar_path = avatar_path
        self._qr_path = qr_path
        self._qr_window = None
        self._qr_pixmap = None
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self._load_avatar()
        self._load_qr()

    def _load_avatar(self):
        if not os.path.exists(self._avatar_path):
            return
        source = QPixmap(self._avatar_path)
        if source.isNull():
            return
        scaled = source.scaled(
            self._size, self._size,
            Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
        )
        rounded = QPixmap(self._size, self._size)
        rounded.fill(Qt.transparent)
        painter = QPainter(rounded)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addEllipse(0, 0, self._size, self._size)
        painter.setClipPath(path)
        painter.drawPixmap(
            (self._size - scaled.width()) // 2,
            (self._size - scaled.height()) // 2,
            scaled
        )
        painter.end()
        self.setPixmap(rounded)

    def _load_qr(self):
        if not os.path.exists(self._qr_path):
            return
        source = QPixmap(self._qr_path)
        if not source.isNull():
            self._qr_pixmap = source.scaled(
                240, 240, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )

    def enterEvent(self, event):
        if self._qr_pixmap is None:
            return
        if self._qr_window is None:
            self._qr_window = QrPopup(self._qr_pixmap)
        anchor = self.mapToGlobal(QPoint(self._size // 2, self._size))
        x = anchor.x() - 130
        y = anchor.y() + 10
        screen = self.screen().availableGeometry()
        if x + 260 > screen.right():
            x = screen.right() - 268
        if x < screen.left():
            x = screen.left() + 8
        if y + 260 > screen.bottom():
            y = anchor.y() - 270
        self._qr_window.move(x, y)
        self._qr_window.show()

    def leaveEvent(self, event):
        if self._qr_window is not None:
            self._qr_window.hide()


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
        painter.fillPath(path, QBrush(self._bg))
        pen = QPen(self._border, 1.5)
        painter.setPen(pen)
        painter.drawPath(path)
        painter.end()


class DropZone(QLabel):
    fileDropped = pyqtSignal(str)

    def __init__(self, hint="拖拽或点击选择文件", icon_char="▶", parent=None):
        super().__init__(parent)
        self._hint = hint
        self._icon_char = icon_char
        self._hovering = False
        self._preview_pixmap = None
        self._file_name = ""
        self.setAcceptDrops(True)
        self.setMinimumHeight(160)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

    def setPreviewPixmap(self, pixmap):
        self._preview_pixmap = pixmap
        self.update()

    def clearPreview(self):
        self._preview_pixmap = None
        self._file_name = ""
        self.update()

    def setFileName(self, name):
        self._file_name = name
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        bg_color = QColor("#1e2040") if self._hovering else QColor("#161830")
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, 10, 10)
        painter.fillPath(path, QBrush(bg_color))

        border_color = QColor(ACCENT_BLUE) if self._hovering else QColor(BORDER_COLOR)
        pen = QPen(border_color, 2, Qt.DashLine)
        pen.setDashPattern([8, 5])
        painter.setPen(pen)
        painter.drawRoundedRect(4, 4, w - 8, h - 8, 8, 8)

        if self._preview_pixmap and not self._preview_pixmap.isNull():
            scaled = self._preview_pixmap.scaled(w - 20, h - 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (w - scaled.width()) // 2
            y = 20
            painter.drawPixmap(x, y, scaled)

            if self._file_name:
                font = QFont("Microsoft YaHei", 20, QFont.Bold)
                painter.setFont(font)
                text_rect = QRect(10, h - 45, w - 20, 30)
                painter.setPen(QColor(0, 0, 0, 180))
                painter.drawText(text_rect.adjusted(2, 2, 2, 2), Qt.AlignCenter, self._file_name)
                painter.setPen(QColor(255, 255, 255))
                painter.drawText(text_rect, Qt.AlignCenter, self._file_name)
        else:
            icon_font = QFont("Segoe UI Symbol", 64)
            painter.setFont(icon_font)
            painter.setPen(QColor(TEXT_SECOND))
            icon_rect = self.rect().adjusted(0, -30, 0, -80)
            painter.drawText(icon_rect, Qt.AlignHCenter | Qt.AlignVCenter, self._icon_char)

            hint_font = QFont("Microsoft YaHei", 20)
            painter.setFont(hint_font)
            painter.setPen(QColor(TEXT_HINT))
            hint_rect = self.rect().adjusted(0, h // 2 - 30, 0, 0)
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
            self.fileDropped.emit("")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._hovering = True
            self.update()

    def dragLeaveEvent(self, event):
        self._hovering = False
        self.update()

    def dropEvent(self, event):
        self._hovering = False
        self.update()
        urls = event.mimeData().urls()
        if urls:
            self.fileDropped.emit(urls[0].toLocalFile())


class OutputPreview(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._pixmap = None

    def setPreviewPixmap(self, pixmap: QPixmap):
        self._pixmap = pixmap
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, 12, 12)
        painter.fillPath(path, QBrush(QColor("#0d1117")))

        if self._pixmap:
            scaled = self._pixmap.scaled(w - 20, h - 20, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (w - scaled.width()) // 2
            y = (h - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        else:
            painter.setPen(QColor(TEXT_HINT))
            font = QFont("Segoe UI Symbol", 64)
            painter.setFont(font)
            painter.drawText(self.rect(), Qt.AlignCenter, "🎬")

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

        track = QPainterPath()
        track.addRoundedRect(0, 0, w, h, h / 2, h / 2)
        painter.fillPath(track, QBrush(QColor("#1e2040")))

        if self._value > 0:
            fill_w = int(w * self._value / 100)
            grad = QLinearGradient(0, 0, fill_w, 0)
            grad.setColorAt(0, QColor(ACCENT_BLUE))
            grad.setColorAt(1, QColor(ACCENT_BLUE2))
            fill = QPainterPath()
            fill.addRoundedRect(0, 0, fill_w, h, h / 2, h / 2)
            painter.fillPath(fill, QBrush(grad))
        painter.end()


class InputBlock(QWidget):
    fileSelected = pyqtSignal(str)
    extractRequested = pyqtSignal()

    def __init__(self, title, icon, hint, file_filter, ffmpeg_path=None, show_extract=False, parent=None):
        super().__init__(parent)
        self._filter = file_filter
        self._file_path = ""
        self._file_type = title
        self._ffmpeg_path = ffmpeg_path

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        card = Card(radius=20)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 24, 32, 28)
        card_layout.setSpacing(18)

        title_row = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"color: {ACCENT_BLUE}; font-size: 40px; background: transparent;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 30px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        title_row.addWidget(icon_lbl)
        title_row.addWidget(title_lbl)

        self.path_pill = QLabel("")
        self.path_pill.setStyleSheet(f"""
            QLabel {{
                background-color: {BG_CARD2};
                color: {TEXT_SECOND};
                border: 1px solid {BORDER_COLOR};
                border-radius: 18px;
                padding: 6px 18px;
                font-size: 16px;
                font-family: 'Microsoft YaHei';
            }}
        """)
        self.path_pill.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.path_pill.setMinimumWidth(0)
        self.path_pill.setMaximumWidth(360)
        self.path_pill.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.path_pill.setToolTip("")
        self.path_pill.setVisible(False)
        title_row.addWidget(self.path_pill)

        title_row.addStretch()

        self.download_btn = QPushButton("⬇")
        self.download_btn.setFixedSize(44, 44)
        self.download_btn.setCursor(Qt.PointingHandCursor)
        self.download_btn.setToolTip("下载封面图片")
        self.download_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {ACCENT_BLUE};
                border: 2px solid {ACCENT_BLUE};
                border-radius: 8px;
                font-size: 20px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {ACCENT_BLUE}; color: white; }}
            QPushButton:pressed {{ background-color: {ACCENT_BLUE2}; }}
        """)
        self.download_btn.clicked.connect(self._download_file)
        self.download_btn.setVisible(False)
        title_row.addWidget(self.download_btn)

        card_layout.addLayout(title_row)

        self.drop_zone = DropZone(hint=hint, icon_char=icon, parent=card)
        self.drop_zone.setMinimumHeight(280)
        self.drop_zone.fileDropped.connect(self._on_file)
        card_layout.addWidget(self.drop_zone)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        if show_extract:
            self.extract_btn = QPushButton("📷 截取定帧")
            self.extract_btn.setMinimumHeight(72)
            self.extract_btn.setCursor(Qt.PointingHandCursor)
            self.extract_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {BG_CARD2};
                    color: {ACCENT_GREEN};
                    border: 2px solid {ACCENT_GREEN};
                    border-radius: 14px;
                    font-size: 22px;
                    font-weight: bold;
                    font-family: 'Microsoft YaHei';
                }}
                QPushButton:hover  {{ background-color: {ACCENT_GREEN}; color: #0f0f1a; }}
                QPushButton:pressed {{ background-color: #00cc5e; }}
            """)
            self.extract_btn.clicked.connect(self.extractRequested.emit)
            btn_row.addWidget(self.extract_btn)

        self.select_btn = QPushButton(f"  选择{title}")
        self.select_btn.setMinimumHeight(72)
        self.select_btn.setCursor(Qt.PointingHandCursor)
        self.select_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BTN_BLUE};
                color: #ffffff;
                border: none;
                border-radius: 14px;
                font-size: 24px;
                font-weight: bold;
                font-family: 'Microsoft YaHei';
            }}
            QPushButton:hover  {{ background-color: #5c6fff; }}
            QPushButton:pressed {{ background-color: #2d46d6; }}
        """)
        self.select_btn.clicked.connect(self._open_dialog)
        btn_row.addWidget(self.select_btn)

        card_layout.addLayout(btn_row)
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
        self.path_pill.setText(name)
        self.path_pill.setToolTip(path)
        self.path_pill.setVisible(True)
        if self._file_type == "封面":
            self.download_btn.setVisible(True)
            try:
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    self.drop_zone.setPreviewPixmap(pixmap)
            except Exception as e:
                print(f"封面加载失败: {e}")
        elif self._file_type == "视频" and self._ffmpeg_path:
            self._thumb_worker = ThumbnailWorker(path, self._ffmpeg_path)
            self._thumb_worker.thumb_ready.connect(self._on_thumb_ready)
            self._thumb_worker.start()
        self.fileSelected.emit(path)

    def _on_thumb_ready(self, pixmap):
        if pixmap and not pixmap.isNull():
            self.drop_zone.setPreviewPixmap(pixmap)

    def get_path(self):
        return self._file_path

    def _download_file(self):
        if not self._file_path or not os.path.exists(self._file_path):
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "保存封面图片", os.path.join(os.path.expanduser("~"), "封面.jpg"),
            "图片 (*.jpg *.jpeg *.png *.bmp)"
        )
        if path:
            import shutil
            shutil.copy2(self._file_path, path)

    def clear(self):
        self._file_path = ""
        self.drop_zone.clearPreview()
        self.download_btn.setVisible(False)
        self.path_pill.setVisible(False)
        self.path_pill.setText("")


class ThumbnailWorker(QThread):
    thumb_ready = pyqtSignal(object)

    def __init__(self, video_path, ffmpeg_path):
        super().__init__()
        self.video_path = video_path
        self.ffmpeg_path = ffmpeg_path

    def run(self):
        try:
            pixmap = get_video_thumbnail(self.video_path, self.ffmpeg_path)
            self.thumb_ready.emit(pixmap)
        except Exception as e:
            print(f"缩略图线程异常: {e}")
            self.thumb_ready.emit(None)


class FfmpegWorker(QThread):
    progress_signal = pyqtSignal(int, str)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, ffmpeg_path, video_path, cover_path, output_path):
        super().__init__()
        self.ffmpeg_path = ffmpeg_path
        self.video_path = video_path
        self.cover_path = cover_path
        self.output_path = output_path

    def _has_existing_cover(self):
        try:
            cmd = [self.ffmpeg_path, '-i', self.video_path]
            result = subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW, text=True, errors='replace'
            )
            stderr = result.stderr
            if 'attached_pic' in stderr.lower():
                return True
            stream_count = 0
            for line in stderr.splitlines():
                if 'Stream #' in line and 'Video:' in line:
                    stream_count += 1
            return stream_count >= 2
        except:
            return False

    def run(self):
        try:
            temp_no_cover = None
            if self._has_existing_cover():
                temp_no_cover = self.output_path + ".nocover.tmp.mp4"
                strip_cmd = [
                    self.ffmpeg_path, '-y',
                    '-i', self.video_path,
                    '-map', '0',
                    '-map', '-0:v:1?',
                    '-c', 'copy',
                    '-disposition', '0',
                    temp_no_cover
                ]
                strip_proc = subprocess.run(
                    strip_cmd,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    encoding='utf-8', errors='replace'
                )
                if strip_proc.returncode != 0:
                    temp_no_cover = None

            source_video = temp_no_cover if temp_no_cover else self.video_path
            cmd = [
                self.ffmpeg_path,
                '-y',
                '-i', source_video,
                '-i', self.cover_path,
                '-map', '0',
                '-map', '1',
                '-c', 'copy',
                '-c:v:1', 'mjpeg',
                '-disposition:v:1', 'attached_pic',
                '-movflags', '+faststart',
                self.output_path
            ]

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW,
                encoding='utf-8',
                errors='replace'
            )

            stderr_lines = []
            while True:
                line = process.stderr.readline()
                if not line and process.poll() is not None:
                    break
                if line:
                    stderr_lines.append(line)
                    if 'Duration:' in line:
                        self.progress_signal.emit(5, "正在处理...")
                    elif 'frame=' in line:
                        try:
                            parts = line.split()
                            for part in parts:
                                if part.startswith('frame='):
                                    frame = int(part[6:])
                                    progress = min(95, 5 + int(frame / 10))
                                    self.progress_signal.emit(progress, f"帧: {frame}")
                                    break
                        except:
                            pass

            stdout, stderr = process.communicate()
            stderr_lines.append(stderr)

            if process.returncode == 0:
                self.progress_signal.emit(100, "完成！")
                self.finished_signal.emit(True, "封面嵌入成功！")
            else:
                error_msg = "\n".join(stderr_lines[-10:])
                self.finished_signal.emit(False, f"处理失败：{error_msg}")

        except Exception as e:
            self.finished_signal.emit(False, f"错误：{str(e)}")
        finally:
            temp_no_cover = self.output_path + ".nocover.tmp.mp4"
            try:
                if os.path.exists(temp_no_cover):
                    os.remove(temp_no_cover)
            except:
                pass


class FrameExtractorDialog(QDialog):
    frameCaptured = pyqtSignal(str)

    def __init__(self, video_path, ffmpeg_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("截取视频内定帧")
        self.setMinimumSize(1100, 880)
        self.resize(1200, 900)
        self.setStyleSheet(f"background-color: {BG_MAIN};")

        self.video_path = video_path
        self.ffmpeg_path = ffmpeg_path
        self.duration = 0.0
        self.fps = 30.0
        self.current_time = 0.0
        self.is_playing = False
        self.is_muted = True
        self._temp_dir = tempfile.mkdtemp()
        self._current_frame_file = None
        self._play_timer = QTimer(self)
        self._play_timer.timeout.connect(self._on_play_tick)

        self._probe_video()
        self._init_ui()
        self._show_frame_at(0)

    def _probe_video(self):
        try:
            cmd = [self.ffmpeg_path, '-i', self.video_path]
            result = subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW, text=True, errors='replace'
            )
            stderr = result.stderr

            m = re.search(r'Duration:\s+(\d+):(\d+):(\d+\.\d+)', stderr)
            if m:
                h, mi, s = m.groups()
                self.duration = float(h) * 3600 + float(mi) * 60 + float(s)

            m = re.search(r'(\d+(?:\.\d+)?)\s+fps', stderr)
            if m:
                self.fps = float(m.group(1))
            else:
                m = re.search(r'(\d+(?:\.\d+)?)\s+tbr', stderr)
                if m:
                    self.fps = float(m.group(1))

        except Exception as e:
            print(f"探测视频信息失败: {e}")
            self.duration = 0.0
            self.fps = 30.0

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 24, 32, 24)
        root.setSpacing(20)

        # 视频预览
        self.preview = QLabel()
        self.preview.setMinimumHeight(480)
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setStyleSheet(
            f"background-color: #0a0a14; border: 2px dashed {BORDER_COLOR};"
            f" border-radius: 12px;"
        )
        root.addWidget(self.preview, stretch=1)

        # 播放控制行
        play_row = QHBoxLayout()
        play_row.setSpacing(16)

        self.play_btn = self._ctrl_btn("▶ 播放", w=120)
        self.play_btn.clicked.connect(self._toggle_play)
        play_row.addWidget(self.play_btn)

        self.mute_btn = self._ctrl_btn("🔇", w=56)
        self.mute_btn.clicked.connect(self._toggle_mute)
        play_row.addWidget(self.mute_btn)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, max(1, int(self.duration * 1000)))
        self.slider.setValue(0)
        self.slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                height: 8px; background: #2a2d4a; border-radius: 4px;
            }}
            QSlider::handle:horizontal {{
                width: 20px; height: 20px; background: {ACCENT_BLUE};
                border-radius: 10px; margin: -6px 0;
            }}
            QSlider::sub-page:horizontal {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT_BLUE}, stop:1 {ACCENT_BLUE2});
                border-radius: 4px;
            }}
        """)
        self.slider.valueChanged.connect(self._on_slider_changed)
        self.slider.sliderPressed.connect(self._on_slider_pressed)
        self.slider.sliderReleased.connect(self._on_slider_released)
        play_row.addWidget(self.slider, stretch=1)

        self.time_lbl = QLabel(f"00:00:00.00 / {self._fmt(self.duration)}")
        self.time_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 18px; font-family: 'Consolas'; background: transparent;"
        )
        play_row.addWidget(self.time_lbl)
        root.addLayout(play_row)

        # 精确控制按钮行
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(10)
        ctrl_row.setAlignment(Qt.AlignCenter)

        ctrl_defs = [
            ("|<<", self._go_first, "首帧"),
            ("<< 5s", self._go_back_5s, "<font color=white>后退5秒</font>"),
            ("< 1s", self._go_back_1s, "<font color=white>后退1秒</font>"),
            ("< 5f", self._go_back_5f, "<font color=white>后退5帧</font>"),
            ("< 1f", self._go_back_1f, "<font color=white>后退1帧</font>"),
            ("C", self._go_middle, "<font color=white>中间帧</font>"),
            ("1f >", self._go_forward_1f, "<font color=white>前进1帧</font>"),
            ("5f >", self._go_forward_5f, "<font color=white>前进5帧</font>"),
            ("1s >", self._go_forward_1s, "<font color=white>前进1秒</font>"),
            ("5s >", self._go_forward_5s, "<font color=white>前进5秒</font>"),
            (">>|", self._go_last, "尾帧"),
        ]
        for text, slot, tip in ctrl_defs:
            btn = self._ctrl_btn(text, w=80, h=44)
            btn.setToolTip(tip)
            btn.clicked.connect(slot)
            ctrl_row.addWidget(btn)
        root.addLayout(ctrl_row)

        # 截图按钮行
        snap_row = QHBoxLayout()
        snap_row.setAlignment(Qt.AlignCenter)
        self.snap_btn = QPushButton("📷 截取当前帧作为封面")
        self.snap_btn.setMinimumHeight(64)
        self.snap_btn.setMinimumWidth(360)
        self.snap_btn.setCursor(Qt.PointingHandCursor)
        self.snap_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_GREEN};
                color: #0f0f1a;
                border: none;
                border-radius: 14px;
                font-size: 22px;
                font-weight: bold;
                font-family: 'Microsoft YaHei';
            }}
            QPushButton:hover {{ background-color: #00ff88; }}
            QPushButton:pressed {{ background-color: #00cc5e; }}
        """)
        self.snap_btn.clicked.connect(self._capture_frame)
        snap_row.addWidget(self.snap_btn)
        root.addLayout(snap_row)

    def _ctrl_btn(self, text, w=70, h=48):
        btn = QPushButton(text)
        btn.setFixedSize(w, h)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_CARD};
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER_COLOR};
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                font-family: 'Microsoft YaHei';
            }}
            QPushButton:hover {{ background-color: {BORDER_COLOR}; border-color: {ACCENT_BLUE}; }}
            QPushButton:pressed {{ background-color: #0f0f1a; }}
        """)
        return btn

    def _fmt(self, s):
        h = int(s // 3600)
        m = int((s % 3600) // 60)
        sec = s % 60
        return f"{h:02d}:{m:02d}:{sec:05.2f}"

    def _show_frame_at(self, time_sec):
        if self.duration <= 0 or not os.path.exists(self.video_path):
            return
        time_sec = max(0, min(time_sec, self.duration))
        self.current_time = time_sec
        self.slider.blockSignals(True)
        self.slider.setValue(int(time_sec * 1000))
        self.slider.blockSignals(False)
        self.time_lbl.setText(f"{self._fmt(time_sec)} / {self._fmt(self.duration)}")

        try:
            frame_file = os.path.join(self._temp_dir, f"frame_{int(time_sec*1000)}.jpg")
            cmd = [
                self.ffmpeg_path, '-y',
                '-ss', str(time_sec),
                '-i', self.video_path,
                '-vframes', '1',
                '-q:v', '2',
                '-an',
                frame_file
            ]
            subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if os.path.exists(frame_file) and os.path.getsize(frame_file) > 0:
                self._current_frame_file = frame_file
                pixmap = QPixmap(frame_file)
                if not pixmap.isNull():
                    scaled = pixmap.scaled(
                        self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
                    )
                    self.preview.setPixmap(scaled)
        except Exception as e:
            print(f"提取帧失败: {e}")

    def _on_play_tick(self):
        step = 0.15
        if self.current_time + step >= self.duration:
            self._toggle_play()
            self._show_frame_at(self.duration)
        else:
            self._show_frame_at(self.current_time + step)

    def _toggle_play(self):
        if self.is_playing:
            self.is_playing = False
            self._play_timer.stop()
            self.play_btn.setText("▶ 播放")
        else:
            if self.current_time >= self.duration:
                self.current_time = 0
            self.is_playing = True
            self.play_btn.setText("⏸ 暂停")
            self._play_timer.start(150)

    def _toggle_mute(self):
        self.is_muted = not self.is_muted
        self.mute_btn.setText("🔇" if self.is_muted else "🔊")

    def _on_slider_pressed(self):
        if self.is_playing:
            self._was_playing = True
            self._toggle_play()
        else:
            self._was_playing = False

    def _on_slider_released(self):
        self._show_frame_at(self.slider.value() / 1000.0)
        if getattr(self, '_was_playing', False):
            self._toggle_play()

    def _on_slider_changed(self, value):
        self.current_time = value / 1000.0
        self.time_lbl.setText(f"{self._fmt(self.current_time)} / {self._fmt(self.duration)}")
        if not self.slider.isSliderDown():
            self._show_frame_at(value / 1000.0)

    def _go_first(self):  self._show_frame_at(0)
    def _go_last(self):   self._show_frame_at(max(0, self.duration - 1/max(self.fps, 1)))
    def _go_middle(self): self._show_frame_at(self.duration / 2)
    def _go_back_5s(self): self._show_frame_at(self.current_time - 5)
    def _go_back_1s(self): self._show_frame_at(self.current_time - 1)
    def _go_forward_1s(self): self._show_frame_at(self.current_time + 1)
    def _go_forward_5s(self): self._show_frame_at(self.current_time + 5)
    def _go_back_1f(self): self._show_frame_at(self.current_time - 1 / max(self.fps, 1))
    def _go_back_5f(self): self._show_frame_at(self.current_time - 5 / max(self.fps, 1))
    def _go_forward_1f(self): self._show_frame_at(self.current_time + 1 / max(self.fps, 1))
    def _go_forward_5f(self): self._show_frame_at(self.current_time + 5 / max(self.fps, 1))

    def _capture_frame(self):
        if not self._current_frame_file or not os.path.exists(self._current_frame_file):
            QMessageBox.warning(self, "提示", "当前无可截取帧")
            return
        import shutil
        temp_path = os.path.join(self._temp_dir, "captured_cover.jpg")
        shutil.copy2(self._current_frame_file, temp_path)
        self.frameCaptured.emit(temp_path)
        self.accept()

    def closeEvent(self, event):
        if self.is_playing:
            self._play_timer.stop()
        try:
            import shutil
            shutil.rmtree(self._temp_dir, ignore_errors=True)
        except:
            pass
        event.accept()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MP4封面酿造台")
        self.setMinimumSize(1400, 1000)
        self.resize(1500, 1050)

        self.setStyleSheet(f"QMainWindow {{ background-color: {BG_MAIN}; }}")

        icon_path = os.path.join(os.path.dirname(__file__), 'icons', 'app_icon.ico')
        if not os.path.exists(icon_path) and hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'icons', 'app_icon.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        central = QWidget()
        central.setStyleSheet(f"background-color: {BG_MAIN};")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(48, 32, 48, 32)
        root.setSpacing(32)

        title_row = QHBoxLayout()
        title_row.setAlignment(Qt.AlignCenter)

        avatar = AvatarButton(
            avatar_path=get_resource_path("头像.png"),
            qr_path=get_resource_path("qr.png"),
            size=108
        )
        avatar_effect = QGraphicsDropShadowEffect(avatar)
        avatar_color = QColor("#4f46e5")
        avatar_color.setAlphaF(0.55)
        avatar_effect.setColor(avatar_color)
        avatar_effect.setBlurRadius(28)
        avatar_effect.setOffset(0, 0)
        avatar.setGraphicsEffect(avatar_effect)

        title_lbl = QLabel("MP4封面酿造台")
        title_lbl.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 52px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )

        sub_lbl = QLabel("视频封面嵌入工具")
        sub_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 22px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )

        title_col = QVBoxLayout()
        title_col.setSpacing(8)
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        title_row.addWidget(avatar)
        title_row.addSpacing(16)
        title_row.addLayout(title_col)
        root.addLayout(title_row)

        content_row = QHBoxLayout()
        content_row.setSpacing(30)

        left_col = QVBoxLayout()
        left_col.setSpacing(24)

        if get_ffmpeg_exe:
            ffmpeg_path = get_ffmpeg_exe()
        else:
            if hasattr(sys, '_MEIPASS'):
                ffmpeg_path = os.path.join(sys._MEIPASS, 'ffmpeg', 'bin', 'ffmpeg.exe')
            else:
                ffmpeg_path = os.path.join(os.path.dirname(__file__), 'ffmpeg', 'bin', 'ffmpeg.exe')
        self.ffmpeg_path = ffmpeg_path

        self.video_block = InputBlock(
            title="视频", icon="🎬",
            hint="拖拽或点击选择视频文件",
            file_filter="视频文件 (*.mp4 *.m4v *.mov *.mkv *.avi *.wmv *.flv *.f4v *.webm *.ts *.m2ts *.mpeg *.mpg *.mp2 *.vob *.3gp *.ogv *.ogm *.divx *.xvid *.rm *.rmvb *.asf *.dv *.nut *.yuv)",
            ffmpeg_path=ffmpeg_path
        )
        self.video_block.fileSelected.connect(self._on_video_selected)

        self.cover_block = InputBlock(
            title="封面", icon="🖼",
            hint="拖拽或点击选择封面图片",
            file_filter="图片文件 (*.jpg *.jpeg *.png *.bmp *.webp)",
            ffmpeg_path=ffmpeg_path,
            show_extract=True
        )
        self.cover_block.fileSelected.connect(self._on_cover_selected)
        self.cover_block.extractRequested.connect(self._on_extract_frame)

        left_col.addWidget(self.video_block)
        left_col.addWidget(self.cover_block)

        right_card = Card(radius=20)
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(32, 24, 32, 28)
        right_layout.setSpacing(20)

        out_title_row = QHBoxLayout()
        out_icon = QLabel("⚙")
        out_icon.setStyleSheet(f"color: {ACCENT_BLUE}; font-size: 40px; background: transparent;")
        out_title = QLabel("输出设置")
        out_title.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-size: 30px; font-weight: bold;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        out_title_row.addWidget(out_icon)
        out_title_row.addWidget(out_title)
        out_title_row.addStretch()
        right_layout.addLayout(out_title_row)

        preview_lbl = QLabel("输出预览")
        preview_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 24px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(preview_lbl)

        self.preview = OutputPreview()
        self.preview.setMinimumHeight(320)
        drop_shadow(self.preview, radius=28, color=ACCENT_GREEN, opacity=0.3, dx=0, dy=0)
        right_layout.addWidget(self.preview)

        path_row = QHBoxLayout()
        path_row.setSpacing(14)
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("选择输出文件夹...")
        self.path_input.setReadOnly(True)
        self.path_input.setMinimumHeight(64)
        self.path_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: #161830;
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER_COLOR};
                border-radius: 14px;
                font-size: 22px;
                font-family: 'Microsoft YaHei';
                padding: 0 18px;
            }}
            QLineEdit:focus {{ border-color: {ACCENT_BLUE}; }}
        """)
        browse_btn = QPushButton("📁")
        browse_btn.setFixedSize(64, 64)
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #1e2040;
                color: {TEXT_SECOND};
                border: 2px solid {BORDER_COLOR};
                border-radius: 14px;
                font-size: 30px;
            }}
            QPushButton:hover {{ background-color: #2a2d50; border-color: {ACCENT_BLUE}; }}
        """)
        browse_btn.clicked.connect(self._browse_output)
        path_row.addWidget(self.path_input)
        path_row.addWidget(browse_btn)
        right_layout.addLayout(path_row)

        right_layout.addStretch()

        prog_lbl = QLabel("处理进度")
        prog_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 24px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(prog_lbl)

        prog_row = QHBoxLayout()
        self.progress = StyledProgressBar()
        self.progress.setFixedHeight(18)
        self.pct_lbl = QLabel("0%")
        self.pct_lbl.setFixedWidth(72)
        self.pct_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.pct_lbl.setStyleSheet(
            f"color: {TEXT_SECOND}; font-size: 22px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        prog_row.addWidget(self.progress)
        prog_row.addWidget(self.pct_lbl)
        right_layout.addLayout(prog_row)

        self.status_lbl = QLabel("准备就绪")
        self.status_lbl.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 22px;"
            f" font-family: 'Microsoft YaHei'; background: transparent;"
        )
        right_layout.addWidget(self.status_lbl)

        self.embed_btn = GradientButton(
            "🔧  一键嵌入",
            color1=ACCENT_BLUE, color2=ACCENT_BLUE2,
            radius=16, font_size=16
        )
        self.embed_btn.setMinimumHeight(72)
        self.embed_btn.clicked.connect(self._on_embed)
        right_layout.addWidget(self.embed_btn)

        self.clear_btn = OutlineButton("清空所有", color=TEXT_SECOND, radius=14)
        self.clear_btn.setMinimumHeight(56)
        self.clear_btn.clicked.connect(self._on_clear)
        right_layout.addWidget(self.clear_btn)

        content_row.addLayout(left_col, stretch=6)
        content_row.addWidget(right_card, stretch=4)
        root.addLayout(content_row)

        self.worker = None

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.path_input.setText(folder)

    def _on_video_selected(self, path):
        if self.path_input.text() == "":
            video_dir = os.path.dirname(path)
            self.path_input.setText(video_dir)

    def _on_cover_selected(self, path):
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            self.preview.setPreviewPixmap(pixmap)

    def _on_extract_frame(self):
        video = self.video_block.get_path()
        if not video:
            QMessageBox.warning(self, "提示", "请先选择视频文件")
            return
        if not os.path.exists(self.ffmpeg_path):
            QMessageBox.critical(self, "错误", f"未找到ffmpeg:\n{self.ffmpeg_path}")
            return
        dlg = FrameExtractorDialog(video, self.ffmpeg_path, parent=self)
        dlg.frameCaptured.connect(self._on_frame_captured)
        dlg.exec_()

    def _on_frame_captured(self, path):
        self.cover_block._set_file(path)
        self.preview.setPreviewPixmap(QPixmap(path))

    def _generate_output_path(self, video_path, out_dir):
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"{video_name}_带封面_{timestamp}.mp4"
        return os.path.join(out_dir, output_name)

    def _on_embed(self):
        video = self.video_block.get_path()
        cover = self.cover_block.get_path()
        out_dir = self.path_input.text()

        if not video:
            self.status_lbl.setText("⚠ 请先选择视频文件")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return
        if not cover:
            self.status_lbl.setText("⚠ 请先选择封面图片")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return
        if not out_dir:
            self.status_lbl.setText("⚠ 请先选择输出文件夹")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
            return

        if not os.path.exists(self.ffmpeg_path):
            QMessageBox.critical(self, "错误", f"未找到ffmpeg:\n{self.ffmpeg_path}")
            return

        output_path = self._generate_output_path(video, out_dir)

        self.embed_btn.setEnabled(False)
        self.status_lbl.setText("处理中...")
        self.status_lbl.setStyleSheet(
            f"color: {ACCENT_BLUE}; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
        )
        self._set_progress(0)

        self.worker = FfmpegWorker(self.ffmpeg_path, video, cover, output_path)
        self.worker.progress_signal.connect(self._on_progress)
        self.worker.finished_signal.connect(self._on_finished)
        self.worker.start()

    def _on_progress(self, value, message):
        self._set_progress(value)
        self.status_lbl.setText(message)
        self.status_lbl.setStyleSheet(
            f"color: {ACCENT_BLUE}; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
        )

    def _on_finished(self, success, message):
        self.embed_btn.setEnabled(True)
        if success:
            QMessageBox.information(self, "成功", message)
            self.status_lbl.setText("处理完成")
            self.status_lbl.setStyleSheet(
                f"color: {ACCENT_GREEN}; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
            )
        else:
            QMessageBox.critical(self, "失败", message)
            self.status_lbl.setText("处理失败")
            self.status_lbl.setStyleSheet(
                "color: #ff6b6b; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
            )

    def _on_clear(self):
        self.video_block.clear()
        self.cover_block.clear()
        self.path_input.clear()
        self.preview.setPreviewPixmap(None)
        self._set_progress(0)
        self.status_lbl.setText("准备就绪")
        self.status_lbl.setStyleSheet(
            f"color: {TEXT_HINT}; font-size: 22px; font-family: 'Microsoft YaHei'; background: transparent;"
        )

    def _set_progress(self, value: int):
        self.progress.setValue(value)
        self.pct_lbl.setText(f"{value}%")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    font = QFont("Microsoft YaHei", 18)
    app.setFont(font)

    win = MainWindow()
    win.show()
    sys.exit(app.exec_())