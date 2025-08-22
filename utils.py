# utils.py
import sys
import os
from dataclasses import dataclass
from typing import List
from PyQt5.QtCore import QStandardPaths

# Import constants from the config file
from config import DEFAULT_THRESHOLDS, SOUND_FILES


# ---------- Asset Handling for PyInstaller ----------
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Construct the full sound paths using the utility function
SOUNDS = {name: resource_path(path) for name, path in SOUND_FILES.items()}


# ---------- Dynamic Stylesheets ----------
def get_light_stylesheet(bg_color="#f5f7fb", touch_mode=False):
    button_padding = "12px 18px" if touch_mode else "8px 12px"
    font_size = "12pt" if touch_mode else "10pt"
    return f"""
    QWidget {{ background: {bg_color}; color: #1f2328; font-size: {font_size}; }}
    QFrame#card {{ background: #ffffff; border: 1px solid #d0d7de; border-radius: 14px; }}
    QFrame#card[urgent="true"] {{ border: 2px solid #E69F00; }}
    QLineEdit, QComboBox, QSpinBox, QTextEdit {{ background: #ffffff; color: #222; border: 1px solid #d0d7de; border-radius: 10px; padding: 8px 10px; }}
    QPushButton, QToolButton {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2ea043, stop:1 #22924b); color: white; border: none; padding: {button_padding}; border-radius: 10px; }}
    QPushButton:hover, QToolButton:hover {{ background: #1f7a39; }}
    QPushButton#secondary, QToolButton#secondary {{ background: #6c757d; }}
    QPushButton#secondary:hover, QToolButton#secondary:hover {{ background: #5a6268; }}
    QPushButton#danger, QToolButton#danger {{ background: #dc3545; }}
    QPushButton#danger:hover, QToolButton#danger:hover {{ background: #c82333; }}
    QPushButton#toggle, QToolButton#toggle {{ background: #5a6268; }}
    QPushButton#toggle:hover, QToolButton#toggle:hover {{ background: #4e555b; }}
    QProgressBar {{ background: #eef1f4; border: 1px solid #d0d7de; border-radius: 7px; height: 12px; text-align: center; }}
    QProgressBar::chunk {{ background-color: #66cc66; border-radius: 7px; }}
    QTableWidget {{ background: #ffffff; border: 1px solid #d0d7de; border-radius: 10px; }}
    QLabel#header {{ font-size: 28px; font-weight: bold; color: #0D47A1; }}
    """



def get_dark_stylesheet(touch_mode=False):
    button_padding = "12px 18px" if touch_mode else "8px 12px"
    font_size = "12pt" if touch_mode else "10pt"
    return f"""
    QWidget {{ background: #24292f; color: #d1d5da; font-size: {font_size}; }}
    QFrame#card {{ background: #2d333b; border: 1px solid #444c56; border-radius: 14px; }}
    QFrame#card[urgent="true"] {{ border: 2px solid #F0E442; }}
    QLineEdit, QComboBox, QSpinBox, QTextEdit {{ background: #2d333b; color: #e6edf3; border: 1px solid #444c56; border-radius: 10px; padding: 8px 10px; }}
    QPushButton, QToolButton {{ background: #2ea043; color: #fff; border: none; padding: {button_padding}; border-radius: 10px; }}
    QPushButton:hover, QToolButton:hover {{ background: #238636; }}
    QPushButton#secondary, QToolButton#secondary {{ background: #57606a; color: #fff; }}
    QPushButton#secondary:hover, QToolButton#secondary:hover {{ background: #6e7781; }}
    QPushButton#danger, QToolButton#danger {{ background: #f85149; color: #fff; }}
    QPushButton#danger:hover, QToolButton#danger:hover {{ background: #da3633; }}
    QPushButton#toggle, QToolButton#toggle {{ background: #57606a; color: #fff; }}
    QPushButton#toggle:hover, QToolButton#toggle:hover {{ background: #6e7781; }}
    QProgressBar {{ background: #30363d; border: 1px solid #444c56; border-radius: 7px; height: 12px; text-align: center; }}
    QProgressBar::chunk {{ background-color: #66cc66; border-radius: 7px; }}
    QTableWidget {{ background: #2d333b; border: 1px solid #444c56; border-radius: 10px; }}
    QLabel#header {{ font-size: 28px; font-weight: bold; color: #B3E5FC; }}
    """


# ---------- Utility Functions and Data Classes ----------
@dataclass
class RuntimeThreshold:
    seconds: float
    bg: str
    fg: str


def build_runtime_thresholds(sorted_thresholds: List[dict], palette: List[dict]) -> List[RuntimeThreshold]:
    if not sorted_thresholds: sorted_thresholds = DEFAULT_THRESHOLDS.copy()
    sorted_thresholds = sorted(sorted_thresholds, key=lambda t: t["minutes"])
    rt: List[RuntimeThreshold] = []
    for t in sorted_thresholds:
        c = palette[t["colorIndex"]]
        rt.append(RuntimeThreshold(seconds=t["minutes"] * 60, bg=c["hex"], fg=c["text"]))
    last = palette[sorted_thresholds[-1]["colorIndex"]]
    rt.append(RuntimeThreshold(seconds=float("inf"), bg=last["hex"], fg=last["text"]))
    return rt


def color_for_seconds(elapsed: float, runtime_thresholds: List[RuntimeThreshold], palette: List[dict],
                      return_name=False):
    for t in runtime_thresholds:
        if elapsed < t.seconds:
            if return_name:
                name = next((c["name"] for c in palette if c["hex"].lower() == t.bg.lower()), "Custom")
                return t.bg, t.fg, name
            return t.bg, t.fg
    last = runtime_thresholds[-1]
    if return_name:
        name = next((c["name"] for c in palette if c["hex"].lower() == last.bg.lower()), "Custom")
        return last.bg, last.fg, name
    return last.bg, last.fg


def app_data_dir() -> str:
    loc = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
    if not os.path.isdir(loc): os.makedirs(loc, exist_ok=True)
    return loc


def samples_path() -> str:
    return os.path.join(app_data_dir(), "samples.json")