import sys
import os
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFileDialog, QProgressBar,
    QLineEdit, QMessageBox, QFrame
)
from PyQt5.QtGui import QPixmap, QFont, QIcon, QPalette, QColor
from PyQt5.QtCore import Qt, QThread, pyqtSignal


class FfmpegWorker(QThread):
    progress_signal = pyqtSignal(int, str)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, ffmpeg_path, video_path, cover_path, output_path):
        super().__init__()
        self.ffmpeg_path = ffmpeg_path
        self.video_path = video_path
        self.cover_path = cover_path
        self.output_path = output_path

    def run(self):
        try:
            cmd = [
                self.ffmpeg_path,
                '-i', self.video_path,
                '-i', self.cover_path,
                '-map', '0',
                '-map', '1',
                '-c', 'copy',
                '-c:v:1', 'mjpeg',
                '-disposition:v:1', 'attached_pic',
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


class GlassFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(45, 45, 60, 0.8);
                border: 1px solid rgba(100, 100, 130, 0.3);
                border-radius: 12px;
            }
        """)


class InputSlot(QFrame):
    def __init__(self, title, file_type, icon_char, parent=None):
        super().__init__(parent)
        self.title = title
        self.file_type = file_type
        self.icon_char = icon_char
        self.file_path = None

        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setStyleSheet("color: #ffd700;")
        layout.addWidget(title_label)

        self.icon_label = QLabel(self.icon_char)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFixedSize(150, 150)
        self.icon_label.setFont(QFont("Arial", 56))
        self.icon_label.setStyleSheet("""
            QLabel {
                background-color: rgba(30, 30, 45, 0.8);
                border: 2px dashed rgba(100, 100, 130, 0.5);
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.icon_label)

        self.path_label = QLabel("未选择文件")
        self.path_label.setAlignment(Qt.AlignCenter)
        self.path_label.setWordWrap(True)
        self.path_label.setFont(QFont("Microsoft YaHei", 11))
        self.path_label.setStyleSheet("color: #b0b0c0;")
        self.path_label.setFixedHeight(30)
        layout.addWidget(self.path_label)

        self.select_btn = QPushButton("选择文件")
        self.select_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a90d9;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #3a7ac9;
            }
            QPushButton:pressed {
                background-color: #2a6ab9;
            }
        """)
        self.select_btn.clicked.connect(self.select_file)
        layout.addWidget(self.select_btn)

        self.setLayout(layout)

    def select_file(self):
        if self.file_type == 'video':
            filters = "视频文件 (*.mp4 *.mkv *.avi *.mov *.flv);;所有文件 (*.*)"
        else:
            filters = "图片文件 (*.jpg *.jpeg *.png *.bmp *.gif);;所有文件 (*.*)"

        file_path, _ = QFileDialog.getOpenFileName(
            self, f"选择{self.title}", "", filters
        )

        if file_path:
            self.file_path = file_path
            self.path_label.setText(os.path.basename(file_path))
            self.update_icon()

    def update_icon(self):
        if self.file_type == 'video':
            self.icon_label.setText("📹")
            self.icon_label.setFont(QFont("Arial", 56))
        else:
            pixmap = QPixmap(self.file_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.icon_label.setPixmap(pixmap)
                self.icon_label.setText("")
            else:
                self.icon_label.setText("🖼️")
                self.icon_label.setFont(QFont("Arial", 56))

    def clear(self):
        self.file_path = None
        self.path_label.setText("未选择文件")
        self.icon_label.setText(self.icon_char)
        self.icon_label.setFont(QFont("Arial", 56))
        self.icon_label.setPixmap(QPixmap())


class OutputSlot(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        title_label = QLabel("输出")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setStyleSheet("color: #4ade80;")
        layout.addWidget(title_label)

        self.icon_label = QLabel("✨")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFixedSize(150, 150)
        self.icon_label.setFont(QFont("Arial", 56))
        self.icon_label.setStyleSheet("""
            QLabel {
                background-color: rgba(30, 30, 45, 0.8);
                border: 2px solid rgba(74, 222, 128, 0.5);
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.icon_label)

        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("输出文件路径")
        self.path_edit.setFont(QFont("Microsoft YaHei", 10))
        self.path_edit.setStyleSheet("""
            QLineEdit {
                background-color: rgba(30, 30, 45, 0.8);
                color: #cccccc;
                border: 1px solid rgba(100, 100, 130, 0.5);
                padding: 6px;
                border-radius: 6px;
            }
            QLineEdit:focus {
                border-color: #4ade80;
            }
        """)
        layout.addWidget(self.path_edit)

        self.browse_btn = QPushButton("浏览")
        self.browse_btn.setFont(QFont("Microsoft YaHei", 11))
        self.browse_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(100, 100, 130, 0.5);
                color: white;
                border: none;
                padding: 6px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgba(120, 120, 150, 0.6);
            }
        """)
        self.browse_btn.clicked.connect(self.browse_output)
        layout.addWidget(self.browse_btn)

        self.setLayout(layout)

    def browse_output(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存输出文件", "", "MP4视频 (*.mp4);;所有文件 (*.*)"
        )
        if file_path:
            if not file_path.lower().endswith('.mp4'):
                file_path += '.mp4'
            self.path_edit.setText(file_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MP4封面酿造台")
        self.setFixedSize(900, 520)

        self.central_widget = QWidget()
        self.central_widget.setStyleSheet("background-color: #0f0f1c;")
        self.setCentralWidget(self.central_widget)

        self.init_ui()

        self.worker = None
        if hasattr(sys, '_MEIPASS'):
            self.ffmpeg_path = os.path.join(sys._MEIPASS, 'ffmpeg', 'bin', 'ffmpeg.exe')
        else:
            self.ffmpeg_path = os.path.join(os.path.dirname(__file__), 'ffmpeg', 'bin', 'ffmpeg.exe')

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(30, 25, 30, 25)

        title_label = QLabel("⚗️ MP4封面酿造台")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Microsoft YaHei", 26, QFont.Bold))
        title_label.setStyleSheet("color: #ffd700;")
        main_layout.addWidget(title_label)

        brewing_area = GlassFrame()
        brewing_layout = QHBoxLayout(brewing_area)
        brewing_layout.setSpacing(25)
        brewing_layout.setContentsMargins(35, 25, 35, 25)

        self.video_slot = InputSlot("视频", "video", "📹")
        self.video_slot.setFixedWidth(200)
        brewing_layout.addWidget(self.video_slot)

        arrow_label = QLabel("+")
        arrow_label.setAlignment(Qt.AlignCenter)
        arrow_label.setFont(QFont("Arial", 40, QFont.Bold))
        arrow_label.setStyleSheet("color: #ffd700;")
        arrow_label.setFixedSize(40, 40)
        brewing_layout.addWidget(arrow_label)

        self.cover_slot = InputSlot("封面", "image", "🖼️")
        self.cover_slot.setFixedWidth(200)
        brewing_layout.addWidget(self.cover_slot)

        arrow_label2 = QLabel("→")
        arrow_label2.setAlignment(Qt.AlignCenter)
        arrow_label2.setFont(QFont("Arial", 40, QFont.Bold))
        arrow_label2.setStyleSheet("color: #ffd700;")
        arrow_label2.setFixedSize(40, 40)
        brewing_layout.addWidget(arrow_label2)

        self.output_slot = OutputSlot()
        self.output_slot.setFixedWidth(200)
        brewing_layout.addWidget(self.output_slot)

        main_layout.addWidget(brewing_area)

        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFont(QFont("Microsoft YaHei", 11))
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: rgba(30, 30, 45, 0.8);
                border: 1px solid rgba(100, 100, 130, 0.5);
                border-radius: 8px;
                height: 24px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #4ade80, stop:1 #22c55e);
                border-radius: 8px;
            }
        """)
        progress_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("准备就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Microsoft YaHei", 12))
        self.status_label.setStyleSheet("color: #b0b0c0;")
        progress_layout.addWidget(self.status_label)

        main_layout.addLayout(progress_layout)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(25)
        button_layout.setAlignment(Qt.AlignCenter)

        self.process_btn = QPushButton("🧪 一键嵌入")
        self.process_btn.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        self.process_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #fbbf24, stop:1 #f59e0b);
                color: #1a1a2e;
                border: none;
                padding: 14px 45px;
                border-radius: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #fcd34d, stop:1 #fbbf24);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #d9a820, stop:1 #c99810);
            }
            QPushButton:disabled {
                background: #3a3a4a;
                color: #6a6a7a;
            }
        """)
        self.process_btn.clicked.connect(self.start_process)
        button_layout.addWidget(self.process_btn)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.setFont(QFont("Microsoft YaHei", 14))
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(100, 100, 130, 0.5);
                color: white;
                border: none;
                padding: 14px 28px;
                border-radius: 8px;
                min-width: 110px;
            }
            QPushButton:hover {
                background-color: rgba(120, 120, 150, 0.6);
            }
            QPushButton:pressed {
                background-color: rgba(80, 80, 110, 0.7);
            }
        """)
        self.clear_btn.clicked.connect(self.clear_all)
        button_layout.addWidget(self.clear_btn)

        main_layout.addLayout(button_layout)

        self.central_widget.setLayout(main_layout)

    def start_process(self):
        video_path = self.video_slot.file_path
        cover_path = self.cover_slot.file_path
        output_path = self.output_slot.path_edit.text().strip()

        if not video_path:
            QMessageBox.warning(self, "警告", "请选择视频文件！")
            return

        if not cover_path:
            QMessageBox.warning(self, "警告", "请选择封面图片！")
            return

        if not output_path:
            video_dir = os.path.dirname(video_path)
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = os.path.join(video_dir, f"{video_name}_带封面.mp4")
            self.output_slot.path_edit.setText(output_path)

        if not os.path.exists(self.ffmpeg_path):
            QMessageBox.critical(self, "错误", f"未找到ffmpeg:\n{self.ffmpeg_path}")
            return

        self.process_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("正在嵌入封面...")

        self.worker = FfmpegWorker(self.ffmpeg_path, video_path, cover_path, output_path)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.finished_signal.connect(self.process_finished)
        self.worker.start()

    def update_progress(self, value, message):
        self.progress_bar.setValue(value)
        self.status_label.setText(message)

    def process_finished(self, success, message):
        self.process_btn.setEnabled(True)

        if success:
            QMessageBox.information(self, "成功", message)
            self.status_label.setText("处理完成")
        else:
            QMessageBox.critical(self, "失败", message)
            self.status_label.setText("处理失败")

    def clear_all(self):
        self.video_slot.clear()
        self.cover_slot.clear()
        self.output_slot.path_edit.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("准备就绪")


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())