from __future__ import annotations

import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QPoint, QRect, QSettings, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import QBrush, QColor, QDesktopServices, QFont, QIcon, QKeySequence, QPainter, QPalette, QPen, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QKeySequenceEdit,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .backend import (
    AudioAvailability,
    AudioDevice,
    AudioMode,
    CRITICAL_FREE_SPACE_BYTES,
    CaptureScope,
    DisplayInfo,
    RecordingProfile,
    Recorder,
    combined_bounds,
    audio_mode_available,
    detect_audio_availability,
    format_bytes,
    is_wayland_session,
    partial_recordings,
    recover_partial_recording,
    select_displays,
    validate_output_directory,
    validate_recording_file,
)


COLORS = {
    "ink": "#17202A",
    "muted": "#5E6873",
    "canvas": "#F4F6F8",
    "surface": "#FFFFFF",
    "surface_tint": "#EAF0F7",
    "border": "#D7DEE6",
    "blue": "#245BDB",
    "blue_tint": "#E6EEFF",
    "teal": "#167E73",
    "coral": "#C84B45",
    "amber": "#9A6414",
}

APP_NAME = "Vellune"
ASSET_DIR = Path(__file__).resolve().parent / "assets"


def app_icon() -> QIcon:
    return QIcon(str(ASSET_DIR / "vellune.svg"))

DARK_COLORS = {
    "ink": "#F4F7FA",
    "muted": "#B6C1CC",
    "canvas": "#141A20",
    "surface": "#1D252D",
    "surface_tint": "#26394D",
    "border": "#3B4A58",
    "blue": "#79A7FF",
    "blue_tint": "#233B61",
    "teal": "#61C9BE",
    "coral": "#FF8B82",
    "amber": "#E9B765",
}


APP_STYLE = f"""
QMainWindow, QWidget#root {{
    background: {COLORS['canvas']};
    color: {COLORS['ink']};
    font-family: "Sans";
    font-size: 14px;
}}
QFrame#sidebar {{
    background: {COLORS['ink']};
}}
QLabel#brand {{
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QLabel#railCaption {{
    color: #AEB8C4;
    font-size: 12px;
}}
QLabel#railValue {{
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
}}
QPushButton#railButton {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    color: #D8E1EA;
    padding: 10px 12px;
    text-align: left;
}}
QPushButton#railButton:checked, QPushButton#railButton:hover {{
    background: #263746;
    border-color: #395064;
    color: #FFFFFF;
}}
QLabel#pageTitle {{
    color: {COLORS['ink']};
    font-size: 28px;
    font-weight: 650;
}}
QLabel#pageSubtitle {{
    color: {COLORS['muted']};
    font-size: 14px;
}}
QLabel#sectionTitle {{
    color: {COLORS['ink']};
    font-size: 16px;
    font-weight: 650;
}}
QLabel#sectionSubtitle, QLabel#meta {{
    color: {COLORS['muted']};
    font-size: 13px;
}}
QLabel#recordingDetails, QLabel#storageSummary, QLabel#preferenceDescription {{
    color: {COLORS['muted']};
    font-size: 12px;
}}
QLabel#storageSummary[warning="true"] {{
    color: {COLORS['amber']};
    font-weight: 650;
}}
QLabel#statusBadge {{
    background: {COLORS['surface_tint']};
    border: 1px solid #C8D7EA;
    border-radius: 14px;
    color: {COLORS['blue']};
    font-size: 12px;
    font-weight: 650;
    padding: 6px 10px;
}}
QLabel#statusBadge[recording="true"] {{
    background: #FBEAE8;
    border-color: #E8B7B2;
    color: {COLORS['coral']};
}}
QFrame#panel {{
    background: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
}}
QPushButton#scopeButton {{
    background: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    color: {COLORS['ink']};
    min-height: 38px;
    padding: 0 14px;
}}
QPushButton#scopeButton:checked {{
    background: {COLORS['blue_tint']};
    border: 2px solid {COLORS['blue']};
    color: {COLORS['blue']};
    font-weight: 650;
}}
QPushButton#scopeButton:disabled {{
    background: #F0F2F4;
    color: #9CA5AE;
}}
QPushButton#secondaryButton, QPushButton#audioButton {{
    background: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    color: {COLORS['ink']};
    min-height: 38px;
    padding: 0 14px;
}}
QPushButton#secondaryButton:hover, QPushButton#audioButton:hover {{
    background: {COLORS['surface_tint']};
    border-color: #B8C8DA;
}}
QPushButton#primaryButton {{
    background: {COLORS['blue']};
    border: 1px solid {COLORS['blue']};
    border-radius: 8px;
    color: #FFFFFF;
    font-weight: 650;
    min-height: 42px;
    padding: 0 20px;
}}
QPushButton#primaryButton:hover {{
    background: #1D4DC0;
}}
QPushButton#stopButton {{
    background: {COLORS['coral']};
    border: 1px solid {COLORS['coral']};
    border-radius: 8px;
    color: #FFFFFF;
    font-weight: 650;
    min-height: 42px;
    padding: 0 20px;
}}
QPushButton:focus, QCheckBox:focus, QRadioButton:focus {{
    outline: none;
    border: 2px solid {COLORS['blue']};
}}
QCheckBox {{
    color: {COLORS['ink']};
    spacing: 10px;
    min-height: 34px;
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 1px solid #AEB8C4;
    border-radius: 5px;
    background: #FFFFFF;
}}
QCheckBox::indicator:checked {{
    background: {COLORS['blue']};
    border-color: {COLORS['blue']};
}}
QCheckBox::indicator:disabled {{
    background: #E8EBEE;
    border-color: #CDD3D9;
}}
QComboBox, QSpinBox, QKeySequenceEdit {{
    background: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    color: {COLORS['ink']};
    min-height: 34px;
    padding: 0 8px;
}}
QGroupBox {{
    color: {COLORS['ink']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 12px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
}}
QDialog {{
    background: {COLORS['surface']};
}}
QDialog QLabel#dialogTitle {{
    font-size: 20px;
    font-weight: 650;
}}
QDialog QLabel#dialogHint {{
    color: {COLORS['muted']};
    font-size: 13px;
}}
"""


DARK_STYLE = """
QMainWindow, QWidget#root { background: #141A20; color: #F4F7FA; }
QFrame#sidebar { background: #0E1419; }
QLabel { color: #F4F7FA; }
QLabel#pageTitle, QLabel#sectionTitle { color: #F4F7FA; }
QLabel#pageSubtitle, QLabel#sectionSubtitle, QLabel#meta, QLabel#dialogHint, QLabel#preferenceDescription { color: #B6C1CC; }
QFrame#panel, QDialog, QGroupBox { background: #1D252D; border-color: #3B4A58; }
QPushButton#scopeButton, QPushButton#secondaryButton, QPushButton#audioButton, QComboBox, QSpinBox, QKeySequenceEdit {
    background: #1D252D; border-color: #3B4A58; color: #F4F7FA;
}
QLineEdit { background: #1D252D; border: 1px solid #3B4A58; color: #F4F7FA; }
QPushButton#scopeButton:checked { background: #233B61; border-color: #79A7FF; color: #79A7FF; }
QPushButton#scopeButton:disabled { background: #20272D; color: #687582; }
QPushButton#secondaryButton:hover, QPushButton#audioButton:hover { background: #26394D; border-color: #56708A; }
QCheckBox { color: #F4F7FA; }
QCheckBox::indicator { background: #1D252D; border-color: #718292; }
QCheckBox::indicator:checked { background: #79A7FF; border-color: #79A7FF; }
QCheckBox::indicator:disabled { background: #252C32; border-color: #4A5660; }
QLabel#statusBadge { background: #233B61; border-color: #466DAA; color: #79A7FF; }
QLabel#statusBadge[recording="true"] { background: #512A2A; border-color: #9B514B; color: #FF8B82; }
QLabel#storageSummary[warning="true"], QLabel#warning { color: #E9B765; }
QGroupBox { color: #F4F7FA; }
"""


class DisplayMap(QWidget):
    def __init__(self, displays: tuple[DisplayInfo, ...], parent: QWidget | None = None):
        super().__init__(parent)
        self._displays = displays
        self._selected = displays[:1]
        self._dark_theme = False
        self.setMinimumSize(420, 190)
        self.setAccessibleName("Display layout preview")

    def set_selected(self, displays: tuple[DisplayInfo, ...]) -> None:
        self._selected = displays
        self.update()

    def set_displays(self, displays: tuple[DisplayInfo, ...]) -> None:
        self._displays = displays
        self._selected = displays[:1]
        self.update()

    def set_dark_theme(self, enabled: bool) -> None:
        self._dark_theme = enabled
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(620, 220)

    def paintEvent(self, event) -> None:
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = DARK_COLORS if self._dark_theme else COLORS
        painter.fillRect(self.rect(), QColor(colors["canvas"]))

        if not self._displays:
            painter.setPen(QColor(colors["muted"]))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No displays detected")
            return

        bounds = combined_bounds(self._displays)
        padding = 20
        available = QRect(padding, padding, self.width() - padding * 2, self.height() - padding * 2)
        scale = min(available.width() / bounds.width, available.height() / bounds.height)
        scale = max(0.08, scale)
        origin = QPoint(
            available.center().x() - int((bounds.width * scale) / 2),
            available.center().y() - int((bounds.height * scale) / 2),
        )

        for display in self._displays:
            x = origin.x() + int((display.x - bounds.x) * scale)
            y = origin.y() + int((display.y - bounds.y) * scale)
            width = max(90, int(display.width * scale))
            height = max(65, int(display.height * scale))
            display_rect = QRect(x, y, width, height)
            is_selected = display in self._selected
            painter.setBrush(QBrush(QColor(colors["blue_tint"] if is_selected else colors["surface"])))
            painter.setPen(QPen(QColor(colors["blue"] if is_selected else colors["border"]), 2 if is_selected else 1))
            painter.drawRoundedRect(display_rect, 8, 8)

            painter.setPen(QColor(colors["ink"]))
            name_rect = display_rect.adjusted(12, 10, -12, -30)
            painter.drawText(name_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, display.name)
            painter.setPen(QColor(colors["muted"]))
            resolution = f"{display.width} × {display.height}"
            painter.drawText(
                display_rect.adjusted(12, -26, -12, -8),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom,
                resolution,
            )
            if display.primary:
                painter.setPen(QColor(colors["blue"]))
                painter.setFont(QFont("Sans", 9, QFont.Weight.DemiBold))
                painter.drawText(
                    display_rect.adjusted(0, 8, -10, -8),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop,
                    "PRIMARY",
                )


class AudioDialog(QDialog):
    def __init__(self, mode: AudioMode, availability: AudioAvailability, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Audio sources")
        self.setMinimumWidth(430)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(14)

        title = QLabel("Choose audio sources")
        title.setObjectName("dialogTitle")
        layout.addWidget(title)

        hint = QLabel("You can record from the microphone, the PC, both, or neither.")
        hint.setObjectName("dialogHint")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.microphone = QCheckBox("Microphone input")
        self.microphone.setChecked(mode in (AudioMode.MICROPHONE, AudioMode.BOTH))
        self.microphone.setEnabled(availability.microphone)
        self.microphone.setAccessibleName("Record microphone input")
        layout.addWidget(self.microphone)

        self.system = QCheckBox("PC audio")
        self.system.setChecked(mode in (AudioMode.SYSTEM, AudioMode.BOTH))
        self.system.setEnabled(availability.system)
        self.system.setAccessibleName("Record PC audio")
        layout.addWidget(self.system)

        availability_label = QLabel(availability.detail)
        availability_label.setObjectName("dialogHint")
        availability_label.setWordWrap(True)
        layout.addWidget(availability_label)

        self.summary = QLabel()
        self.summary.setObjectName("meta")
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)
        self.microphone.toggled.connect(self._update_summary)
        self.system.toggled.connect(self._update_summary)
        self._update_summary()
        if self.microphone.isEnabled():
            self.microphone.setFocus()
        else:
            self.system.setFocus()

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Ok,
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _update_summary(self) -> None:
        if self.microphone.isChecked() and self.system.isChecked():
            self.summary.setText("Both sources will be mixed into one audio track.")
        elif self.microphone.isChecked():
            self.summary.setText("Microphone input will be recorded.")
        elif self.system.isChecked():
            self.summary.setText("PC audio will be recorded.")
        else:
            self.summary.setText("Video only. No audio will be recorded.")

    def audio_mode(self) -> AudioMode:
        if self.microphone.isChecked() and self.system.isChecked():
            return AudioMode.BOTH
        if self.microphone.isChecked():
            return AudioMode.MICROPHONE
        if self.system.isChecked():
            return AudioMode.SYSTEM
        return AudioMode.NONE


class PermissionDialog(QDialog):
    def __init__(
        self,
        scope: CaptureScope,
        audio_mode: AudioMode,
        previously_allowed: set[str],
        wayland: bool,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Permission needed")
        self.setMinimumWidth(480)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(14)

        title = QLabel("Before you record")
        title.setObjectName("dialogTitle")
        layout.addWidget(title)

        hint = QLabel(f"{APP_NAME} needs your approval to use the selected features. You can change these choices later in your desktop settings.")
        hint.setObjectName("dialogHint")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        scope_labels = {
            CaptureScope.PRIMARY: "Primary display",
            CaptureScope.SECONDARY: "Second display",
            CaptureScope.ALL: "Both displays",
        }
        requested_features = [("screen", f"Screen capture · {scope_labels[scope]}")]
        if audio_mode in (AudioMode.MICROPHONE, AudioMode.BOTH):
            requested_features.append(("microphone", "Microphone input"))
        if audio_mode in (AudioMode.SYSTEM, AudioMode.BOTH):
            requested_features.append(("system", "PC audio"))

        self._permissions: dict[str, QCheckBox] = {}
        for key, label in requested_features:
            permission = QCheckBox(label)
            permission.setChecked(True)
            permission.setAccessibleName(f"Allow {label.lower()}")
            if key in previously_allowed:
                permission.setEnabled(False)
                permission.setToolTip("Previously approved for this user")
            else:
                permission.toggled.connect(self._update_allow_button)
            self._permissions[key] = permission
            layout.addWidget(permission)

        if wayland:
            portal_hint = QLabel("After you continue, your desktop will show a separate system dialog to confirm the monitor(s) and screen-sharing permission.")
            portal_hint.setObjectName("dialogHint")
            portal_hint.setWordWrap(True)
            layout.addWidget(portal_hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Ok,
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Allow and continue")
        buttons.accepted.connect(self._accept_if_allowed)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._allow_button = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self._update_allow_button()

    def _update_allow_button(self) -> None:
        self._allow_button.setEnabled(all(permission.isChecked() for permission in self._permissions.values()))

    def _accept_if_allowed(self) -> None:
        if all(permission.isChecked() for permission in self._permissions.values()):
            self.accept()

    def permission_keys(self) -> tuple[str, ...]:
        return tuple(self._permissions)


class RecorderWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(app_icon())
        self.setMinimumSize(760, 560)
        self.resize(960, 680)

        self.settings = QSettings("LinuxScreenRecorder", "LinuxScreenRecorder")
        self.displays = self._read_displays()
        self.audio_availability = detect_audio_availability()
        self.scope = CaptureScope.PRIMARY
        try:
            self.audio_mode = AudioMode(str(self.settings.value("preferences/audio_mode", AudioMode.NONE.value, type=str)))
        except ValueError:
            self.audio_mode = AudioMode.NONE
        self.profile = self._load_profile()
        self.output_directory = Path(
            self.settings.value(
                "output/directory",
                str(Path.home() / "Videos" / "Screen Recordings"),
                type=str,
            )
        )
        self.permission_settings = self.settings
        self._pending_permission_keys: set[str] = set()
        self._low_space_notified = False
        self.recorder = Recorder()
        self.elapsed_timer = QTimer(self)
        self.elapsed_timer.setInterval(250)
        self.elapsed_timer.timeout.connect(self._update_recording_metrics)

        self._apply_theme()
        self._build_ui()
        application = QApplication.instance()
        if application is not None:
            application.screenAdded.connect(self._refresh_displays)
            application.screenRemoved.connect(self._refresh_displays)
        self._apply_scope(self.scope)
        self._update_storage_summary()
        self._offer_partial_recovery()

    def _read_displays(self) -> tuple[DisplayInfo, ...]:
        primary = QApplication.primaryScreen()
        screens = QApplication.screens()
        displays = []
        for index, screen in enumerate(screens):
            geometry = screen.geometry()
            name = screen.name() or f"Display {index + 1}"
            displays.append(
                DisplayInfo(
                    name=name,
                    x=geometry.x(),
                    y=geometry.y(),
                    width=geometry.width(),
                    height=geometry.height(),
                    primary=screen == primary,
                )
            )
        return tuple(displays)

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(self._build_sidebar())
        self.pages = QStackedWidget()
        self.capture_page = self._build_content()
        self.preferences_page = self._build_preferences()
        self.pages.addWidget(self.capture_page)
        self.pages.addWidget(self.preferences_page)
        root_layout.addWidget(self.pages, 1)
        self.setCentralWidget(root)
        self.recording_shortcut = QShortcut(QKeySequence(self.settings.value("preferences/shortcut", "Ctrl+Shift+R", type=str)), self)
        self.recording_shortcut.activated.connect(self._toggle_recording)

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(208)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(22, 26, 22, 22)
        layout.setSpacing(12)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        brand_icon = QLabel()
        brand_icon.setPixmap(app_icon().pixmap(QSize(34, 34)))
        brand_icon.setAccessibleName("Vellune logo")
        brand_row.addWidget(brand_icon)
        brand = QLabel(APP_NAME.upper())
        brand.setObjectName("brand")
        brand.setAccessibleName(APP_NAME)
        brand_row.addWidget(brand)
        brand_row.addStretch(1)
        layout.addLayout(brand_row)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("color: #334656;")
        layout.addWidget(divider)

        capture_button = QPushButton("Capture")
        capture_button.setObjectName("railButton")
        capture_button.setCheckable(True)
        capture_button.setChecked(True)
        capture_button.setAccessibleName("Capture screen")
        capture_button.clicked.connect(lambda: self._show_page(0))
        layout.addWidget(capture_button)
        preferences_button = QPushButton("Preferences")
        preferences_button.setObjectName("railButton")
        preferences_button.setCheckable(True)
        preferences_button.setAccessibleName("Open preferences")
        preferences_button.clicked.connect(lambda: self._show_page(1))
        layout.addWidget(preferences_button)
        self.capture_button = capture_button
        self.preferences_button = preferences_button
        layout.addStretch(1)

        display_caption = QLabel("DETECTED DISPLAYS")
        display_caption.setObjectName("railCaption")
        layout.addWidget(display_caption)
        display_value = QLabel(str(len(self.displays)))
        display_value.setObjectName("railValue")
        self.display_value = display_value
        layout.addWidget(display_value)

        backend_caption = QLabel("SESSION")
        backend_caption.setObjectName("railCaption")
        layout.addWidget(backend_caption)
        backend_value = QLabel(os.environ.get("XDG_SESSION_TYPE", "Unknown").title())
        backend_value.setObjectName("railValue")
        layout.addWidget(backend_value)

        local_caption = QLabel("Local only. Nothing is uploaded.")
        local_caption.setObjectName("railCaption")
        local_caption.setWordWrap(True)
        layout.addWidget(local_caption)
        return sidebar

    def _build_content(self) -> QWidget:
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()
        header.setSpacing(14)
        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)
        title = QLabel("Ready when you are.")
        title.setObjectName("pageTitle")
        heading_group.addWidget(title)
        subtitle = QLabel("Choose what to capture, then press Start recording.")
        subtitle.setObjectName("pageSubtitle")
        heading_group.addWidget(subtitle)
        header.addLayout(heading_group, 1)
        self.recording_details = QLabel("No recording in progress")
        self.recording_details.setObjectName("recordingDetails")
        self.recording_details.setWordWrap(True)
        self.recording_details.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        header.addWidget(self.recording_details, 0)
        self.status_badge = QLabel("Ready")
        self.status_badge.setObjectName("statusBadge")
        header.addWidget(self.status_badge, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(header)

        source_panel = QFrame()
        source_panel.setObjectName("panel")
        source_layout = QVBoxLayout(source_panel)
        source_layout.setContentsMargins(20, 18, 20, 18)
        source_layout.setSpacing(12)

        source_title = QLabel("What should be recorded?")
        source_title.setObjectName("sectionTitle")
        source_layout.addWidget(source_title)
        source_subtitle = QLabel("The highlighted screens will be included in the video.")
        source_subtitle.setObjectName("sectionSubtitle")
        source_layout.addWidget(source_subtitle)

        self.display_map = DisplayMap(self.displays)
        source_layout.addWidget(self.display_map)

        scope_row = QHBoxLayout()
        scope_row.setSpacing(8)
        self.scope_buttons = {}
        for scope, label in (
            (CaptureScope.PRIMARY, "Primary display"),
            (CaptureScope.SECONDARY, "Second display"),
            (CaptureScope.ALL, "Both displays"),
        ):
            button = QPushButton(label)
            button.setObjectName("scopeButton")
            button.setCheckable(True)
            button.setAccessibleName(f"Capture {label.lower()}")
            button.clicked.connect(lambda checked, selected_scope=scope: self._apply_scope(selected_scope))
            if scope is CaptureScope.SECONDARY and len(self.displays) < 2:
                button.setEnabled(False)
                button.setToolTip("Connect a second display to enable this option")
            if scope is CaptureScope.ALL:
                button.setText("Both displays" if len(self.displays) == 2 else "All displays")
            self.scope_buttons[scope] = button
            scope_row.addWidget(button, 1)
        source_layout.addLayout(scope_row)

        self.scope_hint = QLabel()
        self.scope_hint.setObjectName("meta")
        source_layout.addWidget(self.scope_hint)
        layout.addWidget(source_panel)

        audio_panel = QFrame()
        audio_panel.setObjectName("panel")
        audio_layout = QVBoxLayout(audio_panel)
        audio_layout.setContentsMargins(20, 18, 20, 18)
        audio_layout.setSpacing(10)
        audio_header = QHBoxLayout()
        audio_title = QLabel("Audio")
        audio_title.setObjectName("sectionTitle")
        audio_header.addWidget(audio_title)
        audio_header.addStretch(1)
        audio_button = QPushButton("Choose sources")
        audio_button.setObjectName("audioButton")
        audio_button.clicked.connect(self._choose_audio)
        audio_header.addWidget(audio_button)
        audio_layout.addLayout(audio_header)

        self.audio_summary = QLabel()
        self.audio_summary.setObjectName("meta")
        self.audio_summary.setWordWrap(True)
        audio_layout.addWidget(self.audio_summary)
        layout.addWidget(audio_panel)

        footer = QHBoxLayout()
        footer.setSpacing(12)
        output_group = QVBoxLayout()
        output_group.setSpacing(3)
        output_label = QLabel("SAVE TO")
        output_label.setObjectName("meta")
        output_group.addWidget(output_label)
        self.output_value = QLabel(str(self.output_directory))
        self.output_value.setObjectName("sectionSubtitle")
        self.output_value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        output_group.addWidget(self.output_value)
        self.storage_summary = QLabel()
        self.storage_summary.setObjectName("storageSummary")
        output_group.addWidget(self.storage_summary)
        footer.addLayout(output_group, 1)

        change_button = QPushButton("Change")
        change_button.setObjectName("secondaryButton")
        change_button.clicked.connect(self._change_output_directory)
        footer.addWidget(change_button)

        self.start_button = QPushButton("Start recording")
        self.start_button.setObjectName("primaryButton")
        self.start_button.clicked.connect(self._toggle_recording)
        footer.addWidget(self.start_button)
        layout.addLayout(footer)

        self._update_audio_summary()
        return content

    def _load_profile(self) -> RecordingProfile:
        return RecordingProfile(
            fps=int(self.settings.value("preferences/fps", 30, type=int)),
            max_width=int(self.settings.value("preferences/max_width", 0, type=int)),
            max_height=int(self.settings.value("preferences/max_height", 0, type=int)),
            bitrate=int(self.settings.value("preferences/bitrate", 4_000_000, type=int)),
            capture_cursor=self.settings.value("preferences/capture_cursor", True, type=bool),
            microphone_device=str(self.settings.value("preferences/microphone_device", "default", type=str)),
            system_device=str(self.settings.value("preferences/system_device", "@DEFAULT_MONITOR@", type=str)),
        )

    def _build_preferences(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(18)

        title = QLabel("Preferences")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Set defaults for future recordings. Changes apply to the next recording.")
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        recording_group = QGroupBox("Recording")
        recording_form = QFormLayout(recording_group)
        recording_form.setContentsMargins(18, 18, 18, 18)
        recording_form.setVerticalSpacing(12)

        self.fps_combo = QComboBox()
        for label, value in (("15 fps · compact", 15), ("24 fps · cinematic", 24), ("30 fps · balanced", 30), ("60 fps · smooth", 60)):
            self.fps_combo.addItem(label, value)
        self._select_combo_data(self.fps_combo, self.profile.fps)
        self.fps_combo.currentIndexChanged.connect(self._save_profile)
        recording_form.addRow("Frame rate", self.fps_combo)

        self.resolution_combo = QComboBox()
        for label, value in (("Native resolution", "native"), ("Up to 1920 × 1080", "1080p"), ("Up to 1280 × 720", "720p")):
            self.resolution_combo.addItem(label, value)
        current_resolution = "native"
        if self.profile.max_width == 1920 and self.profile.max_height == 1080:
            current_resolution = "1080p"
        elif self.profile.max_width == 1280 and self.profile.max_height == 720:
            current_resolution = "720p"
        self._select_combo_data(self.resolution_combo, current_resolution)
        self.resolution_combo.currentIndexChanged.connect(self._save_profile)
        recording_form.addRow("Maximum resolution", self.resolution_combo)

        self.quality_combo = QComboBox()
        for label, value in (("Compact · 2 Mbps", 2_000_000), ("Balanced · 4 Mbps", 4_000_000), ("High · 8 Mbps", 8_000_000)):
            self.quality_combo.addItem(label, value)
        self._select_combo_data(self.quality_combo, self.profile.bitrate)
        self.quality_combo.currentIndexChanged.connect(self._save_profile)
        recording_form.addRow("Video quality", self.quality_combo)

        self.cursor_checkbox = QCheckBox("Include the pointer in the recording")
        self.cursor_checkbox.setChecked(self.profile.capture_cursor)
        self.cursor_checkbox.setAccessibleName("Include pointer in recording")
        self.cursor_checkbox.toggled.connect(self._save_profile)
        recording_form.addRow("Pointer", self.cursor_checkbox)
        layout.addWidget(recording_group)

        audio_group = QGroupBox("Audio devices")
        audio_form = QFormLayout(audio_group)
        audio_form.setContentsMargins(18, 18, 18, 18)
        audio_form.setVerticalSpacing(12)
        self.microphone_device_combo = QComboBox()
        self._populate_audio_combo(
            self.microphone_device_combo,
            self.audio_availability.microphone_devices,
            self.profile.microphone_device,
            "Default microphone",
            "default",
        )
        self.microphone_device_combo.currentIndexChanged.connect(self._save_profile)
        audio_form.addRow("Microphone", self.microphone_device_combo)
        self.system_device_combo = QComboBox()
        self._populate_audio_combo(
            self.system_device_combo,
            self.audio_availability.system_devices,
            self.profile.system_device,
            "Default PC audio",
            "@DEFAULT_MONITOR@",
        )
        self.system_device_combo.currentIndexChanged.connect(self._save_profile)
        audio_form.addRow("PC audio", self.system_device_combo)
        layout.addWidget(audio_group)

        behavior_group = QGroupBox("Behavior")
        behavior_form = QFormLayout(behavior_group)
        behavior_form.setContentsMargins(18, 18, 18, 18)
        behavior_form.setVerticalSpacing(12)
        self.theme_combo = QComboBox()
        for label, value in (("System appearance", "system"), ("Light", "light"), ("Dark", "dark")):
            self.theme_combo.addItem(label, value)
        self._select_combo_data(self.theme_combo, str(self.settings.value("preferences/theme", "system", type=str)))
        self.theme_combo.currentIndexChanged.connect(self._theme_changed)
        behavior_form.addRow("Appearance", self.theme_combo)
        self.shortcut_edit = QKeySequenceEdit(QKeySequence(str(self.settings.value("preferences/shortcut", "Ctrl+Shift+R", type=str))))
        self.shortcut_edit.setAccessibleName("Recording keyboard shortcut")
        self.shortcut_edit.keySequenceChanged.connect(self._shortcut_changed)
        behavior_form.addRow("App shortcut", self.shortcut_edit)
        shortcut_hint = QLabel("Works while this app is focused.")
        shortcut_hint.setObjectName("preferenceDescription")
        shortcut_hint.setWordWrap(True)
        behavior_form.addRow("", shortcut_hint)
        layout.addWidget(behavior_group)

        permissions_row = QHBoxLayout()
        permission_hint = QLabel("Screen and audio consent is remembered for this Linux user.")
        permission_hint.setObjectName("preferenceDescription")
        permission_hint.setWordWrap(True)
        permissions_row.addWidget(permission_hint, 1)
        reset_button = QPushButton("Reset permissions")
        reset_button.setObjectName("secondaryButton")
        reset_button.clicked.connect(self._reset_permissions)
        permissions_row.addWidget(reset_button)
        layout.addLayout(permissions_row)
        layout.addStretch(1)
        return page

    @staticmethod
    def _select_combo_data(combo: QComboBox, value) -> None:
        index = combo.findData(value)
        combo.setCurrentIndex(index if index >= 0 else 0)

    @staticmethod
    def _populate_audio_combo(
        combo: QComboBox,
        devices: tuple[AudioDevice, ...],
        selected: str,
        default_label: str,
        default_value: str,
    ) -> None:
        combo.addItem(default_label, default_value)
        for device in devices:
            combo.addItem(device.description, device.name)
        index = combo.findData(selected)
        combo.setCurrentIndex(index if index >= 0 else 0)

    def _save_profile(self) -> None:
        if not hasattr(self, "fps_combo"):
            return
        resolution = self.resolution_combo.currentData()
        max_width, max_height = {
            "native": (0, 0),
            "1080p": (1920, 1080),
            "720p": (1280, 720),
        }.get(resolution, (0, 0))
        self.profile = RecordingProfile(
            fps=int(self.fps_combo.currentData()),
            max_width=max_width,
            max_height=max_height,
            bitrate=int(self.quality_combo.currentData()),
            capture_cursor=self.cursor_checkbox.isChecked(),
            microphone_device=str(self.microphone_device_combo.currentData()),
            system_device=str(self.system_device_combo.currentData()),
        )
        self.settings.setValue("preferences/fps", self.profile.fps)
        self.settings.setValue("preferences/max_width", self.profile.max_width)
        self.settings.setValue("preferences/max_height", self.profile.max_height)
        self.settings.setValue("preferences/bitrate", self.profile.bitrate)
        self.settings.setValue("preferences/capture_cursor", self.profile.capture_cursor)
        self.settings.setValue("preferences/microphone_device", self.profile.microphone_device)
        self.settings.setValue("preferences/system_device", self.profile.system_device)
        self.settings.sync()
        if hasattr(self, "audio_summary"):
            self._update_audio_summary()

    def _show_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        self.capture_button.setChecked(index == 0)
        self.preferences_button.setChecked(index == 1)

    def _theme_changed(self) -> None:
        self.settings.setValue("preferences/theme", self.theme_combo.currentData())
        self.settings.sync()
        self._apply_theme()

    def _shortcut_changed(self, sequence: QKeySequence) -> None:
        sequence_text = sequence.toString(QKeySequence.SequenceFormat.NativeText)
        self.settings.setValue("preferences/shortcut", sequence_text)
        self.settings.sync()
        if hasattr(self, "recording_shortcut"):
            self.recording_shortcut.setKey(sequence)

    def _reset_permissions(self) -> None:
        answer = QMessageBox.question(
            self,
            "Reset permissions?",
            "The next recording will ask again for screen and selected audio permissions.",
            QMessageBox.StandardButton.Cancel | QMessageBox.StandardButton.Reset,
        )
        if answer == QMessageBox.StandardButton.Reset:
            self.permission_settings.remove("permissions")
            self.permission_settings.sync()
            self._show_message("Permissions reset", "The app will ask for consent before the next recording.")

    def _apply_theme(self) -> None:
        theme = str(self.settings.value("preferences/theme", "system", type=str))
        if theme == "dark":
            dark = True
        elif theme == "light":
            dark = False
        else:
            palette = QApplication.palette()
            dark = palette.color(QPalette.ColorRole.Window).lightness() < 128
        self.setStyleSheet(APP_STYLE + (DARK_STYLE if dark else ""))
        if hasattr(self, "display_map"):
            self.display_map.set_dark_theme(dark)

    def _offer_partial_recovery(self) -> None:
        recordings = partial_recordings(self.output_directory)
        if not recordings:
            return
        count = len(recordings)
        answer = QMessageBox.question(
            self,
            "Partial recording found",
            f"{count} unfinished recording{'s' if count != 1 else ''} were found in the recording folder. Recover them as separate WebM files?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        recovered = [recover_partial_recording(path) for path in recordings]
        recovered = [path for path in recovered if path is not None]
        if recovered:
            self._show_message("Partial recordings recovered", f"Recovered {len(recovered)} partial recording{'s' if len(recovered) != 1 else ''}.")

    def _apply_scope(self, scope: CaptureScope) -> None:
        selected = select_displays(self.displays, scope)
        if not selected:
            return
        portal_note = (
            " · Select this monitor in the system dialog"
            if is_wayland_session(os.environ.get("XDG_SESSION_TYPE", ""), os.environ.get("WAYLAND_DISPLAY", ""))
            else ""
        )
        self.scope = scope
        for button_scope, button in self.scope_buttons.items():
            button.setChecked(button_scope is scope)
        self.display_map.set_selected(selected)
        if scope is CaptureScope.ALL:
            self.scope_hint.setText(
                f"{len(selected)} displays selected · {combined_bounds(selected).width} × {combined_bounds(selected).height} capture area{portal_note}"
            )
        else:
            display = selected[0]
            self.scope_hint.setText(f"{display.name} · {display.width} × {display.height}{portal_note}")

    def _refresh_displays(self, _screen=None) -> None:
        self.displays = self._read_displays()
        self.display_value.setText(str(len(self.displays)))
        self.display_map.set_displays(self.displays)
        secondary_button = self.scope_buttons[CaptureScope.SECONDARY]
        secondary_button.setEnabled(len(self.displays) >= 2)
        secondary_button.setToolTip(
            "" if len(self.displays) >= 2 else "Connect a second display to enable this option"
        )
        all_button = self.scope_buttons[CaptureScope.ALL]
        all_button.setText("Both displays" if len(self.displays) == 2 else "All displays")
        if not select_displays(self.displays, self.scope):
            self._apply_scope(CaptureScope.PRIMARY)
        else:
            self._apply_scope(self.scope)

    def _choose_audio(self) -> None:
        dialog = AudioDialog(self.audio_mode, self.audio_availability, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.audio_mode = dialog.audio_mode()
            self.settings.setValue("preferences/audio_mode", self.audio_mode.value)
            self.settings.sync()
            self._update_audio_summary()

    def _update_audio_summary(self) -> None:
        summaries = {
            AudioMode.NONE: "Video only · no audio will be recorded",
            AudioMode.MICROPHONE: f"Microphone input · {self.profile.microphone_device}",
            AudioMode.SYSTEM: f"PC audio · {self.profile.system_device}",
            AudioMode.BOTH: f"Microphone + PC audio · mixed into one track · {self.profile.microphone_device} + {self.profile.system_device}",
        }
        self.audio_summary.setText(summaries[self.audio_mode])

    def _change_output_directory(self) -> None:
        selected = QFileDialog.getExistingDirectory(self, "Choose recording folder", str(self.output_directory))
        if selected:
            self.output_directory = Path(selected)
            self.settings.setValue("output/directory", str(self.output_directory))
            self.settings.sync()
            self.output_value.setText(str(self.output_directory))
            self._update_storage_summary()

    def _next_output_path(self) -> Path:
        timestamp = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        candidate = self.output_directory / f"Screen Recording {timestamp}.webm"
        suffix = 2
        while candidate.exists():
            candidate = self.output_directory / f"Screen Recording {timestamp} ({suffix}).webm"
            suffix += 1
        return candidate

    def _toggle_recording(self) -> None:
        if self.recorder.is_recording:
            self._stop_recording()
        else:
            self._start_recording()

    def _request_permissions(self) -> bool:
        wayland = is_wayland_session(
            os.environ.get("XDG_SESSION_TYPE", ""),
            os.environ.get("WAYLAND_DISPLAY", ""),
        )
        required = ["screen"]
        if self.audio_mode in (AudioMode.MICROPHONE, AudioMode.BOTH):
            required.append("microphone")
        if self.audio_mode in (AudioMode.SYSTEM, AudioMode.BOTH):
            required.append("system")
        previously_allowed = {
            key
            for key in required
            if self.permission_settings.value(f"permissions/{key}", False, type=bool)
        }
        if len(previously_allowed) == len(required):
            self._pending_permission_keys = set(required)
            return True

        dialog = PermissionDialog(
            self.scope,
            self.audio_mode,
            previously_allowed,
            wayland,
            self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return False
        self._pending_permission_keys = set(dialog.permission_keys())
        return True

    def _remember_permissions(self) -> None:
        for key in self._pending_permission_keys:
            self.permission_settings.setValue(f"permissions/{key}", True)
        self.permission_settings.sync()
        self._pending_permission_keys.clear()

    def _start_recording(self) -> None:
        selected = select_displays(self.displays, self.scope)
        if not selected:
            self._show_message("No display selected", "Connect a display and choose a capture scope before recording.")
            return
        if not audio_mode_available(self.audio_mode, self.audio_availability):
            self._show_message("Audio sources unavailable", self.audio_availability.detail)
            return
        output_ready, output_detail = validate_output_directory(self.output_directory)
        if not output_ready:
            self._show_message("Recording folder unavailable", output_detail)
            return
        if not self._request_permissions():
            return

        display = combined_bounds(selected) if self.scope is CaptureScope.ALL else selected[0]
        result = self.recorder.start(
            display,
            self.audio_mode,
            self._next_output_path(),
            selected_displays=selected,
            profile=self.profile,
        )
        if not result.success:
            self._pending_permission_keys.clear()
            self._show_message("Recording could not start", result.message)
            return

        self._remember_permissions()
        self.status_badge.setText("Recording")
        self.status_badge.setProperty("recording", True)
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)
        self.start_button.setText("Stop recording")
        self.start_button.setObjectName("stopButton")
        self.start_button.style().unpolish(self.start_button)
        self.start_button.style().polish(self.start_button)
        self.recording_details.setText(f"{self.recorder.capture_summary} · {self._audio_summary_label()}")
        self._low_space_notified = False
        self.elapsed_timer.start()
        self._update_recording_metrics()

    def _stop_recording(self) -> None:
        self.elapsed_timer.stop()
        result = self.recorder.stop()
        self.status_badge.setText("Saved" if result.success else "Error")
        self.status_badge.setProperty("recording", False)
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)
        self.start_button.setText("Start recording")
        self.start_button.setObjectName("primaryButton")
        self.start_button.style().unpolish(self.start_button)
        self.start_button.style().polish(self.start_button)
        self.recording_details.setText("No recording in progress")
        self._low_space_notified = False
        if result.success and result.output_path:
            self._show_completion(result.output_path)
        else:
            detail = result.message
            if result.output_path is not None:
                detail = f"{detail}\n\nPartial output: {result.output_path}"
            self._show_message("Recording error", detail)

    def _update_elapsed(self) -> None:
        seconds = self.recorder.elapsed_seconds
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.status_badge.setText(f"Recording · {hours:02d}:{minutes:02d}:{seconds:02d}")

    def _audio_summary_label(self) -> str:
        return {
            AudioMode.NONE: "video only",
            AudioMode.MICROPHONE: "microphone",
            AudioMode.SYSTEM: "PC audio",
            AudioMode.BOTH: "microphone + PC audio",
        }[self.audio_mode]

    def _update_storage_summary(self) -> None:
        try:
            storage_path = self._storage_probe_path()
            free_bytes = shutil.disk_usage(storage_path).free
        except OSError:
            self.storage_summary.setText("Free space unavailable")
            self.storage_summary.setProperty("warning", True)
            return
        file_size = self.recorder.file_size
        if self.recorder.is_recording:
            text = f"{format_bytes(file_size)} written · {format_bytes(free_bytes)} free · {self.recorder.dropped_frames} dropped frames"
        else:
            location_hint = " on the parent volume" if storage_path != self.output_directory else ""
            text = f"{format_bytes(free_bytes)} free{location_hint}"
        self.storage_summary.setText(text)
        warning = free_bytes < 256 * 1024 * 1024
        self.storage_summary.setProperty("warning", warning)
        self.storage_summary.style().unpolish(self.storage_summary)
        self.storage_summary.style().polish(self.storage_summary)

    def _update_recording_metrics(self) -> None:
        if self.recorder.is_recording:
            self._update_elapsed()
            try:
                free_bytes = shutil.disk_usage(self._storage_probe_path()).free
            except OSError:
                free_bytes = 0
            if free_bytes < CRITICAL_FREE_SPACE_BYTES and not self._low_space_notified:
                self._low_space_notified = True
                self._stop_recording()
                self._show_message(
                    "Recording stopped",
                    "The recording stopped automatically because the recording folder is almost full.",
                )
                return
        self._update_storage_summary()

    def _storage_probe_path(self) -> Path:
        candidate = self.output_directory
        while not candidate.exists() and candidate != candidate.parent:
            candidate = candidate.parent
        return candidate

    def _show_completion(self, output_path: Path) -> None:
        message = QMessageBox(self)
        message.setWindowTitle("Recording saved")
        message.setIcon(QMessageBox.Icon.Information)
        message.setText("Your recording is ready.")
        valid, validation_detail = validate_recording_file(output_path, timeout_seconds=5)
        validation_label = "Playback check passed" if valid else f"Playback check needs attention: {validation_detail}"
        message.setInformativeText(f"{output_path}\n\n{validation_label}")
        reveal = message.addButton("Reveal file", QMessageBox.ButtonRole.AcceptRole)
        message.addButton("Close", QMessageBox.ButtonRole.RejectRole)
        message.exec()
        if message.clickedButton() is reveal:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(output_path.parent)))

    def _show_message(self, title: str, text: str) -> None:
        message = QMessageBox(self)
        message.setWindowTitle(title)
        message.setText(title)
        message.setInformativeText(text)
        message.setIcon(QMessageBox.Icon.Warning)
        message.exec()

    def closeEvent(self, event) -> None:
        if not self.recorder.is_recording:
            event.accept()
            return
        answer = QMessageBox.question(
            self,
            "Stop recording before closing?",
            "A recording is in progress. Stop and save it before closing the app?",
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )
        if answer == QMessageBox.StandardButton.Cancel:
            event.ignore()
            return
        result = self.recorder.stop()
        if not result.success and result.output_path is not None:
            QMessageBox.warning(self, "Partial recording preserved", f"{result.message}\n\n{result.output_path}")
        event.accept()


def main() -> int:
    application = QApplication(sys.argv)
    application.setApplicationName(APP_NAME)
    application.setOrganizationName(APP_NAME)
    application.setWindowIcon(app_icon())
    application.setStyle("Fusion")
    window = RecorderWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
