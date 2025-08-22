# config.py

# ---------- Palettes, Defaults, and Themes ----------
DEFAULT_PALETTE = [
    {"name": "Green", "hex": "#66cc66", "text": "#ffffff"},
    {"name": "Light Yellow", "hex": "#cccc66", "text": "#333333"},
    {"name": "Yellow", "hex": "#cccc00", "text": "#333333"},
    {"name": "Orange", "hex": "#ff9800", "text": "#ffffff"},
    {"name": "Red", "hex": "#dc3545", "text": "#ffffff"},
    {"name": "Blue", "hex": "#2196F3", "text": "#ffffff"},
    {"name": "Purple", "hex": "#9C27B0", "text": "#ffffff"},
    {"name": "Gray", "hex": "#6c757d", "text": "#ffffff"},
]

COLORBLIND_FRIENDLY_PALETTE = [
    {"name": "Blue", "hex": "#0072B2", "text": "#ffffff"},
    {"name": "Sky Blue", "hex": "#56B4E9", "text": "#000000"},
    {"name": "Green", "hex": "#009E73", "text": "#ffffff"},
    {"name": "Yellow", "hex": "#F0E442", "text": "#000000"},
    {"name": "Orange", "hex": "#E69F00", "text": "#000000"},
    {"name": "Reddish", "hex": "#D55E00", "text": "#ffffff"},
    {"name": "Purple", "hex": "#CC79A7", "text": "#000000"},
    {"name": "Gray", "hex": "#6c757d", "text": "#ffffff"},
]

COLOR_PALETTES = {
    "Default": DEFAULT_PALETTE,
    "Colorblind Friendly": COLORBLIND_FRIENDLY_PALETTE
}

DEFAULT_THRESHOLDS = [
    {"minutes": 30, "colorIndex": 0},
    {"minutes": 60, "colorIndex": 1},
    {"minutes": 90, "colorIndex": 2},
    {"minutes": 120, "colorIndex": 3},
    {"minutes": 150, "colorIndex": 4},
]
# --- NEW: Default thresholds for timers marked as "Urgent" ---
DEFAULT_URGENT_THRESHOLDS = [
    {"minutes": 15, "colorIndex": 1}, # Light Yellow
    {"minutes": 30, "colorIndex": 2}, # Yellow
    {"minutes": 45, "colorIndex": 3}, # Orange
    {"minutes": 60, "colorIndex": 4}, # Red
]
# ----------------------------------------------------------------


# Sound file paths are kept relative here to avoid circular dependencies
# The full path will be constructed in utils.py
SOUND_FILES = {
    "Default": "sounds/default.wav",
    "Beep": "sounds/beep.wav",
    "Chime": "sounds/chime.wav",
}

UI_DEFAULTS = {
    "timer_font_pt": 22,
    "card_target_width": 360,
    "show_progress": True,
    "card_density": "Comfortable",
    "snooze_minutes": 5,
    "touch_mode": False,
    "color_palette": "Default",
    "sample_name_font_pt": 18,
    "card_height": 280,
    "card_spacing": 10,
    "alarm_duration_ms": 5000,      # NEW: Alarm plays for 5 seconds
    "urgent_alarm_minutes": 60,   # NEW: Urgent timers are due in 60 minutes
}

DENSITY_TO_PADDING = {"Comfortable": 16, "Cozy": 12, "Compact": 8}
GRID_H_SPACING = 14

THEME_COLORS = {
    "Default": "#f5f7fb",
    "Mint Green": "#E0F2F1",
    "Seafoam Green": "#B2DFDB",
    "Teal": "#A7FFEB",
    "Sky Blue": "#E1F5FE",
    "Light Blue": "#B3E5FC",
    "Powder Blue": "#BBDEFB",
}