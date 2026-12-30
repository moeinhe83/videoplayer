import sys
from pathlib import Path

from PySide6.QtCore import Qt, QUrl, QSettings, QEvent, QRectF, QPointF, QSize, QTimer
from PySide6.QtGui import (
    QIcon, QPixmap, QShortcut, QKeySequence, QPainter, QColor, QPen,
    QRadialGradient, QPolygonF, QCursor,
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSlider, QFileDialog, QDialog, QComboBox, QFrame, QSizePolicy,
    QListWidget, QListWidgetItem, QStyle, QStyleOptionSlider,
)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget


def resource(name):
    """Locate assets in source runs and PyInstaller bundles."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / name


def app_icon():
    """Use vl.png as the application, window, and taskbar icon."""
    return QIcon(str(resource("vl.png")))


def line_icon(name, color):
    """Small scalable interface symbols."""
    paths = {
        "open": '<path d="M3 7h7l2 2h9l-2 10H3z"/>',
        "playlist": '<path d="M3 6h13M3 11h13M3 16h8"/><path d="m16 14 5 3-5 3z"/>',
        "settings": '<path d="m10 3 4 0 1 3 3 1 3 3-2 3 0 3-3 3-3-1-3 1-3-2-2-3 1-3-1-3 3-3z"/><circle cx="12" cy="11" r="3"/>',
        "back": '<path d="m14 6-7 6 7 6M7 12h13"/>',
        "forward": '<path d="m10 6 7 6-7 6M17 12H4"/>',
        "play": '<path d="m8 5 12 7-12 7z" fill="currentColor"/>',
        "pause": '<path d="M8 5v14M16 5v14"/>',
        "full": '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
        "exit": '<path d="M9 4v5H4M15 4v5h5M20 15h-5v5M4 15h5v5"/>',
    }
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
           f'viewBox="0 0 24 24"><g stroke="{color}" color="{color}" '
           f'fill="none" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round">{paths[name]}</g></svg>')
    pix = QPixmap()
    pix.loadFromData(svg.replace("currentColor", color).encode(), "SVG")
    return QIcon(pix)


class OrbitArtwork(QWidget):
    """Decorative illustration for the empty player."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(230, 150)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        glow = QRadialGradient(QPointF(0, 0), 74)
        glow.setColorAt(0, QColor(68, 109, 255, 95))
        glow.setColorAt(1, QColor(68, 109, 255, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(glow)
        p.drawEllipse(QRectF(-85, -70, 170, 140))
        planet = QRadialGradient(QPointF(-15, -20), 65)
        planet.setColorAt(0, QColor("#83efff"))
        planet.setColorAt(.38, QColor("#3974dd"))
        planet.setColorAt(.75, QColor("#403397"))
        planet.setColorAt(1, QColor("#141e4d"))
        p.setBrush(planet)
        p.setPen(QPen(QColor("#78caff"), 1))
        p.drawEllipse(QRectF(-36, -36, 72, 72))
        p.save()
        p.rotate(-22)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(119, 213, 255, 210), 1.6))
        p.drawEllipse(QRectF(-67, -15, 134, 30))
        p.setPen(QPen(QColor(151, 129, 255, 135), 1))
        p.drawEllipse(QRectF(-77, -21, 154, 42))
        p.restore()
        for x, y, radius in ((-83, -35, 2), (78, -31, 2.5), (53, 48, 1.5),
                             (-58, 45, 1.5), (14, -58, 1.5)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#9ddfff"))
            p.drawEllipse(QPointF(x, y), radius, radius)
        p.setBrush(QColor("#effaff"))
        p.drawPolygon(QPolygonF([QPointF(-8, -13), QPointF(-8, 13), QPointF(13, 0)]))


class SpaceStage(QFrame):
    """Video surface with a subtle star field when idle."""

    def __init__(self):
        super().__init__()
        self.idle = True
        self.setObjectName("stage")

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.idle:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        for i in range(90):
            x = ((i * 193 + 37) % 997) / 997 * self.width()
            y = ((i * 317 + 83) % 991) / 991 * self.height()
            radius = 1.3 if i % 9 == 0 else .65
            p.setBrush(QColor(160, 202, 255, 155 if i % 9 == 0 else 75))
            p.drawEllipse(QPointF(x, y), radius, radius)


WORDS = {
    "en": dict(open="Open video", settings="Settings", theme="Theme", language="Language",
               light="Light", dark="Dark", play="Play", pause="Pause", back="Back 5s",
               forward="Forward 5s", full="Fullscreen", exit="Exit fullscreen",
               empty="Open a video to start watching", hint="Choose a file or drop it here",
               volume="Volume", close="Done", error="Playback error", playlist="Playlist",
               add="Add videos", select="Play selected", no_items="No videos in this session",
               studio="MEDIA STUDIO", standby="PLAYER READY", transport="PLAYBACK"),
    "fa": dict(open="انتخاب ویدیو", settings="تنظیمات", theme="پوسته", language="زبان",
               light="روشن", dark="تاریک", play="پخش", pause="توقف موقت", back="۵ ثانیه عقب",
               forward="۵ ثانیه جلو", full="تمام‌صفحه", exit="خروج از تمام‌صفحه",
               empty="برای شروع یک ویدیو انتخاب کنید", hint="فایل را انتخاب کنید یا اینجا رها کنید",
               volume="صدا", close="انجام شد", error="خطای پخش", playlist="پلی‌لیست",
               add="افزودن ویدیو", select="پخش انتخاب‌شده", no_items="هنوز ویدیویی انتخاب نشده است",
               studio="استودیوی رسانه", standby="آماده پخش", transport="کنترل پخش"),
}


class SeekSlider(QSlider):
    """Horizontal timeline that seeks to the clicked position."""

    def __init__(self):
        super().__init__(Qt.Horizontal)
        self.scrubbing = False

    def value_at(self, x):
        option = QStyleOptionSlider()
        self.initStyleOption(option)
        handle = self.style().subControlRect(
            QStyle.CC_Slider, option, QStyle.SC_SliderHandle, self)
        groove = self.style().subControlRect(
            QStyle.CC_Slider, option, QStyle.SC_SliderGroove, self)
        start = groove.left()
        span = max(1, groove.width() - handle.width())
        position = max(0, min(span, round(x) - start - handle.width() // 2))
        return QStyle.sliderValueFromPosition(
            self.minimum(), self.maximum(), position, span, option.upsideDown)

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return super().mousePressEvent(event)
        self.scrubbing = True
        self.setSliderDown(True)
        self.setValue(self.value_at(event.position().x()))
        event.accept()

    def mouseMoveEvent(self, event):
        if self.scrubbing:
            self.setValue(self.value_at(event.position().x()))
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.scrubbing and event.button() == Qt.LeftButton:
            self.setValue(self.value_at(event.position().x()))
            self.scrubbing = False
            self.setSliderDown(False)
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.prefs = QSettings("moeinit", "VideoPlayer")
        self.lang = self.prefs.value("language", "fa")
        self.theme = self.prefs.value("theme", "dark")
        if self.lang not in WORDS:
            self.lang = "fa"
        if self.theme not in ("light", "dark"):
            self.theme = "dark"
        self.setWindowTitle("moeinit Music Player")
        self.setWindowIcon(app_icon())
        self.resize(1060, 700)
        self.setMinimumSize(640, 430)
        self.setAcceptDrops(True)
        self.path = None
        self.playlist = []
        self.dragging = False
        self.was_maximized = False
        self.fullscreen_hide_timer = QTimer(self)
        self.fullscreen_hide_timer.setSingleShot(True)
        self.fullscreen_hide_timer.setInterval(2500)
        self.fullscreen_hide_timer.timeout.connect(self.hide_fullscreen_controls)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        try:
            self.volume = max(0, min(100, int(self.prefs.value("volume", 65))))
        except (ValueError, TypeError):
            self.volume = 65
        self.audio.setVolume(self.volume / 100)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        self.root_layout = layout
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(14)
        self.header = QWidget()
        top = QHBoxLayout(self.header)
        top.setContentsMargins(0, 0, 0, 0)
        logo = QLabel()
        pix = QPixmap(str(resource("vl.png")))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(42, 42, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo.setPixmap(app_icon().pixmap(42, 42))
        top.addWidget(logo)
        brand = QLabel("moeinit")
        brand.setObjectName("brand")
        brand_stack = QVBoxLayout()
        brand_stack.setSpacing(0)
        brand_stack.addWidget(brand)
        self.studio_label = QLabel()
        self.studio_label.setObjectName("eyebrow")
        brand_stack.addWidget(self.studio_label)
        top.addLayout(brand_stack)
        top.addStretch()
        self.open_btn = QPushButton()
        self.open_btn.setObjectName("primary")
        self.playlist_btn = QPushButton()
        self.settings_btn = QPushButton()
        top.addWidget(self.open_btn)
        top.addWidget(self.playlist_btn)
        top.addWidget(self.settings_btn)
        layout.addWidget(self.header)

        self.stage = SpaceStage()
        self.stage.setObjectName("stage")
        stage_layout = QVBoxLayout(self.stage)
        stage_layout.setContentsMargins(2, 2, 2, 2)
        self.video = QVideoWidget()
        self.video.installEventFilter(self)
        self.stage.installEventFilter(self)
        self.video.setMouseTracking(True)
        self.stage.setMouseTracking(True)
        self.video.setMinimumSize(200, 150)
        self.video.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.player.setVideoOutput(self.video)
        self.empty = QWidget()
        empty_layout = QVBoxLayout(self.empty)
        empty_layout.setAlignment(Qt.AlignCenter)
        self.ready_label = QLabel()
        self.ready_label.setObjectName("ready")
        self.ready_label.setAlignment(Qt.AlignCenter)
        symbol = OrbitArtwork()
        self.empty_label = QLabel()
        self.empty_label.setObjectName("emptyTitle")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.hint = QLabel()
        self.hint.setObjectName("muted")
        self.hint.setAlignment(Qt.AlignCenter)
        for widget in (self.ready_label, symbol, self.empty_label, self.hint):
            empty_layout.addWidget(widget, 0, Qt.AlignCenter)
        stage_layout.addWidget(self.empty)
        stage_layout.addWidget(self.video)
        self.video.hide()
        layout.addWidget(self.stage, 1)

        self.panel = QFrame()
        self.panel.setObjectName("panel")
        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(16, 12, 16, 12)
        panel_layout.setSpacing(10)
        self.transport_label = QLabel()
        self.transport_label.setObjectName("eyebrow")
        panel_layout.addWidget(self.transport_label)
        timeline = QHBoxLayout()
        self.elapsed = QLabel("00:00")
        self.total = QLabel("00:00")
        self.seek = SeekSlider()
        self.seek.setRange(0, 0)
        timeline.addWidget(self.elapsed)
        timeline.addWidget(self.seek, 1)
        timeline.addWidget(self.total)
        panel_layout.addLayout(timeline)
        controls = QHBoxLayout()
        self.back_btn = QPushButton()
        self.back_btn.setObjectName("transportIcon")
        self.play_btn = QPushButton()
        self.play_btn.setObjectName("primary")
        self.forward_btn = QPushButton()
        self.forward_btn.setObjectName("transportIcon")
        self.vol_label = QLabel()
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(self.volume)
        self.vol.setFixedWidth(105)
        self.full_btn = QPushButton()
        for w in (self.back_btn, self.play_btn, self.forward_btn):
            controls.addWidget(w)
        controls.addStretch()
        controls.addWidget(self.vol_label)
        controls.addWidget(self.vol)
        controls.addWidget(self.full_btn)
        panel_layout.addLayout(controls)
        self.filename = QLabel()
        self.filename.setObjectName("muted")
        layout.addWidget(self.filename)
        layout.addWidget(self.panel)

        self.open_btn.clicked.connect(self.open_file)
        self.playlist_btn.clicked.connect(self.show_playlist)
        self.settings_btn.clicked.connect(self.settings)
        self.play_btn.clicked.connect(self.toggle_play)
        self.back_btn.clicked.connect(lambda: self.seek_by(-5000))
        self.forward_btn.clicked.connect(lambda: self.seek_by(5000))
        self.full_btn.clicked.connect(self.toggle_full)
        self.vol.valueChanged.connect(self.set_volume)
        self.seek.sliderPressed.connect(lambda: setattr(self, "dragging", True))
        self.seek.sliderReleased.connect(self.finish_seek)
        self.seek.valueChanged.connect(self.preview_seek)
        self.player.positionChanged.connect(self.position)
        self.player.durationChanged.connect(self.duration)
        self.player.playbackStateChanged.connect(self.update_play)
        self.player.errorOccurred.connect(self.error)
        self.player.mediaStatusChanged.connect(self.media_status)
        self.shortcuts = []
        for key, action in (
            ("Space", self.toggle_play), ("Left", lambda: self.seek_by(-5000)),
            ("Right", lambda: self.seek_by(5000)),
            ("Up", lambda: self.set_volume(self.volume + 5)),
            ("Down", lambda: self.set_volume(self.volume - 5)),
            ("F", self.toggle_full), ("Escape", self.leave_full),
            ("Ctrl+O", self.open_file),
        ):
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.activated.connect(action)
            self.shortcuts.append(shortcut)
        self.refresh()

    def tr_(self, key):
        return WORDS[self.lang][key]

    def refresh(self):
        for widget, key in ((self.open_btn, "open"), (self.playlist_btn, "playlist"), (self.settings_btn, "settings"),
                            (self.empty_label, "empty"), (self.hint, "hint")):
            widget.setText(self.tr_(key))
        for button, key in ((self.back_btn, "back"), (self.forward_btn, "forward")):
            button.setText("")
            button.setToolTip(self.tr_(key))
            button.setAccessibleName(self.tr_(key))
            button.setFixedWidth(44)
        self.full_btn.setText(self.tr_("exit" if self.isFullScreen() else "full"))
        self.studio_label.setText("moeinit Music Player")
        self.ready_label.setText("●  " + self.tr_("standby"))
        self.transport_label.setText(self.tr_("transport"))
        self.vol_label.setText(f'{self.tr_("volume")} {self.volume}%')
        self.update_play()
        self.header.setLayoutDirection(Qt.LeftToRight)
        bg, panel, fg, muted, border, accent = (
            ("#0b1020", "#18243a", "#edf5ff", "#9eb3d1", "#304561", "#6655e8")
            if self.theme == "dark" else
            ("#e5edfc", "#ffffff", "#182238", "#526681", "#c5d3e9", "#5145cf")
        )
        self.setStyleSheet(f"""
            QWidget#root {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {bg}, stop:0.55 {bg}, stop:1 {border}); }}
            QDialog {{ background: {bg}; color: {fg}; }}
            QWidget {{ color: {fg}; font-size: 13px; font-family: 'Segoe UI', 'Vazirmatn', sans-serif; }}
            QLabel#brand {{ font-size: 29px; font-weight: 700; color: {fg}; }}
            QLabel#eyebrow {{ font-size: 10px; font-weight: 700; color: {muted}; }}
            QLabel#ready {{ font-size: 10px; font-weight: 700; color: #76ddf5;
                background: #192b47; border: 1px solid #335478; border-radius: 9px; padding: 4px 10px; }}
            QLabel#emptyTitle {{ font-size: 23px; font-weight: 600; color: #eef5ff; }}
            QLabel#muted {{ color: {muted}; }}
            QFrame#stage QLabel#muted {{ color: #a5b1ca; }}
            QFrame#stage {{ background: qradialgradient(cx:0.5,cy:0.45,radius:0.8,
                stop:0 #202e57, stop:0.55 #101b35, stop:1 #080e20);
                border: 1px solid #3c537c; border-radius: 18px; }}
            QFrame#panel {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {panel}, stop:1 {bg}); border: 1px solid {border}; border-radius: 16px; }}
            QPushButton {{ background: {panel}; border: 1px solid {border}; border-radius: 10px;
                padding: 10px 14px; font-weight: 600; }}
            QPushButton:hover {{ border-color: #67b9ff; }}
            QPushButton:pressed {{ background: {border}; }}
            QPushButton#primary {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 #5145cf, stop:1 #286bc7); color: white; border: 1px solid #7989ff; }}
            QPushButton#primary:hover {{ border-color: #8feaff; }}
            QPushButton#transportIcon {{ padding: 8px; }}
            QSlider::groove:horizontal {{ height: 6px; background: {border}; border-radius: 3px; }}
            QSlider::sub-page:horizontal {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #7857ec, stop:1 #43c9ed); border-radius: 3px; }}
            QSlider::handle:horizontal {{ background: #a8edff; border: 1px solid #4f87ec;
                width: 14px; margin: -5px 0; border-radius: 7px; }}
            QComboBox {{ background: {panel}; padding: 7px; border: 1px solid {border}; border-radius: 6px; }}
            QListWidget {{ background: {panel}; border: 1px solid {border}; border-radius: 10px; padding: 6px; }}
            QListWidget::item {{ padding: 9px; }}
            QListWidget::item:selected {{ background: #5145cf; color: white; border-radius: 6px; }}
        """)
        for button, key in ((self.open_btn, "open"), (self.playlist_btn, "playlist"),
                            (self.settings_btn, "settings"), (self.back_btn, "back"),
                            (self.forward_btn, "forward"),
                            (self.full_btn, "exit" if self.isFullScreen() else "full")):
            self.set_button_icon(button, key, "#ffffff" if button == self.open_btn else fg)
        self.update_play()

    def set_button_icon(self, button, key, color):
        button.setIcon(line_icon(key, color))
        button.setIconSize(QSize(19, 19))

    def open_file(self):
        filenames = self.pick_videos(self)
        if filenames:
            self.load(filenames[0])

    def pick_videos(self, parent):
        filenames, _ = QFileDialog.getOpenFileNames(
            parent, self.tr_("open"), "",
            "Video (*.mp4 *.mkv *.avi *.mov *.webm *.wmv *.m4v *.mpeg *.mpg);;All files (*)")
        for filename in filenames:
            self.add_video(filename)
        return filenames

    def add_video(self, filename):
        path = str(Path(filename).resolve())
        if path not in self.playlist:
            self.playlist.append(path)
        return path

    def show_playlist(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr_("playlist"))
        dialog.resize(480, 360)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        layout.addWidget(listing)
        buttons = QHBoxLayout()
        add = QPushButton(self.tr_("add"))
        play = QPushButton(self.tr_("select"))
        play.setObjectName("primary")
        buttons.addWidget(add)
        buttons.addStretch()
        buttons.addWidget(play)
        layout.addLayout(buttons)

        def populate():
            listing.clear()
            for path in self.playlist:
                item = QListWidgetItem(Path(path).name)
                item.setToolTip(path)
                item.setData(Qt.UserRole, path)
                listing.addItem(item)
                if path == self.path:
                    listing.setCurrentItem(item)
            if listing.currentRow() < 0 and listing.count():
                listing.setCurrentRow(0)
            play.setEnabled(listing.count() > 0)

        def add_files():
            if self.pick_videos(dialog):
                populate()

        def accept_selection():
            if listing.currentItem():
                dialog.accept()

        populate()
        if not self.playlist:
            listing.setToolTip(self.tr_("no_items"))
        add.clicked.connect(add_files)
        play.clicked.connect(accept_selection)
        listing.itemDoubleClicked.connect(lambda *_: accept_selection())
        if dialog.exec() == QDialog.Accepted and listing.currentItem():
            self.load(listing.currentItem().data(Qt.UserRole))

    def load(self, filename):
        self.path = self.add_video(filename)
        self.stage.idle = False
        self.stage.update()
        self.filename.setText(Path(filename).name)
        self.empty.hide()
        self.video.show()
        self.player.setSource(QUrl.fromLocalFile(self.path))
        self.player.play()

    def toggle_play(self):
        if not self.path:
            self.open_file()
        elif self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        else:
            if self.player.mediaStatus() == QMediaPlayer.EndOfMedia:
                self.player.setPosition(0)
            self.player.play()

    def update_play(self, *_):
        key = "pause" if self.player.playbackState() == QMediaPlayer.PlayingState else "play"
        self.play_btn.setText(self.tr_(key))
        self.set_button_icon(self.play_btn, key, "#ffffff")

    def seek_by(self, delta):
        if self.path and self.player.isSeekable():
            self.player.setPosition(max(0, min(self.player.duration(), self.player.position() + delta)))

    @staticmethod
    def timestamp(ms):
        seconds = max(0, ms // 1000)
        hours, seconds = divmod(seconds, 3600)
        minutes, seconds = divmod(seconds, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}" if hours else f"{minutes:02}:{seconds:02}"

    def position(self, ms):
        if not self.dragging:
            self.seek.setValue(ms)
            self.elapsed.setText(self.timestamp(ms))

    def preview_seek(self, ms):
        if self.dragging:
            self.elapsed.setText(self.timestamp(ms))

    def duration(self, ms):
        self.seek.setRange(0, max(0, ms))
        self.total.setText(self.timestamp(ms))

    def finish_seek(self):
        self.dragging = False
        if self.player.isSeekable():
            self.player.setPosition(self.seek.value())

    def set_volume(self, value):
        self.volume = max(0, min(100, value))
        self.audio.setVolume(self.volume / 100)
        self.vol.setValue(self.volume)
        self.vol_label.setText(f'{self.tr_("volume")} {self.volume}%')
        self.prefs.setValue("volume", self.volume)

    def eventFilter(self, watched, event):
        if watched in (self.video, self.stage):
            if event.type() == QEvent.MouseMove and self.isFullScreen():
                self.fullscreen_mouse_move(event.globalPosition().toPoint())
            if event.type() == QEvent.Wheel and event.angleDelta().y():
                self.set_volume(self.volume + (5 if event.angleDelta().y() > 0 else -5))
                return True
            if event.type() == QEvent.MouseButtonDblClick:
                self.toggle_full()
                return True
        return super().eventFilter(watched, event)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta:
            self.set_volume(self.volume + (5 if delta > 0 else -5))
            event.accept()
        else:
            super().wheelEvent(event)

    def toggle_full(self):
        if self.isFullScreen():
            self.leave_full()
        else:
            self.was_maximized = self.isMaximized()
            self.header.hide()
            self.filename.hide()
            self.panel.hide()
            self.root_layout.setContentsMargins(0, 0, 0, 0)
            self.root_layout.setSpacing(0)
            self.showFullScreen()
            self.full_btn.setText(self.tr_("exit"))
            self.set_button_icon(self.full_btn, "exit", "#edf5ff" if self.theme == "dark" else "#182238")

    def leave_full(self):
        if self.isFullScreen():
            self.fullscreen_hide_timer.stop()
            self.showMaximized() if self.was_maximized else self.showNormal()
            self.root_layout.setContentsMargins(22, 16, 22, 20)
            self.root_layout.setSpacing(14)
            self.header.show()
            self.filename.show()
            self.panel.show()
            self.full_btn.setText(self.tr_("full"))
            self.set_button_icon(self.full_btn, "full", "#edf5ff" if self.theme == "dark" else "#182238")

    def fullscreen_mouse_move(self, global_pos):
        pos = self.mapFromGlobal(global_pos)
        if pos.y() >= self.height() - 100:
            self.panel.show()
        if self.panel.isVisible():
            self.fullscreen_hide_timer.start()

    def hide_fullscreen_controls(self):
        if not self.isFullScreen():
            return
        # Keep controls available while the pointer is over them.
        if self.panel.isVisible() and self.panel.rect().contains(
                self.panel.mapFromGlobal(QCursor.pos())):
            self.fullscreen_hide_timer.start()
            return
        self.panel.hide()

    def mouseDoubleClickEvent(self, event):
        if self.stage.geometry().contains(event.position().toPoint()):
            self.toggle_full()
        else:
            super().mouseDoubleClickEvent(event)

    def settings(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr_("settings"))
        dialog.setMinimumWidth(300)
        form = QVBoxLayout(dialog)
        form.setSpacing(12)
        form.addWidget(QLabel(self.tr_("theme")))
        theme = QComboBox()
        for key in ("dark", "light"):
            theme.addItem(self.tr_(key), key)
        theme.setCurrentIndex(theme.findData(self.theme))
        form.addWidget(theme)
        form.addWidget(QLabel(self.tr_("language")))
        language = QComboBox()
        language.addItem("فارسی", "fa")
        language.addItem("English", "en")
        language.setCurrentIndex(language.findData(self.lang))
        form.addWidget(language)
        done = QPushButton(self.tr_("close"))
        form.addWidget(done)
        done.clicked.connect(dialog.accept)
        if dialog.exec() == QDialog.Accepted:
            self.theme = theme.currentData()
            self.lang = language.currentData()
            self.prefs.setValue("theme", self.theme)
            self.prefs.setValue("language", self.lang)
            self.refresh()

    def error(self, code, message):
        if code != QMediaPlayer.NoError:
            self.filename.setText(f'{self.tr_("error")}: {message}')

    def media_status(self, status):
        if status == QMediaPlayer.InvalidMedia:
            self.stage.idle = True
            self.stage.update()
            self.video.hide()
            self.empty.show()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() and any(u.isLocalFile() for u in event.mimeData().urls()):
            event.acceptProposedAction()

    def dropEvent(self, event):
        files = []
        for url in event.mimeData().urls():
            if url.isLocalFile() and Path(url.toLocalFile()).is_file():
                files.append(url.toLocalFile())
        if files:
            for filename in files:
                self.add_video(filename)
            self.load(files[0])
            event.acceptProposedAction()


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("moeinit.VideoPlayer")
        except (AttributeError, OSError):
            pass
    app = QApplication(sys.argv)
    app.setApplicationName("Moeinit Video Player")
    app.setDesktopFileName("moeinit-videoplayer")
    icon = app_icon()
    app.setWindowIcon(icon)
    window = Window()
    window.setWindowIcon(icon)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
