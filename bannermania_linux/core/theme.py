"""Classic 1989 Brøderbund BannerMania EGA/VGA UI themes and persistent settings."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_EXPORT_DIR = BASE_DIR / "exports"
SETTINGS_FILE = BASE_DIR / "settings.json"


@dataclass(frozen=True)
class UITheme:
    key: str
    name: str
    bg: str
    panel_bg: str
    fg: str
    accent: str
    accent2: str
    btn_bg: str
    btn_fg: str
    sel_bg: str
    sel_fg: str
    border: str
    muted: str


UI_THEMES: Dict[str, UITheme] = {
    "ega_blue": UITheme(
        key="ega_blue",
        name="EGA BannerMania Blue (1989)",
        bg="#000055",
        panel_bg="#0000AA",
        fg="#FFFFFF",
        accent="#FFFF55",
        accent2="#55FFFF",
        btn_bg="#000080",
        btn_fg="#55FFFF",
        sel_bg="#FFFF55",
        sel_fg="#000055",
        border="#55FFFF",
        muted="#AAAAAA",
    ),
    "vga_gray": UITheme(
        key="vga_gray",
        name="VGA DOS Classic Gray",
        bg="#1C222B",
        panel_bg="#2B3442",
        fg="#F0F4F8",
        accent="#FFCC33",
        accent2="#55E0FF",
        btn_bg="#3A4658",
        btn_fg="#FFFFFF",
        sel_bg="#FFCC33",
        sel_fg="#111111",
        border="#8FA3BF",
        muted="#A0B0C4",
    ),
    "cga_retro": UITheme(
        key="cga_retro",
        name="CGA Cyan / Magenta",
        bg="#000000",
        panel_bg="#0C0616",
        fg="#55FFFF",
        accent="#FF55FF",
        accent2="#FFFFFF",
        btn_bg="#140A24",
        btn_fg="#55FFFF",
        sel_bg="#55FFFF",
        sel_fg="#000000",
        border="#FF55FF",
        muted="#AA55AA",
    ),
    "amber_crt": UITheme(
        key="amber_crt",
        name="Amber Monochrome CRT",
        bg="#120A00",
        panel_bg="#1E1100",
        fg="#FFB000",
        accent="#FFE066",
        accent2="#FF9000",
        btn_bg="#261600",
        btn_fg="#FFB000",
        sel_bg="#FFB000",
        sel_fg="#120A00",
        border="#FFB000",
        muted="#996600",
    ),
}


@dataclass
class AppSettings:
    ui_theme: str = "ega_blue"
    paper_size: str = "Letter"
    export_height_px: int = 900
    show_page_breaks: bool = True
    tractor_holes: bool = True
    dot_matrix_effect: bool = False
    export_dir: str = str(DEFAULT_EXPORT_DIR)

    @classmethod
    def load(cls) -> "AppSettings":
        if SETTINGS_FILE.exists():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
                return cls(**valid)
            except Exception:
                pass
        return cls()

    def save(self) -> None:
        try:
            SETTINGS_FILE.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        except Exception:
            pass


def build_stylesheet(theme: UITheme) -> str:
    return f"""
    QMainWindow, QWidget {{
        background-color: {theme.bg};
        color: {theme.fg};
        font-family: "DejaVu Sans Mono", "Liberation Mono", "Courier 10 Pitch", monospace;
        font-size: 13px;
    }}

    QFrame#RetroPanel {{
        background-color: {theme.panel_bg};
        border: 3px ridge {theme.border};
    }}

    QFrame#TopBar {{
        background-color: {theme.panel_bg};
        border-bottom: 3px solid {theme.border};
    }}

    QFrame#StatusBar {{
        background-color: {theme.panel_bg};
        border-top: 2px solid {theme.border};
    }}

    QLabel#LogoTitle {{
        color: {theme.accent};
        font-size: 20px;
        font-weight: bold;
        letter-spacing: 3px;
    }}

    QLabel#SectionTitle {{
        color: {theme.accent};
        font-size: 14px;
        font-weight: bold;
        letter-spacing: 1px;
    }}

    QLabel#HintLabel {{
        color: {theme.muted};
        font-size: 12px;
    }}

    QPushButton {{
        background-color: {theme.btn_bg};
        color: {theme.btn_fg};
        border: 2px solid {theme.border};
        padding: 6px 12px;
        font-weight: bold;
    }}

    QPushButton:hover {{
        background-color: {theme.sel_bg};
        color: {theme.sel_fg};
    }}

    QPushButton:checked {{
        background-color: {theme.sel_bg};
        color: {theme.sel_fg};
        border: 2px solid {theme.fg};
    }}

    QPushButton#TransmogrifyBtn {{
        background-color: #FF5555;
        color: #FFFF55;
        border: 3px outset #FFFF55;
        font-size: 14px;
        font-weight: bold;
        padding: 8px 16px;
    }}

    QPushButton#TransmogrifyBtn:hover {{
        background-color: #FFFF55;
        color: #AA0000;
    }}

    QPushButton#ActionBtn {{
        background-color: {theme.accent};
        color: {theme.bg};
        border: 2px solid {theme.fg};
        padding: 8px 14px;
        font-size: 13px;
        font-weight: bold;
    }}

    QPushButton#ActionBtn:hover {{
        background-color: {theme.accent2};
        color: #000000;
    }}

    QLineEdit, QComboBox, QSpinBox {{
        background-color: {theme.bg};
        color: {theme.fg};
        border: 2px solid {theme.border};
        padding: 5px 8px;
        selection-background-color: {theme.sel_bg};
        selection-color: {theme.sel_fg};
    }}

    QComboBox QAbstractItemView {{
        background-color: {theme.panel_bg};
        color: {theme.fg};
        border: 2px solid {theme.border};
        selection-background-color: {theme.sel_bg};
        selection-color: {theme.sel_fg};
    }}

    QListWidget {{
        background-color: {theme.bg};
        color: {theme.fg};
        border: 2px solid {theme.border};
        outline: none;
    }}

    QListWidget::item {{
        padding: 5px 8px;
    }}

    QListWidget::item:selected {{
        background-color: {theme.sel_bg};
        color: {theme.sel_fg};
        font-weight: bold;
    }}

    QCheckBox {{
        spacing: 8px;
        color: {theme.fg};
    }}

    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border: 2px solid {theme.border};
        background-color: {theme.bg};
    }}

    QCheckBox::indicator:checked {{
        background-color: {theme.accent};
    }}

    QScrollArea {{
        border: 2px solid {theme.border};
        background-color: #101018;
    }}

    QScrollBar:horizontal, QScrollBar:vertical {{
        background: {theme.bg};
        border: 1px solid {theme.border};
        height: 14px;
        width: 14px;
    }}

    QScrollBar::handle:horizontal, QScrollBar::handle:vertical {{
        background: {theme.accent2};
        min-width: 28px;
        min-height: 28px;
    }}
    """
