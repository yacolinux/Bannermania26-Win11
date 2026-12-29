"""Main Window for BannerMania-Linux: Authentic 1989 EGA/VGA Studio with Transmogrify & PNG/PDF export."""

from __future__ import annotations

import json
import math
import random
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from PIL import Image
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QImage, QKeyEvent, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .. import __version__
from ..core.engine import BannerDesign, render_bannermania
from ..core.exporter import export_panoramic_pdf, export_png, export_tiled_pdf
from ..core.presets import (
    BANNER_EFFECTS,
    BANNER_FONTS,
    BANNER_SHAPES,
    COLOR_SCHEMES,
    LENGTH_MODES,
    SCHEME_BY_NAME,
)
from ..core.theme import UI_THEMES, AppSettings, build_stylesheet


def _pil_to_qpixmap(img: Image.Image) -> QPixmap:
    rgb = img.convert("RGB")
    data = rgb.tobytes("raw", "RGB")
    qimg = QImage(data, rgb.width, rgb.height, rgb.width * 3, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(qimg.copy())


class ColorSwatchButton(QPushButton):
    def __init__(self, label: str, hex_color: str, on_pick, parent: Optional[QWidget] = None) -> None:
        super().__init__(label, parent)
        self._label = label
        self._hex = hex_color
        self._on_pick = on_pick
        self.clicked.connect(self._choose)
        self.set_color(hex_color)

    def set_color(self, hex_color: str) -> None:
        self._hex = hex_color
        c = QColor(hex_color)
        lum = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
        fg = "#000000" if lum > 135 else "#FFFFFF"
        self.setText(f"{self._label}: {hex_color.upper()}")
        self.setStyleSheet(
            f"background-color: {hex_color}; color: {fg}; border: 2px solid #FFFFFF; padding: 4px 6px; font-weight: bold;"
        )

    def _choose(self) -> None:
        chosen = QColorDialog.getColor(QColor(self._hex), self, f"Select {self._label}")
        if chosen.isValid():
            self.set_color(chosen.name())
            self._on_pick(chosen.name())


class BannerPreviewArea(QWidget):
    """Panoramic scrollable live preview with Fit-Width, Fit-Height, Zoom, and Sheet Counter."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._pixmap: Optional[QPixmap] = None
        self._mode = "fit_height"  # fit_width, fit_height, manual
        self._zoom = 1.0

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        bar = QHBoxLayout()
        self.info_lbl = QLabel("BANNER PREVIEW")
        self.info_lbl.setObjectName("SectionTitle")
        bar.addWidget(self.info_lbl)
        bar.addStretch(1)

        for lbl, fn in [
            ("FIT ALL", self.set_fit_width),
            ("PANORAMA", self.set_fit_height),
            ("-", lambda: self.adjust_zoom(0.8)),
            ("+", lambda: self.adjust_zoom(1.25)),
        ]:
            b = QPushButton(lbl)
            b.clicked.connect(fn)
            bar.addWidget(b)
        v.addLayout(bar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(False)
        self.scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label = QLabel("Rendering banner...")
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll.setWidget(self.img_label)
        v.addWidget(self.scroll, 1)

    def set_image(self, img: Image.Image, paper_size: str, export_h: int) -> None:
        self._pixmap = _pil_to_qpixmap(img)
        est_w = int(round(img.width * (export_h / max(1, img.height))))
        aspect = 1.414 if paper_size == "A4" else (11.0 / 8.5)
        sheets = max(1, math.ceil(est_w / max(1, export_h * aspect)))
        self.info_lbl.setText(
            f"LIVE BANNER PREVIEW  |  Export: {est_w} x {export_h} px  |  ~{sheets} {paper_size} sheet(s)"
        )
        self._refresh()

    def set_fit_width(self) -> None:
        self._mode = "fit_width"
        self._refresh()

    def set_fit_height(self) -> None:
        self._mode = "fit_height"
        self._refresh()

    def adjust_zoom(self, factor: float) -> None:
        if self._pixmap is None:
            return
        if self._mode != "manual":
            vw = max(120, self.scroll.viewport().width() - 20)
            vh = max(120, self.scroll.viewport().height() - 20)
            self._zoom = min(vw / max(1, self._pixmap.width()), vh / max(1, self._pixmap.height()))
            self._mode = "manual"
        self._zoom = max(0.1, min(3.0, self._zoom * factor))
        self._refresh()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._pixmap is not None and self._mode != "manual":
            self._refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if self._pixmap is not None and self._mode != "manual":
            self._refresh()

    def _refresh(self) -> None:
        if self._pixmap is None:
            return
        vw = max(120, self.scroll.viewport().width() - 20)
        vh = max(120, self.scroll.viewport().height() - 20)
        pw, ph = self._pixmap.width(), self._pixmap.height()
        if self._mode == "fit_width":
            scale = min(vw / max(1, pw), vh / max(1, ph))
        elif self._mode == "fit_height":
            scale = min(1.0, (vh * 0.90) / max(1, ph))
            if pw * scale < vw * 0.95:
                scale = min(vw / max(1, pw), vh / max(1, ph))
        else:
            scale = self._zoom
        tw = max(40, int(pw * scale))
        th = max(40, int(ph * scale))
        scaled = self._pixmap.scaled(tw, th, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.img_label.setPixmap(scaled)
        self.img_label.resize(scaled.size())


class MainWindow(QMainWindow):
    """BannerMania-Linux 1989 EGA/VGA Desktop Banner Studio."""

    def __init__(self) -> None:
        super().__init__()
        self.settings = AppSettings.load()
        self.design = BannerDesign(
            tractor_holes=self.settings.tractor_holes,
            dot_matrix=self.settings.dot_matrix_effect,
            show_page_breaks=self.settings.show_page_breaks,
            paper_size=self.settings.paper_size,
        )
        self._history: List[BannerDesign] = []

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(90)
        self._timer.timeout.connect(self.refresh_preview)

        self.setWindowTitle(f"BannerMania-Linux v{__version__}  —  Retro Banner Studio (1989)")
        self.resize(1320, 860)
        self.setMinimumSize(1040, 700)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- Top Classic BannerMania Bar ---
        topbar = QFrame()
        topbar.setObjectName("TopBar")
        tl = QHBoxLayout(topbar)
        tl.setContentsMargins(14, 8, 14, 8)
        tl.setSpacing(10)

        logo = QLabel("★ BANNERMANIA-LINUX ★")
        logo.setObjectName("LogoTitle")
        tl.addWidget(logo)
        tl.addStretch(1)

        btn_trans = QPushButton("⚡ TRANSMOGRIFY! [T]")
        btn_trans.setObjectName("TransmogrifyBtn")
        btn_trans.clicked.connect(self.transmogrify)
        tl.addWidget(btn_trans)

        btn_undo = QPushButton("◄ UNDO")
        btn_undo.clicked.connect(self.undo_transmogrify)
        tl.addWidget(btn_undo)

        btn_open = QPushButton("OPEN .BM")
        btn_open.clicked.connect(self.load_project)
        btn_save = QPushButton("SAVE .BM")
        btn_save.clicked.connect(self.save_project)
        tl.addWidget(btn_open)
        tl.addWidget(btn_save)

        tl.addWidget(QLabel("UI:"))
        self.ui_theme_cb = QComboBox()
        for key, th in UI_THEMES.items():
            self.ui_theme_cb.addItem(th.name, key)
        idx = self.ui_theme_cb.findData(self.settings.ui_theme)
        if idx >= 0:
            self.ui_theme_cb.setCurrentIndex(idx)
        self.ui_theme_cb.currentIndexChanged.connect(self._on_ui_theme_changed)
        tl.addWidget(self.ui_theme_cb)
        root.addWidget(topbar)

        # --- Main Workspace ---
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(10, 10, 10, 10)
        bv.setSpacing(10)

        # Top Half: Live Panoramic Banner Preview
        prev_box = QFrame()
        prev_box.setObjectName("RetroPanel")
        pv = QVBoxLayout(prev_box)
        pv.setContentsMargins(10, 8, 10, 10)
        self.preview = BannerPreviewArea()
        pv.addWidget(self.preview, 1)
        bv.addWidget(prev_box, 5)

        # Bottom Half: 4-Column Classic BannerMania Control Deck
        deck = QHBoxLayout()
        deck.setSpacing(10)

        # Column 1: Text & Layout
        col1 = QFrame()
        col1.setObjectName("RetroPanel")
        c1v = QVBoxLayout(col1)
        c1v.addWidget(self._section("1. TEXT & LAYOUT"))
        f1 = QFormLayout()
        self.line1_ed = QLineEdit(self.design.line1)
        self.line1_ed.textChanged.connect(self._on_controls_changed)
        f1.addRow("Line 1:", self.line1_ed)

        self.line2_ed = QLineEdit(self.design.line2)
        self.line2_ed.setPlaceholderText("(optional 2nd line)")
        self.line2_ed.textChanged.connect(self._on_controls_changed)
        f1.addRow("Line 2:", self.line2_ed)

        self.len_cb = QComboBox()
        self.len_cb.addItems(list(LENGTH_MODES.keys()))
        self.len_cb.setCurrentText(self.design.length_mode)
        self.len_cb.currentTextChanged.connect(self._on_controls_changed)
        f1.addRow("Length:", self.len_cb)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(400, 2000)
        self.height_spin.setSingleStep(100)
        self.height_spin.setValue(self.settings.export_height_px)
        self.height_spin.setSuffix(" px")
        self.height_spin.valueChanged.connect(self._on_controls_changed)
        f1.addRow("Export Ht:", self.height_spin)

        self.paper_cb = QComboBox()
        self.paper_cb.addItems(["Letter", "A4"])
        self.paper_cb.setCurrentText(self.design.paper_size)
        self.paper_cb.currentTextChanged.connect(self._on_controls_changed)
        f1.addRow("PDF Paper:", self.paper_cb)
        c1v.addLayout(f1)

        self.tractor_chk = QCheckBox("Tractor-Feed Holes")
        self.tractor_chk.setChecked(self.design.tractor_holes)
        self.tractor_chk.toggled.connect(self._on_controls_changed)
        c1v.addWidget(self.tractor_chk)

        self.breaks_chk = QCheckBox("Show Page-Break Lines")
        self.breaks_chk.setChecked(self.design.show_page_breaks)
        self.breaks_chk.toggled.connect(self._on_controls_changed)
        c1v.addWidget(self.breaks_chk)

        self.dot_chk = QCheckBox("9-Pin Dot-Matrix Texture")
        self.dot_chk.setChecked(self.design.dot_matrix)
        self.dot_chk.toggled.connect(self._on_controls_changed)
        c1v.addWidget(self.dot_chk)
        c1v.addStretch(1)
        deck.addWidget(col1, 3)

        # Column 2: Fonts (14)
        col2 = QFrame()
        col2.setObjectName("RetroPanel")
        c2v = QVBoxLayout(col2)
        c2v.addWidget(self._section("2. FONT (14)"))
        self.font_list = QListWidget()
        for f in BANNER_FONTS:
            self.font_list.addItem(f.name)
        self._select_list_text(self.font_list, self.design.font_name)
        self.font_list.currentTextChanged.connect(self._on_controls_changed)
        c2v.addWidget(self.font_list, 1)
        deck.addWidget(col2, 2)

        # Column 3: Shapes (20) & Special Effects (16)
        col3 = QFrame()
        col3.setObjectName("RetroPanel")
        c3h = QHBoxLayout(col3)
        c3h.setSpacing(8)

        sh_col = QVBoxLayout()
        sh_col.addWidget(self._section("3. SHAPE (20)"))
        self.shape_list = QListWidget()
        self.shape_list.addItems(BANNER_SHAPES)
        self._select_list_text(self.shape_list, self.design.shape)
        self.shape_list.currentTextChanged.connect(self._on_controls_changed)
        sh_col.addWidget(self.shape_list, 1)
        c3h.addLayout(sh_col, 1)

        ef_col = QVBoxLayout()
        ef_col.addWidget(self._section("4. EFFECT (16)"))
        self.effect_list = QListWidget()
        self.effect_list.addItems(BANNER_EFFECTS)
        self._select_list_text(self.effect_list, self.design.effect)
        self.effect_list.currentTextChanged.connect(self._on_controls_changed)
        ef_col.addWidget(self.effect_list, 1)
        c3h.addLayout(ef_col, 1)
        deck.addWidget(col3, 4)

        # Column 4: Color Schemes & Export
        col4 = QFrame()
        col4.setObjectName("RetroPanel")
        c4v = QVBoxLayout(col4)
        c4v.addWidget(self._section("5. COLORS & EXPORT"))

        self.scheme_cb = QComboBox()
        for sc in COLOR_SCHEMES:
            self.scheme_cb.addItem(sc.name)
        self.scheme_cb.currentTextChanged.connect(self._on_scheme_selected)
        c4v.addWidget(self.scheme_cb)

        self.sw_face = ColorSwatchButton("Face", self.design.face_color, lambda c: self._set_color("face_color", c))
        self.sw_alt = ColorSwatchButton("Alt/Grad", self.design.face_alt_color, lambda c: self._set_color("face_alt_color", c))
        self.sw_eff = ColorSwatchButton("3D/Eff", self.design.effect_color, lambda c: self._set_color("effect_color", c))
        self.sw_out = ColorSwatchButton("Outline", self.design.outline_color, lambda c: self._set_color("outline_color", c))
        self.sw_bg = ColorSwatchButton("Paper BG", self.design.bg_color, lambda c: self._set_color("bg_color", c))
        for sw in (self.sw_face, self.sw_alt, self.sw_eff, self.sw_out, self.sw_bg):
            c4v.addWidget(sw)

        c4v.addStretch(1)

        btn_png = QPushButton("EXPORT LONG PNG")
        btn_png.setObjectName("ActionBtn")
        btn_png.clicked.connect(self.do_export_png)
        btn_tiled = QPushButton("EXPORT TILED PDF")
        btn_tiled.clicked.connect(self.do_export_tiled_pdf)
        btn_wide = QPushButton("EXPORT WIDE PDF")
        btn_wide.clicked.connect(self.do_export_wide_pdf)
        c4v.addWidget(btn_png)
        c4v.addWidget(btn_tiled)
        c4v.addWidget(btn_wide)
        deck.addWidget(col4, 3)

        bv.addLayout(deck, 5)
        root.addWidget(body, 1)

        # --- Bottom Status Bar ---
        status = QFrame()
        status.setObjectName("StatusBar")
        sl = QHBoxLayout(status)
        sl.setContentsMargins(14, 5, 14, 5)
        self.status_lbl = QLabel("BANNERMANIA-LINUX  •  Press [T] to Transmogrify!  •  Native Wayland/Qt6  •  Outputs Long PNG & Tiled/Wide PDF")
        self.status_lbl.setObjectName("HintLabel")
        sl.addWidget(self.status_lbl)
        root.addWidget(status)

        self.apply_ui_theme()
        self.refresh_preview()

    def _section(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("SectionTitle")
        return lbl

    def _select_list_text(self, lw: QListWidget, text: str) -> None:
        items = lw.findItems(text, Qt.MatchFlag.MatchExactly)
        if items:
            lw.setCurrentItem(items[0])

    def apply_ui_theme(self) -> None:
        th = UI_THEMES.get(self.settings.ui_theme, UI_THEMES["ega_blue"])
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet(th))

    def _on_ui_theme_changed(self) -> None:
        key = self.ui_theme_cb.currentData()
        if key:
            self.settings.ui_theme = key
            self.settings.save()
            self.apply_ui_theme()

    def _set_color(self, attr: str, hex_color: str) -> None:
        setattr(self.design, attr, hex_color)
        self._timer.start()

    def _on_scheme_selected(self, name: str) -> None:
        sc = SCHEME_BY_NAME.get(name)
        if not sc:
            return
        self.design.face_color = sc.face
        self.design.face_alt_color = sc.face_alt
        self.design.effect_color = sc.effect
        self.design.outline_color = sc.outline
        self.design.bg_color = sc.background
        self.sw_face.set_color(sc.face)
        self.sw_alt.set_color(sc.face_alt)
        self.sw_eff.set_color(sc.effect)
        self.sw_out.set_color(sc.outline)
        self.sw_bg.set_color(sc.background)
        self._timer.start()

    def _sync_from_controls(self) -> None:
        self.design.line1 = self.line1_ed.text()
        self.design.line2 = self.line2_ed.text()
        self.design.length_mode = self.len_cb.currentText()
        self.design.paper_size = self.paper_cb.currentText()
        self.design.tractor_holes = self.tractor_chk.isChecked()
        self.design.show_page_breaks = self.breaks_chk.isChecked()
        self.design.dot_matrix = self.dot_chk.isChecked()
        if self.font_list.currentItem():
            self.design.font_name = self.font_list.currentItem().text()
        if self.shape_list.currentItem():
            self.design.shape = self.shape_list.currentItem().text()
        if self.effect_list.currentItem():
            self.design.effect = self.effect_list.currentItem().text()
        self.settings.export_height_px = self.height_spin.value()

    def _sync_to_controls(self) -> None:
        for w in (self.line1_ed, self.line2_ed, self.len_cb, self.paper_cb, self.tractor_chk, self.breaks_chk, self.dot_chk, self.font_list, self.shape_list, self.effect_list):
            w.blockSignals(True)
        self.line1_ed.setText(self.design.line1)
        self.line2_ed.setText(self.design.line2)
        self.len_cb.setCurrentText(self.design.length_mode)
        self.paper_cb.setCurrentText(self.design.paper_size)
        self.tractor_chk.setChecked(self.design.tractor_holes)
        self.breaks_chk.setChecked(self.design.show_page_breaks)
        self.dot_chk.setChecked(self.design.dot_matrix)
        self._select_list_text(self.font_list, self.design.font_name)
        self._select_list_text(self.shape_list, self.design.shape)
        self._select_list_text(self.effect_list, self.design.effect)
        self.sw_face.set_color(self.design.face_color)
        self.sw_alt.set_color(self.design.face_alt_color)
        self.sw_eff.set_color(self.design.effect_color)
        self.sw_out.set_color(self.design.outline_color)
        self.sw_bg.set_color(self.design.bg_color)
        for w in (self.line1_ed, self.line2_ed, self.len_cb, self.paper_cb, self.tractor_chk, self.breaks_chk, self.dot_chk, self.font_list, self.shape_list, self.effect_list):
            w.blockSignals(False)

    def _on_controls_changed(self) -> None:
        self._sync_from_controls()
        self._timer.start()

    def refresh_preview(self) -> None:
        self._sync_from_controls()
        img = render_bannermania(self.design, height_px=420, include_guides=True)
        self.preview.set_image(img, self.design.paper_size, self.height_spin.value())

    def transmogrify(self) -> None:
        """Classic BannerMania Transmogrify: generate a wild random Font + Shape + Effect + Color Scheme!"""
        self._sync_from_controls()
        self._history.append(BannerDesign(**asdict(self.design)))
        if len(self._history) > 30:
            self._history.pop(0)

        self.design.font_name = random.choice(BANNER_FONTS).name
        self.design.shape = random.choice(BANNER_SHAPES)
        self.design.effect = random.choice(BANNER_EFFECTS)
        sc = random.choice(COLOR_SCHEMES)
        self.design.face_color = sc.face
        self.design.face_alt_color = sc.face_alt
        self.design.effect_color = sc.effect
        self.design.outline_color = sc.outline
        self.design.bg_color = sc.background

        self.scheme_cb.blockSignals(True)
        self.scheme_cb.setCurrentText(sc.name)
        self.scheme_cb.blockSignals(False)

        self._sync_to_controls()
        self.refresh_preview()
        self.status_lbl.setText(
            f"⚡ TRANSMOGRIFIED!  Font: {self.design.font_name}  |  Shape: {self.design.shape}  |  Effect: {self.design.effect}  |  Palette: {sc.name}"
        )

    def undo_transmogrify(self) -> None:
        if not self._history:
            return
        self.design = self._history.pop()
        self._sync_to_controls()
        self.refresh_preview()
        self.status_lbl.setText("Restored previous banner design.")

    def _default_path(self, filename: str) -> str:
        d = Path(self.settings.export_dir)
        d.mkdir(parents=True, exist_ok=True)
        return str(d / filename)

    def do_export_png(self) -> None:
        fn, _ = QFileDialog.getSaveFileName(self, "Export Long Banner PNG", self._default_path("bannermania.png"), "PNG Image (*.png)")
        if not fn:
            return
        self._sync_from_controls()
        img = render_bannermania(self.design, height_px=self.height_spin.value(), include_guides=False)
        export_png(img, Path(fn))
        QMessageBox.information(self, "PNG Exported", f"Saved long panoramic banner ({img.width} x {img.height} px):\n{fn}")

    def do_export_tiled_pdf(self) -> None:
        fn, _ = QFileDialog.getSaveFileName(self, "Export Tiled Multi-Page PDF", self._default_path("bannermania_tiled.pdf"), "PDF Document (*.pdf)")
        if not fn:
            return
        self._sync_from_controls()
        img = render_bannermania(self.design, height_px=self.height_spin.value(), include_guides=False)
        out, pages = export_tiled_pdf(img, Path(fn), paper_size=self.design.paper_size)
        QMessageBox.information(self, "Tiled PDF Exported", f"Saved {pages}-page tiled banner PDF ({self.design.paper_size}):\n{out}")

    def do_export_wide_pdf(self) -> None:
        fn, _ = QFileDialog.getSaveFileName(self, "Export Single Wide Panoramic PDF", self._default_path("bannermania_wide.pdf"), "PDF Document (*.pdf)")
        if not fn:
            return
        self._sync_from_controls()
        img = render_bannermania(self.design, height_px=self.height_spin.value(), include_guides=False)
        out = export_panoramic_pdf(img, Path(fn))
        QMessageBox.information(self, "Wide PDF Exported", f"Saved single-page panoramic banner PDF:\n{out}")

    def save_project(self) -> None:
        fn, _ = QFileDialog.getSaveFileName(self, "Save BannerMania Project", self._default_path("my_banner.bm.json"), "BannerMania Project (*.bm.json)")
        if not fn:
            return
        self._sync_from_controls()
        Path(fn).write_text(json.dumps(asdict(self.design), indent=2), encoding="utf-8")
        self.status_lbl.setText(f"Saved project: {fn}")

    def load_project(self) -> None:
        fn, _ = QFileDialog.getOpenFileName(self, "Open BannerMania Project", self._default_path(""), "BannerMania Project (*.bm.json);;JSON (*.json)")
        if not fn:
            return
        try:
            data = json.loads(Path(fn).read_text(encoding="utf-8"))
            valid = {k: v for k, v in data.items() if k in BannerDesign.__dataclass_fields__}
            self.design = BannerDesign(**valid)
            self._sync_to_controls()
            self.refresh_preview()
            self.status_lbl.setText(f"Loaded project: {fn}")
        except Exception as exc:
            QMessageBox.warning(self, "Load Error", str(exc))

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_T and not isinstance(self.focusWidget(), QLineEdit):
            self.transmogrify()
            return
        super().keyPressEvent(event)
