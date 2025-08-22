# main_window.py
import sys
import os
import csv
import json
import time
from datetime import datetime, timezone
from typing import List

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QLineEdit,
    QFileDialog, QMessageBox, QScrollArea, QComboBox,
    QToolButton, QMenu, QAction, QSystemTrayIcon, QShortcut, QStatusBar, QCheckBox
)
from PyQt5.QtCore import QTimer, Qt, QDateTime, QSettings
from PyQt5.QtGui import QIcon, QKeySequence

from config import *
from utils import *
from dialogs import *
from widgets import TimerBox, ResizeWatcher
from rabbitmq_client import RabbitMQClient


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sample Timer")
        self.setWindowIcon(QIcon(resource_path("assets/icon.ico")))
        self.settings = QSettings("YourCompany", "SampleTimerApp")
        self._load_settings()
        self.boxes: List[TimerBox] = []
        self._alert_toggle = False

        # --- UI Element Creation (No changes here) ---
        self.header_label = QLabel("H.A ATOLL HOSPITAL");
        self.header_label.setObjectName("header");
        self.header_label.setAlignment(Qt.AlignCenter)
        self.legend_layout = QHBoxLayout();
        self.legend_layout.setAlignment(Qt.AlignCenter)
        self.name_input = QLineEdit();
        self.name_input.setPlaceholderText("Enter Sample Name…")
        self.add_btn = QPushButton("Add");
        self.add_btn.setStatusTip("Add a new sample timer with the entered name (Ctrl+N)")
        self.bulk_add_btn = QPushButton("Bulk Add");
        self.bulk_add_btn.setStatusTip("Add multiple timers from a list of names")
        self.export_btn = QPushButton("Export CSV");
        self.export_btn.setStatusTip("Export all timers to a CSV file")
        self.settings_btn = QPushButton("Settings");
        self.settings_btn.setStatusTip("Configure application settings")
        self.help_btn = QPushButton("Help");
        self.help_btn.setStatusTip("Show the help dialog")
        self.dark_btn = QPushButton("Dark Mode");
        self.dark_btn.setObjectName("toggle");
        self.dark_btn.setStatusTip("Toggle dark mode (Ctrl+D)")
        self.fullscreen_btn = QPushButton("Full Screen");
        self.fullscreen_btn.setObjectName("toggle");
        self.fullscreen_btn.setStatusTip("Toggle full screen mode (F11)")
        self.on_top_check = QCheckBox("Always on Top");
        self.on_top_check.setStatusTip("Keep the window on top of others")
        self.theme_combo = QComboBox();
        self.theme_combo.addItems(THEME_COLORS.keys());
        self.theme_combo.setStatusTip("Select a light color theme")
        saved_theme = self.settings.value("theme_name", "Default")
        self.theme_combo.setCurrentText(saved_theme if saved_theme in THEME_COLORS else "Default")
        top_row = QHBoxLayout();
        top_row.setSpacing(10);
        top_row.addWidget(self.name_input, stretch=2);
        top_row.addWidget(self.add_btn);
        top_row.addWidget(self.bulk_add_btn);
        top_row.addStretch(1);
        top_row.addWidget(self.export_btn);
        top_row.addWidget(self.settings_btn);
        top_row.addWidget(self.help_btn)
        self.search_input = QLineEdit();
        self.search_input.setPlaceholderText("Search…");
        self.search_input.setStatusTip("Filter timers by name (Ctrl+F)")
        self.sort_combo = QComboBox();
        self.sort_combo.addItems(
            ["Newest first", "Oldest first", "Name (A–Z)", "Name (Z–A)", "Time (Longest)", "Time (Shortest)"]);
        self.sort_combo.setStatusTip("Sort the visible timers")
        self.hide_done_btn = QToolButton();
        self.hide_done_btn.setText("Hide Done");
        self.hide_done_btn.setCheckable(True);
        self.hide_done_btn.setObjectName("toggle");
        self.hide_done_btn.setStatusTip("Toggle visibility of completed timers")
        self.hide_paused_btn = QToolButton();
        self.hide_paused_btn.setText("Hide Paused");
        self.hide_paused_btn.setCheckable(True);
        self.hide_paused_btn.setObjectName("toggle");
        self.hide_paused_btn.setStatusTip("Toggle visibility of paused timers")
        self.summary_label = QLabel("Total: 0 | Pending: 0 | Done: 0")
        self.pause_all_btn = QPushButton("Pause All");
        self.pause_all_btn.setStatusTip("Pause all visible running timers")
        self.reset_all_btn = QPushButton("Reset All");
        self.reset_all_btn.setStatusTip("Reset all visible timers")
        ctrl_row = QHBoxLayout();
        ctrl_row.setSpacing(10);
        ctrl_row.addWidget(self.search_input, stretch=1);
        ctrl_row.addWidget(self.sort_combo);
        ctrl_row.addWidget(self.hide_done_btn);
        ctrl_row.addWidget(self.hide_paused_btn);
        ctrl_row.addStretch(1);
        ctrl_row.addWidget(QLabel("Theme:"));
        ctrl_row.addWidget(self.theme_combo);
        ctrl_row.addWidget(self.dark_btn);
        ctrl_row.addWidget(self.fullscreen_btn);
        ctrl_row.addWidget(self.on_top_check);
        ctrl_row.addStretch(1);
        ctrl_row.addWidget(self.summary_label)
        global_actions_row = QHBoxLayout();
        global_actions_row.addStretch();
        global_actions_row.addWidget(self.pause_all_btn);
        global_actions_row.addWidget(self.reset_all_btn);
        global_actions_row.addStretch()
        self.scroll = QScrollArea();
        self.scroll.setWidgetResizable(True)
        self.grid_host = QWidget();
        self.grid = QGridLayout(self.grid_host);
        self.grid.setContentsMargins(12, 12, 12, 24);
        self.grid.setHorizontalSpacing(GRID_H_SPACING);
        self.grid.setVerticalSpacing(GRID_H_SPACING);
        self.grid.setAlignment(Qt.AlignTop | Qt.AlignHCenter);
        self.scroll.setWidget(self.grid_host)
        self.status_bar = QStatusBar()
        root = QVBoxLayout(self);
        root.setContentsMargins(14, 14, 14, 14);
        root.addWidget(self.header_label);
        root.addLayout(self.legend_layout);
        root.addLayout(top_row);
        root.addLayout(ctrl_row);
        root.addLayout(global_actions_row);
        root.addWidget(self.scroll);
        root.addWidget(self.status_bar)

        self._setup_tray_menu()

        # --- UI Signal Connections (No changes here) ---
        self.add_btn.clicked.connect(self.add_sample);
        self.bulk_add_btn.clicked.connect(self.bulk_add_samples);
        self.export_btn.clicked.connect(self.export_csv);
        self.settings_btn.clicked.connect(self.open_settings);
        self.help_btn.clicked.connect(lambda: HelpDialog(self).exec_());
        self.dark_btn.clicked.connect(self.toggle_dark_mode);
        self.fullscreen_btn.clicked.connect(self.toggle_fullscreen);
        self.on_top_check.toggled.connect(self.toggle_on_top);
        self.theme_combo.currentTextChanged.connect(self.apply_theme);
        self.name_input.returnPressed.connect(self.add_sample);
        self.search_input.textChanged.connect(self.relayout_grid);
        self.sort_combo.currentIndexChanged.connect(self.relayout_grid);
        self.hide_done_btn.toggled.connect(self.relayout_grid);
        self.hide_paused_btn.toggled.connect(self.relayout_grid);
        self.pause_all_btn.clicked.connect(self.toggle_pause_all_visible);
        self.reset_all_btn.clicked.connect(self.reset_all_visible)
        self.resize_watcher = ResizeWatcher(self.relayout_grid);
        self.scroll.viewport().installEventFilter(self.resize_watcher);
        self.alert_timer = QTimer(self);
        self.alert_timer.timeout.connect(self._flash_title)

        self.central_timer = QTimer(self);
        self.central_timer.timeout.connect(self.update_all_timers);
        self.central_timer.start(1000)
        self.save_debounce_timer = QTimer(self);
        self.save_debounce_timer.setSingleShot(True);
        self.save_debounce_timer.timeout.connect(self.save_samples);

        self.mq_client = RabbitMQClient()
        if self.mq_client.is_configured:
            self.mq_client.connection_status_changed.connect(self.on_mq_connection_status_changed)
            self.mq_client.message_received.connect(self.on_mq_message_received)
            self.mq_client.connection_failed_permanently.connect(self.on_mq_connection_failed)
            self.mq_client.start()
        else:
            self.status_bar.showMessage("RabbitMQ config error: Check CD4_MESSAGE_BUS environment variable.", 0)

        self._setup_shortcuts()
        self.apply_theme(self.theme_combo.currentText())
        self.load_samples()
        self.restoreGeometry(self.settings.value("geometry", self.saveGeometry()))
        is_on_top = self.settings.value("always_on_top", False, type=bool)
        self.on_top_check.setChecked(is_on_top)
        self.toggle_on_top(is_on_top)

    def on_mq_connection_status_changed(self, status: str):
        self.status_bar.showMessage(f"Message Bus: {status}", 0)

    def on_mq_connection_failed(self):
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Critical)
        msg.setText("Failed to connect to the message bus after multiple attempts.")
        msg.setInformativeText(
            "Please check the network connection and the application configuration. Would you like to try reconnecting now?")
        msg.setWindowTitle("Message Bus Connection Failed")
        reconnect_button = msg.addButton("Reconnect", QMessageBox.AcceptRole)
        msg.addButton(QMessageBox.Cancel)
        msg.exec_()
        if msg.clickedButton() == reconnect_button:
            self.mq_client.start()

    def on_mq_message_received(self, message: dict):
        event_type = message.get("EventType")
        sample_id = message.get("SampleId")
        if not sample_id:
            return

        if event_type == "SampleAcceptedEvent":
            if any(box.sample_name == sample_id for box in self.boxes):
                print(f"Timer for {sample_id} already exists. Ignoring SampleAcceptedEvent.")
                return

            event_time_str = message.get("EventDateTime")
            try:
                if ":" == event_time_str[-3:-2]:
                    event_time_str = event_time_str[:-3] + event_time_str[-2:]

                event_dt_aware = datetime.fromisoformat(event_time_str)
                event_dt_utc = event_dt_aware.astimezone(timezone.utc)
                now_utc = datetime.now(timezone.utc)

                elapsed_seconds = int((now_utc - event_dt_utc).total_seconds())
                if elapsed_seconds < 0:
                    elapsed_seconds = 0

                self._create_box(name=sample_id, start_elapsed_sec=elapsed_seconds)
                self.relayout_grid()
                self.trigger_save()
                print(f"Created timer for {sample_id} with {elapsed_seconds}s elapsed.")

            except (ValueError, TypeError) as e:
                print(f"Could not parse EventDateTime '{event_time_str}': {e}")

        elif event_type == "SampleValidatedEvent":
            box_to_stop = next((box for box in self.boxes if box.sample_name == sample_id), None)
            if box_to_stop and not box_to_stop.is_done:
                box_to_stop.mark_done()
                self.trigger_save()
                print(f"Stopped timer for {sample_id} based on SampleValidatedEvent.")

    # --- THIS METHOD WAS MODIFIED, NOT REMOVED ---
    def _create_box(self, name: str, start_elapsed_sec: int = 0) -> 'TimerBox':
        """Creates a new TimerBox widget, now with an optional starting time."""
        box = TimerBox(name=name, thresholds_provider=self._get_thresholds_provider,
                       sound_on=self.sound_on, sound_choice=self.sound_choice,
                       remove_callback=self.remove_box_confirm,
                       ui_template=self.ui_template, palette=self.palette,
                       start_elapsed_sec=start_elapsed_sec)
        box.alertRaised.connect(self._handle_alert);
        box.stateChanged.connect(self._after_box_change);
        self.boxes.append(box)
        return box

    # --- THIS METHOD HAS BEEN CORRECTED AND RESTORED ---
    def closeEvent(self, event):
        """On close, save settings, save samples, and stop the message client."""
        # Stop the background thread first
        if self.mq_client.is_configured:
            self.mq_client.stop()

        # Save window geometry and timer data
        self.settings.setValue("geometry", self.saveGeometry())
        self.save_samples()

        # Handle minimize-to-tray logic
        if self.minimize_to_tray and self.tray.isVisible():
            self.hide()
            event.ignore()
        else:
            event.accept()

    # --- NO CHANGES TO THE METHODS BELOW THIS LINE ---

    def _get_thresholds_provider(self, is_urgent=False):
        if is_urgent:
            return build_runtime_thresholds(self.urgent_thresholds, self.palette)
        else:
            return build_runtime_thresholds(self.thresholds, self.palette)

    def _setup_tray_menu(self):
        self.tray = QSystemTrayIcon(self);
        self.tray.setIcon(QIcon(resource_path("assets/icon.ico")))
        menu = QMenu()
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.showNormal)
        menu.addAction(show_action)
        menu.addSeparator()
        self.tray_pause_action = QAction("Pause All", self)
        self.tray_pause_action.triggered.connect(self.toggle_pause_all_visible)
        menu.addAction(self.tray_pause_action)
        dark_mode_action = QAction("Toggle Dark Mode", self)
        dark_mode_action.triggered.connect(self.toggle_dark_mode)
        menu.addAction(dark_mode_action)
        menu.addSeparator()
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.exit_app)
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.tray_activated)
        self.tray.show()

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"), self, lambda: self.name_input.setFocus())
        QShortcut(QKeySequence("Ctrl+F"), self, lambda: self.search_input.setFocus())
        QShortcut(QKeySequence("Ctrl+D"), self, self.toggle_dark_mode)
        QShortcut(QKeySequence("F11"), self, self.toggle_fullscreen)

    def _load_settings(self):
        self.thresholds = self._load_thresholds_from_settings("threshold", DEFAULT_THRESHOLDS);
        self.urgent_thresholds = self._load_thresholds_from_settings("urgent_threshold", DEFAULT_URGENT_THRESHOLDS);
        self.ui_template = self._load_ui_template_from_settings()
        self.palette = COLOR_PALETTES.get(self.ui_template.get("color_palette", "Default"), DEFAULT_PALETTE)
        self.sound_on = self.settings.value("sound_on", True, type=bool);
        self.sound_choice = self.settings.value("sound_choice", "Default")
        self.dark_mode = self.settings.value("dark_mode", False, type=bool);
        self.minimize_to_tray = self.settings.value("minimize_to_tray", False, type=bool)

    def _load_thresholds_from_settings(self, key_prefix, default_list) -> List[dict]:
        if self.settings.contains(f"{key_prefix}_count"):
            n = self.settings.value(f"{key_prefix}_count", 0, type=int);
            out = []
            for i in range(n):
                minutes = self.settings.value(f"{key_prefix}_{i}_minutes", 0, type=int);
                color_index = self.settings.value(f"{key_prefix}_{i}_colorIndex", 0, type=int)
                out.append({"minutes": minutes, "colorIndex": color_index})
            return out or default_list.copy()
        return default_list.copy()

    def _load_ui_template_from_settings(self) -> dict:
        tpl = dict(UI_DEFAULTS)
        for key, default_value in UI_DEFAULTS.items():
            value_type = type(default_value)
            if value_type is bool:
                tpl[key] = self.settings.value(key, default_value, type=bool)
            else:
                tpl[key] = self.settings.value(key, default_value, type=value_type)
        return tpl

    def _save_all_settings(self):
        self.settings.setValue("threshold_count", len(self.thresholds))
        for i, t in enumerate(self.thresholds):
            self.settings.setValue(f"threshold_{i}_minutes", t["minutes"]);
            self.settings.setValue(f"threshold_{i}_colorIndex", t["colorIndex"])
        self.settings.setValue("urgent_threshold_count", len(self.urgent_thresholds))
        for i, t in enumerate(self.urgent_thresholds):
            self.settings.setValue(f"urgent_threshold_{i}_minutes", t["minutes"]);
            self.settings.setValue(f"urgent_threshold_{i}_colorIndex", t["colorIndex"])
        for key, value in self.ui_template.items():
            if key in UI_DEFAULTS:
                self.settings.setValue(key, value)
        self.settings.setValue("sound_on", self.sound_on);
        self.settings.setValue("sound_choice", self.sound_choice);
        self.settings.setValue("dark_mode", self.dark_mode);
        self.settings.setValue("minimize_to_tray", self.minimize_to_tray)
        self.settings.setValue("always_on_top", self.on_top_check.isChecked())

    def apply_theme(self, theme_name):
        touch_mode = self.ui_template.get("touch_mode", False)
        if self.dark_mode:
            self.setStyleSheet(get_dark_stylesheet(touch_mode));
            self.theme_combo.setEnabled(False)
        else:
            self.theme_combo.setEnabled(True);
            bg_color = THEME_COLORS.get(theme_name, "#f5f7fb");
            self.setStyleSheet(
                get_light_stylesheet(bg_color, touch_mode))
        self.settings.setValue("theme_name", theme_name)
        self._refresh_legend()

    def _refresh_legend(self):
        while self.legend_layout.count(): self.legend_layout.takeAt(0).widget().deleteLater()
        thresholds_to_show = self.thresholds
        last = 0
        for t in thresholds_to_show:
            color = self.palette[t["colorIndex"]]
            label = QLabel(f"{last} - {t['minutes']}m");
            label.setStyleSheet(
                f"background:{color['hex']}; color:{color['text']}; padding: 3px 8px; border-radius: 8px; font-weight: bold;");
            self.legend_layout.addWidget(label)
            last = t["minutes"]
        if thresholds_to_show:
            color = self.palette[thresholds_to_show[-1]["colorIndex"]]
            label = QLabel(f"> {last}m");
            label.setStyleSheet(
                f"background:{color['hex']}; color:{color['text']}; padding: 3px 8px; border-radius: 8px; font-weight: bold;");
            self.legend_layout.addWidget(label)

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode;
        self.settings.setValue("dark_mode", self.dark_mode)
        if self.dark_mode:
            self.dark_btn.setText("Light Mode")
        else:
            self.dark_btn.setText("Dark Mode")
        self.apply_theme(self.theme_combo.currentText())

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def toggle_on_top(self, checked):
        self.setWindowFlag(Qt.WindowStaysOnTopHint, checked)
        self.show()
        self.settings.setValue("always_on_top", checked)

    def add_sample(self):
        name = self.name_input.text().strip()
        if not name: QMessageBox.warning(self, "Input Error", "Please enter a sample name."); return
        if any(box.sample_name.lower() == name.lower() for box in self.boxes):
            QMessageBox.warning(self, "Duplicate Name", "A timer with this name already exists.");
            return
        self._create_box(name);
        self.name_input.clear();
        self.relayout_grid();
        self.trigger_save()

    def bulk_add_samples(self):
        dlg = BulkAddDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            names = dlg.get_names()
            added_count = 0
            for name in names:
                if not any(box.sample_name.lower() == name.lower() for box in self.boxes):
                    self._create_box(name)
                    added_count += 1
            if added_count > 0:
                self.relayout_grid()
                self.trigger_save()

    def remove_box_confirm(self, box_to_remove: 'TimerBox'):
        reply = QMessageBox.question(self, "Confirm Delete",
                                     f"Are you sure you want to delete '{box_to_remove.sample_name}'?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes: self.boxes.remove(box_to_remove); box_to_remove.setParent(
            None); box_to_remove.deleteLater(); self.relayout_grid(); self.trigger_save()

    def load_samples(self):
        try:
            with open(samples_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
            for d in data: box = self._create_box(d.get("name", "Sample")); box.load_from_dict(d)
        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            print("Warning: Could not decode samples.json.")
        self.relayout_grid()

    def trigger_save(self):
        self.save_debounce_timer.start(2000)

    def save_samples(self):
        try:
            with open(samples_path(), "w", encoding="utf-8") as f:
                json.dump([b.to_dict() for b in self.boxes], f, indent=2)
            self.status_bar.showMessage("Timers saved.", 2000)
        except Exception as e:
            print(f"Failed to save samples: {e}")

    def _after_box_change(self):
        self.relayout_grid();
        self.trigger_save()

    def relayout_grid(self):
        search_text = self.search_input.text().lower();
        hide_done = self.hide_done_btn.isChecked();
        hide_paused = self.hide_paused_btn.isChecked()
        visible_boxes = []
        for box in self.boxes:
            search_match = (
                    not search_text or search_text in box.sample_name.lower() or search_text in box.notes.lower())
            is_hidden = (hide_done and box.is_done) or (hide_paused and box.is_paused)
            if search_match and not is_hidden:
                box.set_highlight_text(search_text)
                visible_boxes.append(box)
                box.show()
            else:
                box.hide()
        sort_key = self.sort_combo.currentText()
        if sort_key == "Oldest first":
            visible_boxes.sort(key=lambda b: b.creation_epoch)
        elif sort_key == "Name (A–Z)":
            visible_boxes.sort(key=lambda b: b.sample_name.lower())
        elif sort_key == "Name (Z–A)":
            visible_boxes.sort(key=lambda b: b.sample_name.lower(), reverse=True)
        elif sort_key == "Time (Longest)":
            visible_boxes.sort(key=lambda b: b.elapsed_sec, reverse=True)
        elif sort_key == "Time (Shortest)":
            visible_boxes.sort(key=lambda b: b.elapsed_sec)
        else:
            visible_boxes.sort(key=lambda b: b.creation_epoch, reverse=True)
        while self.grid.count():
            child = self.grid.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
        vp_width = self.scroll.viewport().width();
        cols = max(1, vp_width // (self.ui_template.get("card_target_width", 340) + GRID_H_SPACING))
        for i, box in enumerate(visible_boxes):
            self.grid.addWidget(box, i // cols, i % cols)
        self._update_summary()

    def update_all_timers(self):
        is_any_running = False
        for box in self.boxes:
            box.update_tick()
            if not box.is_done and not box.is_paused:
                is_any_running = True
        if is_any_running:
            self.pause_all_btn.setText("Pause All")
            self.tray_pause_action.setText("Pause All")
        else:
            self.pause_all_btn.setText("Resume All")
            self.tray_pause_action.setText("Resume All")
        self._update_summary()

    def get_visible_boxes(self) -> List['TimerBox']:
        return [box for box in self.boxes if box.isVisible()]

    def toggle_pause_all_visible(self):
        is_any_running = any(not box.is_paused for box in self.get_visible_boxes() if not box.is_done)
        for box in self.get_visible_boxes():
            if not box.is_done:
                box.pause_btn.setChecked(is_any_running)

    def reset_all_visible(self):
        reply = QMessageBox.question(self, "Confirm Reset", "Are you sure you want to reset all visible timers?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            for box in self.get_visible_boxes():
                box.reset()

    def _update_summary(self):
        total = len(self.boxes)
        done = sum(1 for b in self.boxes if b.is_done)
        overdue = sum(1 for b in self.boxes if b.alerted and not b.is_done)
        summary_text = f"Total: {total} | Pending: {total - done} | Done: {done}"
        if overdue > 0:
            summary_text += f" | <span style='color:red; font-weight:bold;'>Overdue: {overdue}</span>"
        self.summary_label.setText(summary_text)

    def open_settings(self):
        dlg = SettingsDialog(parent=self,
                             thresholds=self.thresholds,
                             urgent_thresholds=self.urgent_thresholds,
                             sound_on=self.sound_on,
                             sound_choice=self.sound_choice,
                             dark_mode=self.dark_mode,
                             minimize_to_tray=self.minimize_to_tray,
                             ui_template=self.ui_template)
        if dlg.exec_():
            self.thresholds = dlg.thresholds
            self.urgent_thresholds = dlg.urgent_thresholds
            self.sound_on = dlg.sound_on
            self.sound_choice = dlg.sound_choice
            self.minimize_to_tray = dlg.minimize_to_tray
            self.ui_template = dlg.ui_template
            self.palette = COLOR_PALETTES.get(self.ui_template.get("color_palette", "Default"), DEFAULT_PALETTE)
            for box in self.boxes:
                box.global_sound_on = self.sound_on
                box.global_sound_choice = self.sound_choice
                box.palette = self.palette
                box.apply_template(self.ui_template)
                box.update_display()
            self._save_all_settings()
            self.relayout_grid()
            self._refresh_legend()
            self.apply_theme(self.theme_combo.currentText())

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV files (*.csv)")
        if not path: return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f);
                writer.writerow(["Name", "Status", "Start Time", "End Time", "Duration (HH:MM:SS)", "Notes"])
                for box in self.boxes:
                    rec = box.to_dict()
                    start_str = QDateTime.fromSecsSinceEpoch(rec['start_epoch']).toString(Qt.ISODate)
                    end_str = QDateTime.fromSecsSinceEpoch(rec['start_epoch'] + rec['elapsed_sec']).toString(
                        Qt.ISODate) if rec['is_done'] else ""
                    duration = time.strftime('%H:%M:%S', time.gmtime(rec['elapsed_sec']))
                    writer.writerow([rec["name"], "Done" if rec["is_done"] else "Pending", start_str, end_str, duration,
                                     rec["notes"]])
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", str(e))
        else:
            QMessageBox.information(self, "Exported", f"Data saved to {path}")

    def reset_all_samples(self):
        reply = QMessageBox.question(self, "Confirm Reset",
                                     "Are you sure you want to delete ALL sample timers? This action cannot be undone.",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            while self.boxes: box = self.boxes.pop(0); box.setParent(None); box.deleteLater()
            self.relayout_grid();
            self.trigger_save()

    def exit_app(self):
        self.close()

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger: self.showNormal(); self.activateWindow()

    def _handle_alert(self, name):
        self.tray.showMessage("Sample Alert", f"Timer '{name}' is due!", QSystemTrayIcon.Warning, 3000)
        if not self.isActiveWindow(): self.alert_timer.start(700)

    def _flash_title(self):
        if any(b.alerted and not b.is_done for b in self.boxes):
            self._alert_toggle = not self._alert_toggle
            self.setWindowTitle("Sample Timer" if self._alert_toggle else "❗️ TIMER ALERT ❗️")
        else:
            self.alert_timer.stop();
            self.setWindowTitle("Sample Timer")