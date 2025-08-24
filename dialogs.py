# dialogs.py
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QFileDialog, QMessageBox, QComboBox, QDialog,
    QTableWidget, QAbstractItemView, QHeaderView, QSpinBox, QCheckBox, QTextEdit,
    QSlider, QFrame, QProgressBar, QRadioButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtMultimedia import QSound

from utils import SOUNDS
from config import COLOR_PALETTES, DEFAULT_PALETTE, UI_DEFAULTS


class HelpDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Help — Sample Timer")
        self.resize(700, 600)
        text = QTextEdit()
        text.setReadOnly(True)
        text.setHtml(
            "<h3>Quick Start</h3>"
            "<ul>"
            "<li><b>Add Sample:</b> Type a name and press Enter or click 'Add'.</li>"
            "<li><b>Pause/Resume:</b> Click the 'Pause' button on a card. It will turn into a 'Resume' button.</li>"
            "<li><b>Snooze:</b> When a timer is overdue (alerting), a 'Snooze' button will appear.</li>"
            "<li><b>Notes:</b> Click the 'Notes' button to add or edit text for a specific timer.</li>"
            "</ul>"
            "<h3>Settings & Customization</h3>"
            "<p>Click the <b>Settings</b> button to open the configuration hub. From there, you can:</p>"
            "<ul>"
            "<li><b>General:</b> Configure sounds, snooze duration, and app behavior like 'Minimize to Tray'.</li>"
            "<li><b>Colors & Thresholds:</b> Choose a color palette and define when timers change color.</li>"
            "<li><b>Appearance & Layout:</b> Visually adjust the size and fonts of the timer cards using a live preview. Enable Touch-Friendly UI for larger controls.</li>"
            "</ul>"
            "<h3>Keyboard Shortcuts</h3>"
            "<ul>"
            "<li><b>Ctrl+N:</b> Focus the 'Add Sample' input box.</li>"
            "<li><b>Ctrl+F:</b> Focus the 'Search' input box.</li>"
            "<li><b>Ctrl+D:</b> Toggle between Light and Dark mode.</li>"
            "<li><b>F11:</b> Toggle full-screen mode.</li>"
            "</ul>"
        )
        close_btn = QPushButton("Close")
        layout = QVBoxLayout(self)
        layout.addWidget(text)
        layout.addWidget(close_btn, 0, alignment=Qt.AlignRight)
        close_btn.clicked.connect(self.accept)


class NotesDialog(QDialog):
    def __init__(self, parent, current_notes):
        super().__init__(parent)
        self.setWindowTitle("Sample Notes")
        self.resize(400, 300)
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlainText(current_notes)
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)
        layout = QVBoxLayout(self)
        layout.addWidget(self.notes_edit)
        layout.addWidget(self.save_btn)

    def get_notes(self):
        return self.notes_edit.toPlainText()


class BulkAddDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Bulk Add Samples")
        self.resize(400, 300)
        self.instructions = QLabel("Enter one sample name per line or separate by commas.")
        self.text_edit = QTextEdit()
        self.add_btn = QPushButton("Add Samples")
        self.add_btn.clicked.connect(self.accept)
        layout = QVBoxLayout(self)
        layout.addWidget(self.instructions)
        layout.addWidget(self.text_edit)
        layout.addWidget(self.add_btn)

    def get_names(self):
        text = self.text_edit.toPlainText()
        lines = text.split('\n')
        names = []
        for line in lines:
            parts = [name.strip() for name in line.split(',') if name.strip()]
            names.extend(parts)
        return [name for name in names if name]


class SoundOverrideDialog(QDialog):
    def __init__(self, parent, current_override):
        super().__init__(parent)
        self.setWindowTitle("Set Timer Sound")
        self.sound_choice = current_override

        self.sound_combo = QComboBox()
        self._populate_sound_choices()

        self.browse_btn = QPushButton("Browse…")
        self.test_btn = QPushButton("Test Sound")
        self.save_btn = QPushButton("Save")

        self.browse_btn.clicked.connect(self._browse_sound)
        self.test_btn.clicked.connect(self._test_sound)
        self.save_btn.clicked.connect(self.accept)

        layout = QGridLayout(self)
        layout.addWidget(QLabel("Alert Sound:"), 0, 0)
        layout.addWidget(self.sound_combo, 0, 1)
        layout.addWidget(self.browse_btn, 0, 2)
        layout.addWidget(self.test_btn, 1, 1)
        layout.addWidget(self.save_btn, 2, 2)

    def _populate_sound_choices(self):
        self.sound_combo.clear()
        self.sound_combo.addItem("Default (Global Setting)", "Default")
        for key, path in SOUNDS.items():
            self.sound_combo.addItem(f"{key} (built-in)", path)

        if self.sound_choice and self.sound_choice not in SOUNDS.values() and self.sound_choice != "Default":
            self.sound_combo.addItem(os.path.basename(self.sound_choice), self.sound_choice)

        index_to_set = self.sound_combo.findData(self.sound_choice)
        if index_to_set != -1:
            self.sound_combo.setCurrentIndex(index_to_set)

    def _browse_sound(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Sound File", "", "WAV files (*.wav)")
        if path:
            self.sound_choice = path
            self._populate_sound_choices()

    def _test_sound(self):
        path = self.sound_combo.currentData()
        if path == "Default":
            QMessageBox.information(self, "Sound Test", "This timer will use the global sound setting.")
            return
        if path and os.path.isfile(path):
            QSound.play(path)
        else:
            QMessageBox.warning(self, "Sound", "Sound file not found.")

    def get_sound(self):
        return self.sound_combo.currentData()


class GeneralSettingsDialog(QDialog):
    def __init__(self, parent, sound_on, sound_choice, minimize_to_tray, ui_template):
        super().__init__(parent)
        self.setWindowTitle("General Settings")
        self.sound_choice = sound_choice

        self.sound_checkbox = QCheckBox("Enable alert sound");
        self.sound_checkbox.setChecked(sound_on)
        self.sound_combo = QComboBox()
        self._populate_sound_choices()

        self.sound_browse_btn = QPushButton("Browse…")
        self.sound_test_btn = QPushButton("Test Sound")
        self.snooze_spin = QSpinBox();
        self.snooze_spin.setRange(1, 60);
        self.snooze_spin.setValue(ui_template.get("snooze_minutes", 5));
        self.snooze_spin.setSuffix(" min")

        self.alarm_duration_spin = QSpinBox()
        self.alarm_duration_spin.setRange(1, 30)
        self.alarm_duration_spin.setValue(ui_template.get("alarm_duration_ms", 5000) // 1000)
        self.alarm_duration_spin.setSuffix(" sec")

        self.tray_checkbox = QCheckBox("Minimize to tray on close");
        self.tray_checkbox.setChecked(minimize_to_tray)

        self.normal_alarm_spin = QSpinBox()
        self.normal_alarm_spin.setRange(1, 1440)
        self.normal_alarm_spin.setValue(ui_template.get("normal_alarm_minutes", 150))
        self.normal_alarm_spin.setSuffix(" min")

        self.urgent_alarm_spin = QSpinBox()
        self.urgent_alarm_spin.setRange(1, 1440)
        self.urgent_alarm_spin.setValue(ui_template.get("urgent_alarm_minutes", 60))
        self.urgent_alarm_spin.setSuffix(" min")

        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)

        sound_row = QHBoxLayout();
        sound_row.addWidget(self.sound_checkbox);
        sound_row.addStretch();
        sound_row.addWidget(QLabel("Global Alert Sound:"));
        sound_row.addWidget(self.sound_combo);
        sound_row.addWidget(self.sound_browse_btn);
        sound_row.addWidget(self.sound_test_btn)

        alerts_grid = QGridLayout()
        alerts_grid.addWidget(QLabel("Snooze time:"), 0, 0)
        alerts_grid.addWidget(self.snooze_spin, 0, 1)
        alerts_grid.addWidget(QLabel("Alarm sound duration:"), 1, 0)
        alerts_grid.addWidget(self.alarm_duration_spin, 1, 1)
        alerts_grid.addWidget(QLabel("Normal Timer Alarm At:"), 2, 0)
        alerts_grid.addWidget(self.normal_alarm_spin, 2, 1)
        alerts_grid.addWidget(QLabel("Urgent Timer Alarm At:"), 3, 0)
        alerts_grid.addWidget(self.urgent_alarm_spin, 3, 1)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h3>Sound & Alerts</h3>"))
        layout.addLayout(sound_row)
        layout.addLayout(alerts_grid)
        layout.addSpacing(20)
        layout.addWidget(QLabel("<h3>Application Behavior</h3>"))
        layout.addWidget(self.tray_checkbox)
        layout.addStretch()
        layout.addWidget(self.save_btn, 0, Qt.AlignRight)

        self.sound_browse_btn.clicked.connect(self._browse_sound)
        self.sound_test_btn.clicked.connect(self._test_sound)

    def _populate_sound_choices(self):
        self.sound_combo.clear()
        for key, path in SOUNDS.items():
            self.sound_combo.addItem(f"{key} (built-in)", path)

        if self.sound_choice and self.sound_choice not in SOUNDS.values():
            self.sound_combo.addItem(os.path.basename(self.sound_choice), self.sound_choice)

        index_to_set = self.sound_combo.findData(self.sound_choice)
        if index_to_set != -1:
            self.sound_combo.setCurrentIndex(index_to_set)

    def _browse_sound(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Sound File", "", "WAV files (*.wav)");
        if path:
            self.sound_choice = path
            self._populate_sound_choices()

    def _test_sound(self):
        path = self.sound_combo.currentData()
        if path and os.path.isfile(path):
            QSound.play(path)
        else:
            QMessageBox.warning(self, "Sound", "Sound file not found.")

    def get_values(self):
        return {
            "sound_on": self.sound_checkbox.isChecked(),
            "sound_choice": self.sound_combo.currentData(),
            "minimize_to_tray": self.tray_checkbox.isChecked(),
            "snooze_minutes": self.snooze_spin.value(),
            "alarm_duration_ms": self.alarm_duration_spin.value() * 1000,
            "normal_alarm_minutes": self.normal_alarm_spin.value(),
            "urgent_alarm_minutes": self.urgent_alarm_spin.value()
        }


class ColorSettingsDialog(QDialog):
    def __init__(self, parent, normal_thresholds, urgent_thresholds, ui_template):
        super().__init__(parent)
        self.setWindowTitle("Color & Threshold Settings")
        self.resize(600, 500)
        self.normal_thresholds = [t.copy() for t in normal_thresholds]
        self.urgent_thresholds = [t.copy() for t in urgent_thresholds]
        self.ui_template = ui_template
        self.palette = COLOR_PALETTES.get(self.ui_template.get("color_palette", "Default"), DEFAULT_PALETTE)
        self.editing_mode = "normal"

        self.normal_radio = QRadioButton("Normal Thresholds")
        self.normal_radio.setChecked(True)
        self.urgent_radio = QRadioButton("Urgent Thresholds")
        self.normal_radio.toggled.connect(self._on_mode_switched)

        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("<b>Editing:</b>"))
        mode_layout.addWidget(self.normal_radio)
        mode_layout.addWidget(self.urgent_radio)
        mode_layout.addStretch()

        self.table = QTableWidget(0, 2, self)
        self.table.setHorizontalHeaderLabels(["Minutes", "Color"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._populate_table()

        self.add_row_btn = QPushButton("Add Threshold");
        self.add_row_btn.setObjectName("secondary")
        self.del_row_btn = QPushButton("Remove Selected");
        self.del_row_btn.setObjectName("danger")
        self.palette_combo = QComboBox();
        self.palette_combo.addItems(COLOR_PALETTES.keys());
        self.palette_combo.setCurrentText(self.ui_template.get("color_palette", "Default"))

        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)

        thresholds_bar = QHBoxLayout();
        thresholds_bar.addWidget(self.add_row_btn);
        thresholds_bar.addWidget(self.del_row_btn);
        thresholds_bar.addStretch()

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h3>Color Palette</h3>"))
        layout.addWidget(self.palette_combo)
        layout.addSpacing(20)
        layout.addWidget(QLabel("<h3>Color Thresholds</h3>"))
        layout.addLayout(mode_layout)
        layout.addWidget(self.table)
        layout.addLayout(thresholds_bar)
        layout.addStretch()
        layout.addWidget(self.save_btn, 0, Qt.AlignRight)

        self.add_row_btn.clicked.connect(self._on_add_row)
        self.del_row_btn.clicked.connect(self._on_del_row)
        self.palette_combo.currentTextChanged.connect(self._on_palette_change)

    def _save_current_table(self):
        thresholds = self._collect_thresholds_from_table()
        if self.editing_mode == "normal":
            self.normal_thresholds = thresholds
        else:
            self.urgent_thresholds = thresholds

    def _populate_table(self):
        self.table.setRowCount(0)
        thresholds = self.normal_thresholds if self.editing_mode == "normal" else self.urgent_thresholds
        for t in thresholds:
            self._add_row_to_table(t["minutes"], t["colorIndex"])

    def _on_mode_switched(self):
        # The call to _save_current_table is now redundant here because
        # changes are saved as they happen, but it's harmless to leave.
        self._save_current_table()
        self.editing_mode = "urgent" if self.urgent_radio.isChecked() else "normal"
        self._populate_table()

    def _on_palette_change(self, palette_name):
        self.palette = COLOR_PALETTES.get(palette_name, DEFAULT_PALETTE)
        self._populate_table()

    def _add_row_to_table(self, minutes=0, color_index=0):
        r = self.table.rowCount();
        self.table.insertRow(r);
        spin = QSpinBox();
        spin.setRange(0, 24 * 60);
        spin.setValue(minutes);
        self.table.setCellWidget(r, 0, spin);
        combo = QComboBox()
        for i, c in enumerate(self.palette): combo.addItem(f'{c["name"]}', i)
        combo.setCurrentIndex(color_index);
        self.table.setCellWidget(r, 1, combo)

        # Connect signals to save changes immediately
        spin.valueChanged.connect(self._save_current_table)
        combo.currentIndexChanged.connect(self._save_current_table)

    def _on_add_row(self):
        self._add_row_to_table(0, 0)

    def _on_del_row(self):
        rows = sorted({i.row() for i in self.table.selectedIndexes()}, reverse=True)
        for r in rows:
            self.table.removeRow(r)

        # If all rows have been removed, add a new default one back.
        if self.table.rowCount() == 0:
            self._add_row_to_table(0, 0)

    def _collect_thresholds_from_table(self):
        out = []
        for r in range(self.table.rowCount()):
            minutes = self.table.cellWidget(r, 0).value();
            color_index = self.table.cellWidget(r, 1).currentData()
            if minutes >= 0: out.append({"minutes": int(minutes), "colorIndex": int(color_index)})
        out.sort(key=lambda x: x["minutes"]);
        return out

    def get_values(self):
        self._save_current_table()
        return {
            "thresholds": self.normal_thresholds,
            "urgent_thresholds": self.urgent_thresholds,
            "color_palette": self.palette_combo.currentText()
        }


class AppearanceSettingsDialog(QDialog):
    def __init__(self, parent, ui_template):
        super().__init__(parent)
        self.setWindowTitle("Appearance & Layout Settings")
        self.ui_template = dict(ui_template)

        self.name_font_spin = QSpinBox();
        self.name_font_spin.setRange(10, 72);
        self.name_font_spin.setValue(
            int(self.ui_template.get("sample_name_font_pt", UI_DEFAULTS["sample_name_font_pt"])))
        self.timer_font_spin = QSpinBox();
        self.timer_font_spin.setRange(12, 72);
        self.timer_font_spin.setValue(int(self.ui_template.get("timer_font_pt", UI_DEFAULTS["timer_font_pt"])))
        self.width_slider = QSlider(Qt.Horizontal);
        self.width_slider.setRange(280, 520);
        self.width_slider.setValue(int(self.ui_template.get("card_target_width", UI_DEFAULTS["card_target_width"])))
        self.height_slider = QSlider(Qt.Horizontal);
        self.height_slider.setRange(200, 400);
        self.height_slider.setValue(int(self.ui_template.get("card_height", UI_DEFAULTS["card_height"])))
        self.spacing_slider = QSlider(Qt.Horizontal);
        self.spacing_slider.setRange(4, 20);
        self.spacing_slider.setValue(int(self.ui_template.get("card_spacing", UI_DEFAULTS["card_spacing"])))
        self.show_progress_check = QCheckBox("Show progress bar");
        self.show_progress_check.setChecked(bool(self.ui_template.get("show_progress", True)))
        self.touch_mode_check = QCheckBox("Touch-Friendly UI (larger controls)");
        self.touch_mode_check.setChecked(self.ui_template.get("touch_mode", False))
        self.save_btn = QPushButton("Save")

        self._create_preview_card()

        controls_layout = QGridLayout()
        controls_layout.addWidget(QLabel("Sample Name Font Size:"), 0, 0);
        controls_layout.addWidget(self.name_font_spin, 0, 1)
        controls_layout.addWidget(QLabel("Timer Font Size:"), 1, 0);
        controls_layout.addWidget(self.timer_font_spin, 1, 1)
        controls_layout.addWidget(QLabel("Card Width:"), 2, 0);
        controls_layout.addWidget(self.width_slider, 2, 1)
        controls_layout.addWidget(QLabel("Card Height:"), 3, 0);
        controls_layout.addWidget(self.height_slider, 3, 1)
        controls_layout.addWidget(QLabel("Internal Spacing:"), 4, 0);
        controls_layout.addWidget(self.spacing_slider, 4, 1)
        controls_layout.addWidget(self.show_progress_check, 5, 0, 1, 2)
        controls_layout.addWidget(self.touch_mode_check, 6, 0, 1, 2)

        content_layout = QHBoxLayout()
        content_layout.addLayout(controls_layout)
        content_layout.addWidget(self.preview_card, 1)

        footer_layout = QHBoxLayout()
        footer_layout.addStretch()
        footer_layout.addWidget(self.save_btn)

        root_layout = QVBoxLayout()
        root_layout.addLayout(content_layout)
        root_layout.addLayout(footer_layout)

        self.setLayout(root_layout)

        self.name_font_spin.valueChanged.connect(self._update_preview_card)
        self.timer_font_spin.valueChanged.connect(self._update_preview_card)
        self.width_slider.valueChanged.connect(self._update_preview_card)
        self.height_slider.valueChanged.connect(self._update_preview_card)
        self.spacing_slider.valueChanged.connect(self._update_preview_card)
        self.show_progress_check.toggled.connect(self._update_preview_card)
        self.touch_mode_check.toggled.connect(self._update_preview_card)
        self.save_btn.clicked.connect(self.accept)

        self._update_preview_card()

    def _create_preview_card(self):
        self.preview_card = QFrame();
        self.preview_card.setObjectName("card")
        self.preview_name = QLabel("Sample Name");
        self.preview_name.setWordWrap(True)
        self.preview_status = QLabel("00:00");
        self.preview_status.setAlignment(Qt.AlignCenter)
        self.preview_progress = QProgressBar();
        self.preview_progress.setValue(50)

        self.preview_pause = QPushButton("Pause")
        self.preview_done = QPushButton("Done")
        self.preview_delete = QPushButton("Delete")

        btn_row = QHBoxLayout()
        btn_row.addWidget(self.preview_pause);
        btn_row.addWidget(self.preview_done);
        btn_row.addStretch();
        btn_row.addWidget(self.preview_delete)

        self.preview_layout = QVBoxLayout(self.preview_card)
        self.preview_layout.addWidget(self.preview_name)
        self.preview_layout.addWidget(self.preview_status)
        self.preview_layout.addWidget(self.preview_progress)
        self.preview_layout.addLayout(btn_row)

    def _update_preview_card(self):
        width = self.width_slider.value()
        height = self.height_slider.value()
        spacing = self.spacing_slider.value()
        self.preview_card.setFixedSize(width, height)
        self.preview_layout.setSpacing(spacing)

        name_font = QFont();
        name_font.setPointSize(self.name_font_spin.value());
        name_font.setBold(True)
        self.preview_name.setFont(name_font)

        timer_font = QFont();
        timer_font.setPointSize(self.timer_font_spin.value());
        timer_font.setBold(True)
        self.preview_status.setFont(timer_font)
        self.preview_status.setStyleSheet("background:#66cc66; color:#ffffff; border-radius:10px; padding:6px;")

        self.preview_progress.setVisible(self.show_progress_check.isChecked())
        button_padding = "12px 18px" if self.touch_mode_check.isChecked() else "8px 14px"
        button_style = f"padding: {button_padding};"
        self.preview_pause.setStyleSheet(button_style)
        self.preview_done.setStyleSheet(button_style)
        self.preview_delete.setStyleSheet(button_style)

    def get_values(self):
        return {
            "sample_name_font_pt": self.name_font_spin.value(),
            "timer_font_pt": self.timer_font_spin.value(),
            "card_target_width": self.width_slider.value(),
            "card_height": self.height_slider.value(),
            "card_spacing": self.spacing_slider.value(),
            "show_progress": self.show_progress_check.isChecked(),
            "touch_mode": self.touch_mode_check.isChecked()
        }


class SettingsDialog(QDialog):
    def __init__(self, parent, thresholds, urgent_thresholds, sound_on, sound_choice, dark_mode, minimize_to_tray,
                 ui_template):
        super().__init__(parent)
        self.setWindowTitle("Settings Hub")
        self.parent = parent
        self.thresholds = thresholds
        self.urgent_thresholds = urgent_thresholds
        self.sound_on = sound_on
        self.sound_choice = sound_choice
        self.dark_mode = dark_mode
        self.minimize_to_tray = minimize_to_tray
        self.ui_template = ui_template

        self.general_btn = QPushButton("General Settings")
        self.colors_btn = QPushButton("Colors & Thresholds")
        self.appearance_btn = QPushButton("Appearance & Layout")
        self.reset_all_btn = QPushButton("Reset All Samples");
        self.reset_all_btn.setObjectName("danger")
        self.close_btn = QPushButton("Close")

        self.general_btn.clicked.connect(self.open_general_settings)
        self.colors_btn.clicked.connect(self.open_color_settings)
        self.appearance_btn.clicked.connect(self.open_appearance_settings)
        self.reset_all_btn.clicked.connect(parent.reset_all_samples)
        self.close_btn.clicked.connect(self.accept)

        layout = QVBoxLayout(self)
        layout.addWidget(self.general_btn)
        layout.addWidget(self.colors_btn)
        layout.addWidget(self.appearance_btn)
        layout.addStretch()
        layout.addWidget(self.reset_all_btn)
        layout.addWidget(self.close_btn)

    def open_general_settings(self):
        dlg = GeneralSettingsDialog(self, self.sound_on, self.sound_choice, self.minimize_to_tray, self.ui_template)
        if dlg.exec_() == QDialog.Accepted:
            vals = dlg.get_values()
            self.sound_on = vals["sound_on"]
            self.sound_choice = vals["sound_choice"]
            self.minimize_to_tray = vals["minimize_to_tray"]
            self.ui_template["snooze_minutes"] = vals["snooze_minutes"]
            self.ui_template["alarm_duration_ms"] = vals["alarm_duration_ms"]
            self.ui_template["normal_alarm_minutes"] = vals["normal_alarm_minutes"]
            self.ui_template["urgent_alarm_minutes"] = vals["urgent_alarm_minutes"]

    def open_color_settings(self):
        dlg = ColorSettingsDialog(self, self.thresholds, self.urgent_thresholds, self.ui_template)
        if dlg.exec_() == QDialog.Accepted:
            vals = dlg.get_values()
            self.thresholds = vals["thresholds"]
            self.urgent_thresholds = vals["urgent_thresholds"]
            self.ui_template["color_palette"] = vals["color_palette"]

    def open_appearance_settings(self):
        dlg = AppearanceSettingsDialog(self, self.ui_template)
        if dlg.exec_() == QDialog.Accepted:
            vals = dlg.get_values()
            self.ui_template.update(vals)
