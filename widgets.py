# widgets.py

import time
import os
from typing import Callable, List

from PyQt5.QtWidgets import (
    QDialog, QFrame, QLabel, QLineEdit, QProgressBar, QToolButton,
    QHBoxLayout, QVBoxLayout, QSizePolicy, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QDateTime, QObject, QEvent, pyqtSignal, QTimer, QUrl
from PyQt5.QtGui import QFont
from PyQt5.QtMultimedia import QSoundEffect  # UPDATED: Import QSoundEffect

# Import necessary components from our new modules
from utils import color_for_seconds
from dialogs import NotesDialog, SoundOverrideDialog
from config import UI_DEFAULTS


class TimerBox(QFrame):
    alertRaised = pyqtSignal(str)
    stateChanged = pyqtSignal()

    def __init__(self, name: str, thresholds_provider: Callable,
                 sound_on: bool, sound_choice: str, remove_callback: Callable,
                 ui_template: dict, palette: List[dict], start_elapsed_sec: int = 0):
        super().__init__()
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.sample_name = name
        self.creation_epoch = int(time.time())
        self.start_time = QDateTime.currentDateTime()
        self.elapsed_sec = start_elapsed_sec
        self.elapsed_sec = 0
        self.is_done = False
        self.is_paused = False
        self.notes = ""
        self.sound_override = "Default"
        self.snooze_until_epoch = 0
        self.alerted = False
        self._thresholds_provider = thresholds_provider
        self.global_sound_on = sound_on
        self.global_sound_choice = sound_choice
        self.remove_callback = remove_callback
        self.palette = palette
        self.current_color_bg = ""
        self.is_urgent = False  # NEW: State for urgent toggle

        # --- NEW: Use QSoundEffect for more control ---
        self.alert_sound = QSoundEffect()
        # ---------------------------------------------

        self.name_label = QLabel(name);
        self.name_label.setWordWrap(True)
        self.name_editor = QLineEdit(name);
        self.name_editor.hide()
        self.status_label = QLabel("00:00");
        self.status_label.setAlignment(Qt.AlignCenter)
        self.progress_bar = QProgressBar();
        self.progress_bar.setTextVisible(False)

        self.pause_btn = QToolButton();
        self.pause_btn.setText("Pause");
        self.pause_btn.setObjectName("secondary");
        self.pause_btn.setCheckable(True)

        # --- NEW: Urgent Button ---
        self.urgent_btn = QToolButton()
        self.urgent_btn.setText("Urgent")
        self.urgent_btn.setObjectName("secondary")
        self.urgent_btn.setCheckable(True)
        self.urgent_btn.setToolTip("Mark as urgent to use a separate, more aggressive set of thresholds")
        # ---------------------------

        self.done_btn = QToolButton();
        self.done_btn.setText("Done");
        self.done_btn.setObjectName("secondary")
        self.notes_btn = QToolButton();
        self.notes_btn.setText("Notes");
        self.notes_btn.setObjectName("secondary")
        self.sound_btn = QToolButton();
        self.sound_btn.setText("Sound");
        self.sound_btn.setObjectName("secondary")
        self.snooze_btn = QToolButton();
        self.snooze_btn.setText("Snooze");
        self.snooze_btn.setObjectName("secondary");
        self.snooze_btn.hide()
        self.delete_btn = QToolButton();
        self.delete_btn.setText("Delete");
        self.delete_btn.setObjectName("danger")

        # --- UPDATED: Add urgent button to layout ---
        btn_row = QHBoxLayout();
        btn_row.setSpacing(8)
        btn_row.addWidget(self.pause_btn);
        btn_row.addWidget(self.urgent_btn);  # Added
        btn_row.addWidget(self.done_btn);
        btn_row.addWidget(self.notes_btn);
        btn_row.addWidget(self.sound_btn);
        btn_row.addWidget(self.snooze_btn);
        btn_row.addStretch(1);
        btn_row.addWidget(self.delete_btn)
        # -------------------------------------------

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(self.name_label);
        self.layout.addWidget(self.name_editor);
        self.layout.addWidget(self.status_label);
        self.layout.addWidget(self.progress_bar);
        self.layout.addLayout(btn_row)

        shadow = QGraphicsDropShadowEffect(self);
        shadow.setBlurRadius(18);
        shadow.setOffset(0, 3);
        self.setGraphicsEffect(shadow)
        self.ui_template = {};
        self._status_base_style = ""
        self._name_base_style = ""

        self.apply_template(ui_template)

        self.pause_btn.toggled.connect(self.toggle_pause)
        self.done_btn.clicked.connect(self.mark_done)
        self.notes_btn.clicked.connect(self.show_notes_dialog)
        self.sound_btn.clicked.connect(self.show_sound_dialog)
        self.snooze_btn.clicked.connect(self.snooze)
        self.delete_btn.clicked.connect(lambda: self.remove_callback(self))
        self.name_label.mouseDoubleClickEvent = self._start_rename
        self.name_editor.editingFinished.connect(self._finish_rename)
        self.urgent_btn.toggled.connect(self.toggle_urgent)  # NEW connection

    def toggle_urgent(self, is_urgent):
        """Handle the Urgent button being toggled."""
        self.is_urgent = is_urgent
        self.setProperty("urgent", is_urgent)  # For stylesheet targeting
        self.style().unpolish(self)
        self.style().polish(self)
        self.update_display()  # Force an immediate redraw with the new thresholds
        self.stateChanged.emit()

    def apply_template(self, tpl: dict):
        self.ui_template = dict(tpl)
        width = int(tpl.get("card_target_width", UI_DEFAULTS["card_target_width"]))
        height = int(tpl.get("card_height", UI_DEFAULTS["card_height"]))
        spacing = int(tpl.get("card_spacing", UI_DEFAULTS["card_spacing"]))
        self.setFixedSize(width, height)
        self.layout.setSpacing(spacing)
        name_font_pt = int(tpl.get("sample_name_font_pt", UI_DEFAULTS["sample_name_font_pt"]))
        self._name_base_style = f"font-size: {name_font_pt}pt; font-weight: bold;"
        self.name_label.setStyleSheet(self._name_base_style)
        timer_font_pt = int(tpl.get("timer_font_pt", UI_DEFAULTS["timer_font_pt"]))
        self._status_base_style = f"font-size:{timer_font_pt}pt; font-weight:bold; padding:6px; border-radius:10px;"
        self.progress_bar.setVisible(bool(tpl.get("show_progress", True)))
        self.pause_btn.setToolTip("Pause or resume the timer");
        self.done_btn.setToolTip("Mark the timer as complete");
        self.notes_btn.setToolTip("Add or edit notes for this timer");
        self.sound_btn.setToolTip("Set a custom alert sound for this timer");
        self.snooze_btn.setToolTip(f"Snooze alert for {self.ui_template.get('snooze_minutes', 5)} minutes");
        self.delete_btn.setToolTip("Permanently delete this timer")
        self.updateGeometry()

    def update_display(self):
        """Update the timer card's visual state based on the elapsed time and mode (normal/urgent)."""
        m, s = divmod(self.elapsed_sec, 60)
        self.status_label.setText(f"{m:02}:{s:02}")

        # Get the correct set of thresholds (normal or urgent) from the provider
        active_thresholds = self._thresholds_provider(is_urgent=self.is_urgent)

        if active_thresholds and len(active_thresholds) > 1:
            max_val = active_thresholds[-2].seconds
            self.progress_bar.setRange(0, int(max_val))
            self.progress_bar.setValue(min(self.elapsed_sec, self.progress_bar.maximum()))

        bg, fg = color_for_seconds(self.elapsed_sec, active_thresholds, self.palette)

        new_style = f"{self._status_base_style} background:{bg}; color:{fg};"
        if new_style != self.status_label.styleSheet():
            self.status_label.setStyleSheet(new_style)

        progress_chunk_style = f"QProgressBar::chunk {{ background-color: {bg}; border-radius:7px; }}"
        if self.progress_bar.styleSheet() != progress_chunk_style:
            self.progress_bar.setStyleSheet(progress_chunk_style)

        self.current_color_bg = bg

        # The overdue condition is now simple and always in sync with the visuals
        is_overdue = active_thresholds and len(active_thresholds) > 1 and self.elapsed_sec >= active_thresholds[
            -2].seconds
        now_epoch = int(time.time())

        if is_overdue and now_epoch > self.snooze_until_epoch:
            self.snooze_btn.show()
            if not self.alerted:
                self._play_alert()
                self.alerted = True
                self.alertRaised.emit(self.sample_name)
        else:
            self.snooze_btn.hide()
            self.alerted = False
            if self.alert_sound.isPlaying():
                self.alert_sound.stop()

    def _play_alert(self):
        """Play the alert sound for the configured duration."""
        if not self.global_sound_on or self.alert_sound.isPlaying(): return

        sound_to_play = self.sound_override
        if sound_to_play == "Default":
            sound_to_play = self.global_sound_choice

        if sound_to_play and os.path.isfile(sound_to_play):
            self.alert_sound.setSource(QUrl.fromLocalFile(sound_to_play))
            self.alert_sound.setLoopCount(QSoundEffect.Infinite)
            self.alert_sound.play()

            duration_ms = self.ui_template.get("alarm_duration_ms", 5000)
            QTimer.singleShot(duration_ms, self.alert_sound.stop)

    def mark_done(self):
        if self.is_done: return
        self.alert_sound.stop()
        self.is_done = True
        self.name_label.setStyleSheet(f"{self._name_base_style} text-decoration: line-through;")
        self.status_label.setText("Done");
        self.status_label.setStyleSheet(f"{self._status_base_style} background:#6c757d; color:white;");
        self.pause_btn.setEnabled(False);
        self.snooze_btn.hide();
        self.stateChanged.emit()

    def toggle_pause(self, paused):
        self.is_paused = paused
        if self.is_paused:
            self.alert_sound.stop()
            self.pause_btn.setText("Resume");
            self.status_label.setText(f"PAUSED")
        else:
            self.pause_btn.setText("Pause");
            self.update_display()
        self.stateChanged.emit()

    def reset(self):
        self.alert_sound.stop()
        self.start_time = QDateTime.currentDateTime()
        self.elapsed_sec = 0
        self.is_done = False
        self.is_paused = False
        self.snooze_until_epoch = 0
        self.alerted = False
        self.name_label.setStyleSheet(self._name_base_style)
        self.pause_btn.setEnabled(True)
        self.pause_btn.setChecked(False)
        self.update_display()
        self.stateChanged.emit()

    def snooze(self):
        self.alert_sound.stop()
        snooze_seconds = self.ui_template.get("snooze_minutes", 5) * 60
        self.snooze_until_epoch = int(time.time()) + snooze_seconds
        self.snooze_btn.hide();
        self.alerted = False;
        self.stateChanged.emit()

    def to_dict(self):
        """Save the timer's state, including the new 'is_urgent' flag."""
        return {
            "name": self.sample_name, "creation_epoch": self.creation_epoch,
            "start_epoch": int(self.start_time.toSecsSinceEpoch()), "elapsed_sec": int(self.elapsed_sec),
            "is_done": bool(self.is_done), "is_paused": bool(self.is_paused), "notes": self.notes,
            "sound_override": self.sound_override,
            "snooze_until_epoch": self.snooze_until_epoch, "alerted": bool(self.alerted),
            "is_urgent": self.is_urgent,
        }

    def load_from_dict(self, d: dict):
        """Load the timer's state, including the new 'is_urgent' flag."""
        self.sample_name = d.get("name", self.sample_name);
        self.name_label.setText(self.sample_name)
        self.creation_epoch = int(d.get("creation_epoch", int(time.time())))
        self.start_time = QDateTime.fromSecsSinceEpoch(int(d.get("start_epoch", int(time.time()))))
        self.elapsed_sec = int(d.get("elapsed_sec", 0))
        self.is_done = bool(d.get("is_done", False))
        self.is_paused = bool(d.get("is_paused", False))
        self.notes = d.get("notes", "")
        self.sound_override = d.get("sound_override", "Default")
        self.snooze_until_epoch = d.get("snooze_until_epoch", 0)
        self.alerted = bool(d.get("alerted", False))
        self.is_urgent = d.get("is_urgent", False)
        self.urgent_btn.setChecked(self.is_urgent)

        if self.notes: self.notes_btn.setStyleSheet("background-color: #ffc107;")
        if self.sound_override != "Default": self.sound_btn.setStyleSheet("background-color: #2196F3;")

        if self.is_done:
            self.mark_done()
        else:
            now = int(QDateTime.currentDateTime().toSecsSinceEpoch())
            if not self.is_paused:
                self.elapsed_sec = max(self.elapsed_sec, now - self.start_time.toSecsSinceEpoch())
            self.pause_btn.setChecked(self.is_paused)
            self.toggle_pause(self.is_paused)
        self.update_display()

    # --- Methods below this line are unchanged ---
    def set_highlight_text(self, text):
        if not text:
            self.name_label.setText(self.sample_name)
            return
        html_name = self.sample_name.replace("&", "&amp;").replace("<", "&lt;")
        html_text = text.replace("&", "&amp;").replace("<", "&lt;")
        html = html_name.replace(html_text, f"<span style='background-color:yellow; color:black;'>{html_text}</span>")
        self.name_label.setText(html)

    def _start_rename(self, e):
        self.name_editor.setText(self.sample_name);
        self.name_label.hide();
        self.name_editor.show();
        self.name_editor.setFocus();
        self.name_editor.selectAll()

    def _finish_rename(self):
        new_name = self.name_editor.text().strip()
        if new_name and new_name != self.sample_name:
            self.sample_name = new_name;
            self.name_label.setText(new_name);
            self.stateChanged.emit()
        self.name_editor.hide();
        self.name_label.show()

    def show_notes_dialog(self):
        dlg = NotesDialog(self, self.notes)
        if dlg.exec_() == QDialog.Accepted:
            self.notes = dlg.get_notes();
            self.stateChanged.emit()
            if self.notes:
                self.notes_btn.setStyleSheet("background-color: #ffc107;")
            else:
                self.notes_btn.setStyleSheet("")

    def show_sound_dialog(self):
        dlg = SoundOverrideDialog(self, self.sound_override)
        if dlg.exec_() == QDialog.Accepted:
            self.sound_override = dlg.get_sound()
            self.stateChanged.emit()
            if self.sound_override != "Default":
                self.sound_btn.setStyleSheet("background-color: #2196F3;")
            else:
                self.sound_btn.setStyleSheet("")

    def update_tick(self):
        if self.is_done or self.is_paused:
            return
        self.elapsed_sec += 1
        self.update_display()


class ResizeWatcher(QObject):
    def __init__(self, on_resize):
        super().__init__();
        self.on_resize = on_resize

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Resize: self.on_resize()
        return super().eventFilter(obj, event)