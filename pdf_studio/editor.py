from pdf_studio.core import *
from pdf_studio.core import _CRISP_INK_SINGLE_LUT


# --------------------------------------------------------------------------
# TAB 4: DOLDUR VE İMZALA / EDİTÖR
# --------------------------------------------------------------------------

class ResizablePixmapItem(QGraphicsItem):
    """Image/stamp item with 4 corner drag handles for resizing."""
    HANDLE_SIZE = 12

    def __init__(self, pixmap):
        super().__init__()
        self._pixmap = pixmap
        self._w = float(pixmap.width())
        self._h = float(pixmap.height())
        self._active_handle = None
        self._drag_start_pos = None
        self._drag_start_w = self._w
        self._drag_start_h = self._h
        self._drag_start_item_pos = None
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)

    def boundingRect(self):
        hs = self.HANDLE_SIZE
        return QRectF(-hs/2, -hs/2, self._w + hs, self._h + hs)

    def _corners(self):
        hs = self.HANDLE_SIZE
        return {
            'tl': QRectF(-hs/2, -hs/2, hs, hs),
            'tr': QRectF(self._w - hs/2, -hs/2, hs, hs),
            'bl': QRectF(-hs/2, self._h - hs/2, hs, hs),
            'br': QRectF(self._w - hs/2, self._h - hs/2, hs, hs),
        }

    def _handle_at(self, pos):
        for name, rect in self._corners().items():
            if rect.contains(pos):
                return name
        return None

    def paint(self, painter, option, widget):
        painter.drawPixmap(QRectF(0, 0, self._w, self._h).toRect(), self._pixmap)
        if self.isSelected():
            painter.setPen(QPen(QColor("#D32F2F"), 1.5, Qt.PenStyle.DashLine))
            painter.drawRect(QRectF(0, 0, self._w, self._h))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor("#D32F2F")))
            for rect in self._corners().values():
                painter.drawRect(rect)

    def mousePressEvent(self, event):
        handle = self._handle_at(event.pos())
        if handle:
            self._active_handle = handle
            self._drag_start_pos = event.scenePos()
            self._drag_start_w = self._w
            self._drag_start_h = self._h
            self._drag_start_item_pos = self.pos()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._active_handle:
            delta = event.scenePos() - self._drag_start_pos
            dx, dy = delta.x(), delta.y()
            h = self._active_handle
            self.prepareGeometryChange()
            if h == 'br':
                self._w = max(20, self._drag_start_w + dx)
                self._h = max(20, self._drag_start_h + dy)
            elif h == 'bl':
                new_w = max(20, self._drag_start_w - dx)
                self._h = max(20, self._drag_start_h + dy)
                self.setPos(self._drag_start_item_pos.x() + self._drag_start_w - new_w,
                            self._drag_start_item_pos.y())
                self._w = new_w
            elif h == 'tr':
                self._w = max(20, self._drag_start_w + dx)
                new_h = max(20, self._drag_start_h - dy)
                self.setPos(self._drag_start_item_pos.x(),
                            self._drag_start_item_pos.y() + self._drag_start_h - new_h)
                self._h = new_h
            elif h == 'tl':
                new_w = max(20, self._drag_start_w - dx)
                new_h = max(20, self._drag_start_h - dy)
                self.setPos(self._drag_start_item_pos.x() + self._drag_start_w - new_w,
                            self._drag_start_item_pos.y() + self._drag_start_h - new_h)
                self._w = new_w
                self._h = new_h
            self.update()
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._active_handle:
            self._active_handle = None
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        handle = self._handle_at(event.pos())
        if handle in ('tl', 'br'):
            self.setCursor(QCursor(Qt.CursorShape.SizeFDiagCursor))
        elif handle in ('tr', 'bl'):
            self.setCursor(QCursor(Qt.CursorShape.SizeBDiagCursor))
        else:
            self.setCursor(QCursor(Qt.CursorShape.SizeAllCursor))


# --------------------------------------------------------------------------
# SMART PDF TEXT EDITING HELPERS (VECTOR FONTS, BG COLOR SAMPLER, OVERLAYS)
# --------------------------------------------------------------------------
_FONT_TABLE_MAP = {
    "times": ("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"),
    "georgia": ("georgia.ttf", "georgiab.ttf", "georgiai.ttf", "georgiaz.ttf"),
    "cambria": ("cambria.ttc", "cambriab.ttf", "cambriai.ttf", "cambriaz.ttf"),
    "palatino": ("pala.ttf", "palab.ttf", "palai.ttf", "palabi.ttf"),
    "garamond": ("gara.ttf", "garabd.ttf", "garait.ttf", "garabd.ttf"),
    "book antiqua": ("bkant.ttf", "antquab.ttf", "antquai.ttf", "antquabi.ttf"),
    "calibri": ("calibri.ttf", "calibrib.ttf", "calibrii.ttf", "calibriz.ttf"),
    "segoe": ("segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"),
    "verdana": ("verdana.ttf", "verdanab.ttf", "verdanai.ttf", "verdanaz.ttf"),
    "tahoma": ("tahoma.ttf", "tahomabd.ttf", "tahoma.ttf", "tahomabd.ttf"),
    "trebuchet": ("trebuc.ttf", "trebucbd.ttf", "trebucit.ttf", "trebucbi.ttf"),
    "century gothic": ("gothic.ttf", "gothicb.ttf", "gothici.ttf", "gothicbi.ttf"),
    "comic sans": ("comic.ttf", "comicbd.ttf", "comici.ttf", "comicz.ttf"),
    "consolas": ("consola.ttf", "consolab.ttf", "consolai.ttf", "consolaz.ttf"),
    "courier": ("cour.ttf", "courbd.ttf", "couri.ttf", "courbi.ttf"),
    "arial": ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"),
}


def resolve_windows_font_file(family_name, bold=False, italic=False):
    """Maps a Qt font family + style to the closest installed Windows TrueType font with Turkish support."""
    font_dirs = [
        r"C:\Windows\Fonts",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
        "/System/Library/Fonts/Supplemental",
        "/Library/Fonts",
        "/System/Library/Fonts",
        os.path.expanduser("~/Library/Fonts"),
        "/usr/share/fonts",
    ]
    fam = (family_name or "").lower()
    variant_idx = 3 if (bold and italic) else (1 if bold else (2 if italic else 0))

    candidates = []
    for key, files in _FONT_TABLE_MAP.items():
        if key in fam:
            candidates.extend([files[variant_idx], files[0]])
            break

    # Dynamic filename scan in user/system font directories for custom installed fonts (e.g. Aptos, Roboto, Inter)
    clean_slug = re.sub(r"[^a-z0-9]", "", fam)
    if clean_slug:
        for fdir in font_dirs:
            if os.path.isdir(fdir):
                try:
                    for fn in os.listdir(fdir):
                        low = fn.lower()
                        if low.endswith(".ttf") and clean_slug in re.sub(r"[^a-z0-9]", "", low):
                            if bold and ("bd" in low or "bold" in low):
                                candidates.insert(0, os.path.join(fdir, fn))
                            elif not bold and "bd" not in low and "bold" not in low:
                                candidates.append(os.path.join(fdir, fn))
                except Exception:
                    pass

    # Fallback defaults
    arial_files = _FONT_TABLE_MAP["arial"]
    candidates.extend([arial_files[variant_idx], "arial.ttf", "segoeui.ttf", "calibri.ttf"])

    for cand in candidates:
        if os.path.isabs(cand) and os.path.exists(cand):
            return cand
        for fdir in font_dirs:
            fpath = os.path.join(fdir, cand)
            if os.path.exists(fpath):
                return fpath
    return None


_INSTALLED_FAMILIES_CACHE = None


def guess_qt_font_family(pdf_font_name, pdf_flags=0):
    """
    Automatically detects the exact or metric-equivalent installed Windows font family
    from a PDF span's embedded font name (e.g. 'AAAAAE+TimesNewRomanPSMT', 'Aptos-Bold') and PDF font flags.
    """
    global _INSTALLED_FAMILIES_CACHE
    if _INSTALLED_FAMILIES_CACHE is None:
        try:
            _INSTALLED_FAMILIES_CACHE = list(QFontDatabase.families())
        except Exception:
            _INSTALLED_FAMILIES_CACHE = []

    raw = (pdf_font_name or "").strip()
    # 1. Strip PDF subset prefix like 'AAAAAC+'
    if "+" in raw:
        raw = raw.split("+", 1)[1]

    # 2. Strip PostScript / style suffixes ('PS-BoldMT', 'PSMT', '-BoldItalic', ',Bold', 'MT', 'Std', 'Pro')
    base = re.sub(r"(PS)?[-,_]?(BoldItalic|BoldOblique|Bold|Italic|Oblique|Regular|Roman|Medium|Light|PSMT|MT).*$", "", raw, flags=re.IGNORECASE)
    base = re.sub(r"(PSMT|MT)$", "", base, flags=re.IGNORECASE).strip(" -_,")
    # Insert spaces in CamelCase (e.g. 'TimesNewRoman' -> 'Times New Roman')
    spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", base).strip()
    norm = re.sub(r"[^a-z0-9]", "", base.lower())

    # 3. Direct match against all installed fonts on the user's computer!
    if norm and _INSTALLED_FAMILIES_CACHE:
        for fam in _INSTALLED_FAMILIES_CACHE:
            if re.sub(r"[^a-z0-9]", "", fam.lower()) == norm:
                return fam
        for fam in _INSTALLED_FAMILIES_CACHE:
            f_norm = re.sub(r"[^a-z0-9]", "", fam.lower())
            if len(norm) >= 4 and (f_norm.startswith(norm) or norm.startswith(f_norm)):
                return fam

    # 4. Known cross-platform / Office / LaTeX / Mac metric-equivalent font aliases
    low = raw.lower()
    alias_map = [
        (("times", "nimbusrom", "freeserif", "liberationserif", "cmr", "cmbx", "cmti", "cmmi", "cmsl", "lmroman", "lmbx", "ecrm", "ecbx", "stix", "TeXGyreTermes".lower()), "Times New Roman"),
        (("aptos", "calibri", "carlito"), "Calibri"),
        (("cambria", "caladea"), "Cambria"),
        (("georgia",), "Georgia"),
        (("garamond", "minion"), "Garamond"),
        (("palatino", "pala", "bookantiqua"), "Palatino Linotype"),
        (("segoe", "sanfrancisco", "sfpro", "sfui"), "Segoe UI"),
        (("consola", "menlo", "monaco", "inconsolata", "firacode"), "Consolas"),
        (("cour", "freemono", "liberationmono", "nimbusmono", "cmtt", "lmtt"), "Courier New"),
        (("verdana", "dejavusans"), "Verdana"),
        (("tahoma",), "Tahoma"),
        (("trebuchet",), "Trebuchet MS"),
        (("centurygothic", "avantgarde", "futura"), "Century Gothic"),
        (("helvetica", "arial", "freesans", "liberationsans", "nimbussans", "cmss", "lmss"), "Arial"),
    ]
    installed_set = {f.lower(): f for f in _INSTALLED_FAMILIES_CACHE} if _INSTALLED_FAMILIES_CACHE else {}
    for keys, target in alias_map:
        if any(k in low or k in norm for k in keys):
            if not installed_set or target.lower() in installed_set:
                return installed_set.get(target.lower(), target)

    # 5. Fallback using PDF font flags (bit 3 = Monospace [8], bit 2 = Serif [4])
    if pdf_flags & 8:
        return "Courier New"
    if pdf_flags & 4:
        return "Times New Roman"
    if spaced and installed_set and spaced.lower() in installed_set:
        return installed_set[spaced.lower()]
    return "Arial"


def make_scene_font(family, pdf_pt_size, bold=False, italic=False):
    """
    Creates an unhinted, pure-grayscale vector QFont scaled accurately for a 72-DPI PDF scene.
    Disabling GDI integer hinting & ClearType subpixel fringes ensures character widths and stems
    match PyMuPDF's native PDF vector text 1:1!
    """
    app = QApplication.instance()
    logical_dpi = 96.0
    if app and app.primaryScreen():
        logical_dpi = app.primaryScreen().logicalDotsPerInch() or 96.0
    font = QFont(family)
    font.setPointSizeF(max(2.0, pdf_pt_size * (72.0 / logical_dpi)))
    font.setBold(bold)
    font.setItalic(italic)
    font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    font.setStyleStrategy(
        QFont.StyleStrategy(
            QFont.StyleStrategy.PreferAntialias.value | QFont.StyleStrategy.NoSubpixelAntialias.value
        )
    )
    return font


def sample_cell_bg_color(bg_qimage, pdf_rect, dpi=300):
    """Samples the median background color just outside a PDF rect to seamlessly match table cells."""
    if bg_qimage is None or bg_qimage.isNull():
        return QColor(255, 255, 255)

    scale = dpi / 72.0
    x0 = max(0, int(pdf_rect.left() * scale))
    y0 = max(0, int(pdf_rect.top() * scale))
    x1 = min(bg_qimage.width() - 1, int(pdf_rect.right() * scale))
    y1 = min(bg_qimage.height() - 1, int(pdf_rect.bottom() * scale))

    rs, gs, bs = [], [], []
    for pad in (2, 4):
        tx0 = max(0, x0 - pad)
        ty0 = max(0, y0 - pad)
        tx1 = min(bg_qimage.width() - 1, x1 + pad)
        ty1 = min(bg_qimage.height() - 1, y1 + pad)
        step_x = max(1, (tx1 - tx0) // 12)
        step_y = max(1, (ty1 - ty0) // 6)
        for x in range(tx0, tx1 + 1, step_x):
            for y in (ty0, ty1):
                c = bg_qimage.pixelColor(x, y)
                rs.append(c.red()); gs.append(c.green()); bs.append(c.blue())
        for y in range(ty0, ty1 + 1, step_y):
            for x in (tx0, tx1):
                c = bg_qimage.pixelColor(x, y)
                rs.append(c.red()); gs.append(c.green()); bs.append(c.blue())

    if not rs:
        return QColor(255, 255, 255)
    rs.sort(); gs.sort(); bs.sort()
    mid = len(rs) // 2
    return QColor(rs[mid], gs[mid], bs[mid])


class SmartTextEditDialog(QDialog):
    """Unified dark-themed dialog for adding or replacing PDF text with full formatting."""
    def __init__(self, parent=None, title="Metni Düzenle", initial_text="",
                 font_family="Arial", font_size=11.0, bold=False, italic=False,
                 text_color=None, bg_color=None, show_cover_option=False, cover_enabled=True,
                 detected_pdf_font=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        apply_dark_title_bar(self)
        self.text_color = QColor(text_color) if text_color else QColor(20, 20, 20)
        self.bg_color = QColor(bg_color) if bg_color else QColor(255, 255, 255)
        self.show_cover_option = show_cover_option

        d_layout = QVBoxLayout(self)
        d_layout.setSpacing(10)

        hint = QLabel("Metin:")
        hint.setStyleSheet("font-weight: bold; color: #E2E2E2;")
        d_layout.addWidget(hint)

        self.line_edit = QLineEdit(initial_text)
        self.line_edit.setMinimumHeight(30)
        self.line_edit.selectAll()
        d_layout.addWidget(self.line_edit)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Yazı Tipi:"))
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont(font_family))
        row1.addWidget(self.font_combo, stretch=1)

        row1.addWidget(QLabel("Boyut:"))
        self.size_spin = QDoubleSpinBox()
        self.size_spin.setRange(4.0, 120.0)
        self.size_spin.setSingleStep(0.5)
        self.size_spin.setDecimals(2)
        self.size_spin.setValue(float(font_size))
        self.size_spin.setFixedWidth(78)
        row1.addWidget(self.size_spin)
        d_layout.addLayout(row1)

        if detected_pdf_font:
            style_tag = "Kalın İtalik" if (bold and italic) else ("Kalın" if bold else ("İtalik" if italic else "Normal"))
            det_lbl = QLabel(f"✓ Otomatik Algılanan Yazı Tipi: {font_family} ({style_tag}, {font_size:.2f} pt)  [PDF: {detected_pdf_font}]")
            det_lbl.setStyleSheet("color: #66BB6A; font-size: 11px;")
            d_layout.addWidget(det_lbl)

        row2 = QHBoxLayout()
        self.bold_btn = QPushButton("K (Kalın)")
        self.bold_btn.setCheckable(True)
        self.bold_btn.setChecked(bold)
        self.bold_btn.setObjectName("neutralBtn")
        self.bold_btn.setStyleSheet("QPushButton:checked { background-color: #D32F2F; color: #FFFFFF; font-weight: bold; }")
        row2.addWidget(self.bold_btn)

        self.italic_btn = QPushButton("İ (İtalik)")
        self.italic_btn.setCheckable(True)
        self.italic_btn.setChecked(italic)
        self.italic_btn.setObjectName("neutralBtn")
        self.italic_btn.setStyleSheet("QPushButton:checked { background-color: #D32F2F; color: #FFFFFF; font-style: italic; }")
        row2.addWidget(self.italic_btn)

        self.fg_btn = QPushButton("Metin Rengi")
        self.fg_btn.setObjectName("neutralBtn")
        self.fg_btn.clicked.connect(self.pick_fg_color)
        row2.addWidget(self.fg_btn)
        self._update_color_btn(self.fg_btn, self.text_color, "Metin Rengi")

        row2.addStretch()
        d_layout.addLayout(row2)

        self.cover_chk = None
        self.bg_btn = None
        if show_cover_option:
            row3 = QHBoxLayout()
            self.cover_chk = QCheckBox("Eski yazının arka planını otomatik kapat")
            self.cover_chk.setChecked(cover_enabled)
            self.cover_chk.setStyleSheet("color: #CCCCCC;")
            row3.addWidget(self.cover_chk)

            self.bg_btn = QPushButton("Hücre Rengi")
            self.bg_btn.setObjectName("neutralBtn")
            self.bg_btn.clicked.connect(self.pick_bg_color)
            self._update_color_btn(self.bg_btn, self.bg_color, "Hücre Rengi")
            row3.addWidget(self.bg_btn)
            d_layout.addLayout(row3)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("İptal")
        cancel_btn.setObjectName("neutralBtn")
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("Uygula")
        ok_btn.setObjectName("primaryRedBtn")
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(self.accept)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(ok_btn)
        d_layout.addLayout(btn_row)

        self.line_edit.returnPressed.connect(self.accept)
        self.line_edit.setFocus()

    def _update_color_btn(self, btn, color, label):
        lum = 0.299 * color.red() + 0.587 * color.green() + 0.114 * color.blue()
        txt_col = "#111111" if lum > 140 else "#FFFFFF"
        btn.setText(label)
        btn.setStyleSheet(
            f"background-color: {color.name()}; color: {txt_col}; "
            f"border: 1px solid #555555; border-radius: 3px; padding: 4px 8px;"
        )

    def pick_fg_color(self):
        c = QColorDialog.getColor(self.text_color, self, "Metin Rengi Seçin")
        if c.isValid():
            self.text_color = c
            self._update_color_btn(self.fg_btn, self.text_color, "Metin Rengi")

    def pick_bg_color(self):
        c = QColorDialog.getColor(self.bg_color, self, "Arka Plan / Hücre Rengi Seçin")
        if c.isValid():
            self.bg_color = c
            self._update_color_btn(self.bg_btn, self.bg_color, "Hücre Rengi")

    def get_values(self):
        return {
            "text": self.line_edit.text(),
            "font_family": self.font_combo.currentFont().family(),
            "font_size": self.size_spin.value(),
            "bold": self.bold_btn.isChecked(),
            "italic": self.italic_btn.isChecked(),
            "text_color": self.text_color,
            "cover_enabled": self.cover_chk.isChecked() if self.cover_chk else False,
            "bg_color": self.bg_color,
        }


class CoverRectItem(QGraphicsRectItem):
    """Seamlessly covers original PDF text with the sampled cell background color."""
    def __init__(self, rect, bg_color, is_redact=True):
        super().__init__(rect)
        self.bg_color = QColor(bg_color)
        self.is_redact = is_redact
        self.setBrush(QBrush(self.bg_color))
        self.setPen(QPen(Qt.PenStyle.NoPen))
        self.setZValue(0.5)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)

    def update_bg_color(self, bg_color):
        self.bg_color = QColor(bg_color)
        self.setBrush(QBrush(self.bg_color))
        self.update()

    def paint(self, painter, option, widget=None):
        painter.setBrush(self.brush())
        if self.isSelected():
            painter.setPen(QPen(QColor("#D32F2F"), 0.8, Qt.PenStyle.DashLine))
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRect(self.rect())


_FITZ_FONT_OBJ_CACHE = {}
_EMBEDDED_FONT_CHECK_CACHE = {}
_ALPHA_INVERT_LUT = [255 - v for v in range(256)]


def _get_cached_fitz_font(font_file):
    if not font_file:
        return fitz.Font("helv")
    if font_file not in _FITZ_FONT_OBJ_CACHE:
        try:
            _FITZ_FONT_OBJ_CACHE[font_file] = fitz.Font(fontfile=font_file)
        except Exception:
            _FITZ_FONT_OBJ_CACHE[font_file] = fitz.Font("helv")
    return _FITZ_FONT_OBJ_CACHE[font_file]


def can_use_embedded_font(font_buffer, text):
    """
    Verifies whether a PDF's own extracted embedded font buffer contains valid, renderable
    Unicode glyphs for every character in `text` (e.g. LaTeX CMBX10/CMR10, custom OTF/TTF).
    Safely rejects stripped-CMap subsets or missing characters so we fall back cleanly.
    """
    if not font_buffer or not text:
        return False
    sample = "".join(ch for ch in text if not ch.isspace())
    if not sample:
        return False
    cache_key = (len(font_buffer), font_buffer[:32], sample)
    if cache_key in _EMBEDDED_FONT_CHECK_CACHE:
        return _EMBEDDED_FONT_CHECK_CACHE[cache_key]
    ok = False
    try:
        ff = fitz.Font(fontbuffer=font_buffer)
        if all(ff.has_glyph(ord(ch)) for ch in sample):
            probe = sample[:16]
            if ff.text_length(probe, fontsize=12.0) >= len(probe) * 2.0:
                tmp = fitz.open()
                try:
                    tp = tmp.new_page(width=260, height=40)
                    tp.insert_font(fontname="F_chk", fontbuffer=font_buffer)
                    tp.insert_text(fitz.Point(2, 26), probe, fontname="F_chk", fontsize=12.0, color=(0, 0, 0))
                    pix = tp.get_pixmap(colorspace=fitz.csGRAY, alpha=False)
                    dark_px = sum(1 for b in pix.samples if b < 220)
                    ok = dark_px >= max(12, len(probe) * 5)
                finally:
                    tmp.close()
    except Exception:
        ok = False
    if len(_EMBEDDED_FONT_CHECK_CACHE) > 256:
        _EMBEDDED_FONT_CHECK_CACHE.clear()
    _EMBEDDED_FONT_CHECK_CACHE[cache_key] = ok
    return ok


class SmartPdfTextItem(QGraphicsTextItem):
    """
    MuPDF-rendered WYSIWYG PDF text item: renders live glyphs via PyMuPDF + Lanczos3 + Ink Contrast LUT
    so live canvas text matches the surrounding PDF page 100% identically (zero ClearType fringes!).
    Uses the PDF's own embedded font when all typed characters exist in it; falls back to system TTF otherwise.
    """
    def __init__(self, text, font_family="Arial", pdf_font_size=11.0,
                 bold=False, italic=False, text_color=None, linked_cover=None,
                 embedded_font_buffer=None):
        super().__init__(text)
        self.font_family = font_family
        self.pdf_font_size = float(pdf_font_size)
        self.is_bold = bool(bold)
        self.is_italic = bool(italic)
        self.text_color = QColor(text_color) if text_color else QColor(20, 20, 20)
        self.linked_cover = linked_cover
        self.embedded_font_buffer = embedded_font_buffer
        self._mupdf_pixmap = None
        self._rendered_scale = 0.0
        self._rect_pt = QRectF(0, 0, 40, 14)
        self.baseline_offset_y = float(pdf_font_size)
        self.line_height_pt = float(pdf_font_size) * 1.2
        self.document().setDocumentMargin(0)
        self.setZValue(2.0)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.apply_style()

    def _resolve_active_font(self, text):
        """Returns (fitz.Font, font_file_or_None, font_buffer_or_None)."""
        if self.embedded_font_buffer and can_use_embedded_font(self.embedded_font_buffer, text):
            try:
                return fitz.Font(fontbuffer=self.embedded_font_buffer), None, self.embedded_font_buffer
            except Exception:
                pass
        font_file = resolve_windows_font_file(self.font_family, self.is_bold, self.is_italic)
        return _get_cached_fitz_font(font_file), font_file, None

    def _current_view_phys_scale(self):
        views = self.scene().views() if self.scene() else []
        if views:
            v = views[0]
            dpr = v.devicePixelRatioF() if hasattr(v, "devicePixelRatioF") else 1.0
            return max(0.75, min(6.0, v.transform().m11() * max(1.0, dpr)))
        return 1.5

    def apply_style(self):
        self.setFont(make_scene_font(self.font_family, self.pdf_font_size, self.is_bold, self.is_italic))
        self.setDefaultTextColor(self.text_color)
        self._mupdf_pixmap = None
        self._rendered_scale = 0.0
        self._update_metrics_only()
        self.update()

    def invalidate_render_cache(self, phys_scale=None):
        self._mupdf_pixmap = None
        self._rendered_scale = 0.0
        self.update()

    def _update_metrics_only(self):
        text = self.toPlainText()
        if not text:
            self.prepareGeometryChange()
            self._rect_pt = QRectF(0, 0, 10, 10)
            return
        ff, _, _ = self._resolve_active_font(text)
        fs = max(4.0, self.pdf_font_size)
        lines = text.split("\n")
        max_w = 8.0
        for ln in lines:
            if ln:
                try:
                    max_w = max(max_w, ff.text_length(ln, fontsize=fs))
                except Exception:
                    max_w = max(max_w, len(ln) * fs * 0.55)
        asc_pt = max(fs * 0.78, ff.ascender * fs)
        desc_pt = max(fs * 0.24, abs(ff.descender) * fs)
        self.line_height_pt = fs * 1.22
        pad_top = 1.0
        self.baseline_offset_y = asc_pt + pad_top
        w_pt = max_w + 4.0
        h_pt = pad_top + asc_pt + desc_pt + max(0, len(lines) - 1) * self.line_height_pt + 1.5
        self.prepareGeometryChange()
        self._rect_pt = QRectF(0, 0, w_pt, h_pt)

    def _rebuild_mupdf_stamp(self, phys_scale):
        text = self.toPlainText()
        if not text:
            self._mupdf_pixmap = None
            self._rendered_scale = phys_scale
            return

        ff, font_file, font_buffer = self._resolve_active_font(text)
        fs = max(4.0, self.pdf_font_size)
        lines = text.split("\n")

        max_w = 8.0
        for ln in lines:
            if ln:
                try:
                    max_w = max(max_w, ff.text_length(ln, fontsize=fs))
                except Exception:
                    max_w = max(max_w, len(ln) * fs * 0.55)

        asc_pt = max(fs * 0.78, ff.ascender * fs)
        desc_pt = max(fs * 0.24, abs(ff.descender) * fs)
        self.line_height_pt = fs * 1.22
        pad_top = 1.0
        self.baseline_offset_y = asc_pt + pad_top

        w_pt = self._rect_pt.width()
        h_pt = self._rect_pt.height()

        try:
            tmp = fitz.open()
            tp = tmp.new_page(width=w_pt, height=h_pt)
            if font_buffer:
                tp.insert_font(fontname="F_live", fontbuffer=font_buffer)
                fname = "F_live"
            elif font_file:
                tp.insert_font(fontname="F_live", fontfile=font_file)
                fname = "F_live"
            else:
                fname = "helv"

            for idx, ln in enumerate(lines):
                if ln:
                    by = self.baseline_offset_y + idx * self.line_height_pt
                    tp.insert_text(fitz.Point(0, by), ln, fontname=fname, fontsize=fs, color=(0, 0, 0))

            tw = max(4, int(round(w_pt * phys_scale)))
            th = max(4, int(round(h_pt * phys_scale)))
            supersample = 2.0
            pix = tp.get_pixmap(
                matrix=fitz.Matrix(phys_scale * supersample, phys_scale * supersample),
                colorspace=fitz.csGRAY,
                alpha=False,
            )
            tmp.close()

            im_g = PilImage.frombytes("L", (pix.width, pix.height), pix.samples)
            if (pix.width, pix.height) != (tw, th):
                im_g = im_g.resize((tw, th), PilImage.Resampling.LANCZOS)
            im_g = im_g.point(_CRISP_INK_SINGLE_LUT)
            alpha = im_g.point(_ALPHA_INVERT_LUT)

            r_ch = PilImage.new("L", (tw, th), self.text_color.red())
            g_ch = PilImage.new("L", (tw, th), self.text_color.green())
            b_ch = PilImage.new("L", (tw, th), self.text_color.blue())
            rgba = PilImage.merge("RGBA", (r_ch, g_ch, b_ch, alpha))
            raw = rgba.tobytes()
            qimg = QImage(raw, tw, th, tw * 4, QImage.Format.Format_RGBA8888).copy()
            self._mupdf_pixmap = QPixmap.fromImage(qimg)
            self._rendered_scale = phys_scale
        except Exception:
            self._mupdf_pixmap = None

    def boundingRect(self):
        return self._rect_pt

    def paint(self, painter, option, widget=None):
        wt = painter.worldTransform()
        dpr = max(1.0, float(painter.device().devicePixelRatioF())) if painter.device() else 1.0
        view_scale = (wt.m11() ** 2 + wt.m12() ** 2) ** 0.5
        live_scale = max(0.75, min(8.0, view_scale * dpr))
        if self._mupdf_pixmap is None or abs(live_scale - self._rendered_scale) > max(0.04, self._rendered_scale * 0.03):
            self._rebuild_mupdf_stamp(live_scale)
            if self._mupdf_pixmap is not None:
                self._mupdf_pixmap.setDevicePixelRatio(dpr)

        if self._mupdf_pixmap is not None and not self._mupdf_pixmap.isNull():
            painter.save()
            # Use worldTransform() (viewport-local coordinates, immune to MainWindow sidebar/toolbar offset!)
            if wt.m12() == 0 and wt.m21() == 0:
                vp_pt = wt.map(QPointF(0.0, 0.0))
                painter.setWorldTransform(QTransform())
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
                painter.drawPixmap(int(round(vp_pt.x())), int(round(vp_pt.y())), self._mupdf_pixmap)
            else:
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
                painter.drawPixmap(self._rect_pt, self._mupdf_pixmap, QRectF(self._mupdf_pixmap.rect()))
            painter.restore()

            if self.isSelected():
                painter.save()
                painter.setPen(QPen(QColor("#D32F2F"), 0.7, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(self._rect_pt)
                painter.restore()
        else:
            super().paint(painter, option, widget)

    def open_edit_dialog(self, parent_win=None):
        views = self.scene().views() if self.scene() else []
        if parent_win is None and views:
            parent_win = views[0].window()
        has_cover = self.linked_cover is not None and self.linked_cover.scene() is not None
        dlg = SmartTextEditDialog(
            parent=parent_win,
            title="Metni Düzenle",
            initial_text=self.toPlainText(),
            font_family=self.font_family,
            font_size=self.pdf_font_size,
            bold=self.is_bold,
            italic=self.is_italic,
            text_color=self.text_color,
            bg_color=self.linked_cover.bg_color if has_cover else QColor(255, 255, 255),
            show_cover_option=has_cover,
            cover_enabled=has_cover and self.linked_cover.isVisible(),
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            if (vals["font_family"] != self.font_family
                    or vals["bold"] != self.is_bold
                    or vals["italic"] != self.is_italic):
                self.embedded_font_buffer = None
            self.setPlainText(vals["text"])
            self.font_family = vals["font_family"]
            self.pdf_font_size = vals["font_size"]
            self.is_bold = vals["bold"]
            self.is_italic = vals["italic"]
            self.text_color = vals["text_color"]
            self.apply_style()
            if has_cover:
                self.linked_cover.setVisible(vals["cover_enabled"])
                self.linked_cover.update_bg_color(vals["bg_color"])
            if views and hasattr(views[0], "item_added_signal"):
                views[0].item_added_signal.emit()
            return True
        return False

    def mouseDoubleClickEvent(self, event):
        self.open_edit_dialog()
        event.accept()


class EditorCanvasView(QGraphicsView):
    item_added_signal = pyqtSignal()
    zoom_changed_signal = pyqtSignal()
    page_next_signal = pyqtSignal()
    page_prev_signal = pyqtSignal()

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setObjectName("editorCanvas")
        self.undo_stack = []
        self.redo_stack = []
        self.mode = "select"
        self.pen_color = QColor(211, 47, 47)
        self.pen_width = 3
        self.current_path_item = None
        self.current_path = None
        self.text_color = QColor(30, 30, 30)
        self.font_size = 12.0
        self._drawing = False
        self.page_text_spans = []
        self.page_words = []
        self.page_font_buffers = {}
        self.bg_qimage = None
        self.bg_dpi = 300
        self.hover_rect_item = None
        self.edit_drag_rect_item = None
        self.edit_start_pos = None

    def clear_helper_overlays(self):
        if self.hover_rect_item and self.hover_rect_item.scene():
            self.scene().removeItem(self.hover_rect_item)
        self.hover_rect_item = None
        if self.edit_drag_rect_item and self.edit_drag_rect_item.scene():
            self.scene().removeItem(self.edit_drag_rect_item)
        self.edit_drag_rect_item = None

    def add_item_to_scene(self, item):
        self.scene().addItem(item)
        self.undo_stack.append(("add", [item]))
        self.redo_stack.clear()
        self.item_added_signal.emit()

    def _normalize_entry(self, entry):
        if isinstance(entry, tuple) and len(entry) == 2 and entry[0] in ("add", "delete"):
            return entry[0], entry[1]
        items = entry if isinstance(entry, (list, tuple)) else [entry]
        return "add", list(items)

    def undo(self):
        if self.undo_stack:
            action, items = self._normalize_entry(self.undo_stack.pop())
            if action == "add":
                for item in items:
                    if item and item.scene() is self.scene():
                        self.scene().removeItem(item)
            else:
                for item in items:
                    if item and item.scene() is not self.scene():
                        self.scene().addItem(item)
            self.redo_stack.append((action, items))

    def redo(self):
        if self.redo_stack:
            action, items = self._normalize_entry(self.redo_stack.pop())
            if action == "add":
                for item in items:
                    if item and item.scene() is not self.scene():
                        self.scene().addItem(item)
            else:
                for item in items:
                    if item and item.scene() is self.scene():
                        self.scene().removeItem(item)
            self.undo_stack.append((action, items))
            self.item_added_signal.emit()

    def _find_span_at(self, pos):
        for span in self.page_text_spans:
            if span["rect"].adjusted(-2, -2, 2, 2).contains(pos):
                return span
        return None

    def _find_spans_in_rect(self, rect):
        return [s for s in self.page_text_spans if rect.intersects(s["rect"])]

    def _find_existing_text_item_at(self, pos_or_rect):
        """Returns an existing SmartPdfTextItem if pos_or_rect genuinely targets it (not a neighboring span)."""
        if not self.scene():
            return None
        is_rect = isinstance(pos_or_rect, QRectF)
        clicked_span = None if is_rect else self._find_span_at(pos_or_rect)
        for it in self.scene().items():
            if isinstance(it, SmartPdfTextItem) and it.isVisible():
                br = it.boundingRect()
                # Tight ink rect (exclude the 4pt right padding so adjacent words like '1.' aren't hijacked)
                ink_r = QRectF(it.scenePos().x(), it.scenePos().y(), max(4.0, br.width() - 3.5), br.height())
                cover = getattr(it, "linked_cover", None)
                cover_r = cover.sceneBoundingRect() if (cover and cover.scene() is self.scene()) else QRectF()
                if is_rect:
                    ref_r = cover_r if not cover_r.isNull() else ink_r
                    inter = ref_r.intersected(pos_or_rect)
                    if not inter.isEmpty():
                        inter_area = inter.width() * inter.height()
                        min_area = max(1.0, min(ref_r.width() * ref_r.height(), pos_or_rect.width() * pos_or_rect.height()))
                        if (inter_area / min_area) >= 0.4:
                            return it
                else:
                    if not cover_r.isNull():
                        if cover_r.contains(pos_or_rect):
                            return it
                        # If the click is on a DIFFERENT PDF span outside this item's cover, don't hijack it
                        if clicked_span is not None and not cover_r.intersects(clicked_span["rect"]):
                            continue
                    if ink_r.contains(pos_or_rect):
                        return it
        return None

    def _open_replace_dialog(self, target_rect, initial_text="", font_family="Arial",
                             font_size=11.0, bold=False, italic=False, text_color=None,
                             origin_pt=None, show_cover=True, detected_pdf_font=None):
        if show_cover:
            existing = self._find_existing_text_item_at(target_rect)
            if existing is not None:
                existing.open_edit_dialog(self.window())
                return
        bg_col = sample_cell_bg_color(self.bg_qimage, target_rect, self.bg_dpi) if show_cover else QColor(255, 255, 255)
        dlg = SmartTextEditDialog(
            parent=self.window(),
            title="Metni Değiştir" if show_cover else "Metin Ekle",
            initial_text=initial_text,
            font_family=font_family,
            font_size=font_size,
            bold=bold,
            italic=italic,
            text_color=text_color or self.text_color,
            bg_color=bg_col,
            show_cover_option=show_cover,
            cover_enabled=show_cover,
            detected_pdf_font=detected_pdf_font,
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            new_text = vals["text"]
            created = []
            cover_item = None

            if show_cover and vals["cover_enabled"]:
                # Expand slightly by 0.6pt so no stray glyphs peek out, without touching cell borders
                cover_rect = target_rect.adjusted(-0.6, -0.6, 0.6, 0.6)
                cover_item = CoverRectItem(cover_rect, vals["bg_color"], is_redact=True)
                self.scene().addItem(cover_item)
                created.append(cover_item)

            if new_text != "":
                self.font_size = vals["font_size"]
                emb_buf = None
                if detected_pdf_font:
                    user_kept_font = (
                        vals["font_family"] == font_family
                        and vals["bold"] == bold
                        and vals["italic"] == italic
                    )
                    if user_kept_font:
                        cand_buf = self.page_font_buffers.get(detected_pdf_font)
                        if not cand_buf and "+" in detected_pdf_font:
                            cand_buf = self.page_font_buffers.get(detected_pdf_font.split("+", 1)[1])
                        if cand_buf and can_use_embedded_font(cand_buf, new_text):
                            emb_buf = cand_buf
                txt_item = SmartPdfTextItem(
                    text=new_text,
                    font_family=vals["font_family"],
                    pdf_font_size=vals["font_size"],
                    bold=vals["bold"],
                    italic=vals["italic"],
                    text_color=vals["text_color"],
                    linked_cover=cover_item,
                    embedded_font_buffer=emb_buf,
                )
                if origin_pt is not None:
                    txt_x = target_rect.left()
                    txt_y = origin_pt.y() - txt_item.baseline_offset_y
                else:
                    txt_x = target_rect.left() + 1.0
                    txt_y = target_rect.center().y() - (txt_item.boundingRect().height() / 2.0)
                txt_item.setPos(txt_x, txt_y)
                self.scene().addItem(txt_item)
                created.append(txt_item)

            if created:
                self.undo_stack.append(("add", created))
                self.redo_stack.clear()
                self.item_added_signal.emit()

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and self.mode == "select":
            selected = list(self.scene().selectedItems())
            if selected:
                removed = []
                for item in selected:
                    if item.scene() is self.scene():
                        self.scene().removeItem(item)
                        removed.append(item)
                    linked = getattr(item, "linked_cover", None)
                    if linked and linked.scene() is self.scene() and linked not in removed:
                        self.scene().removeItem(linked)
                        removed.append(linked)
                if removed:
                    self.undo_stack.append(("delete", removed))
                    self.redo_stack.clear()
                self.item_added_signal.emit()
                event.accept()
                return
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        self.setFocus()
        pos = self.mapToScene(event.pos())

        if self.mode == "edit_text":
            # If user clicked an already-edited text item (or its linked cover), edit THAT item in place
            # instead of stacking a second overlapping SmartPdfTextItem on top of it!
            existing = self._find_existing_text_item_at(pos)
            if existing is not None:
                existing.open_edit_dialog(self.window())
                event.accept()
                return
            self._drawing = True
            self.edit_start_pos = pos
            self.edit_drag_rect_item = QGraphicsRectItem(QRectF(pos, pos))
            self.edit_drag_rect_item.setBrush(QBrush(QColor(211, 47, 47, 35)))
            self.edit_drag_rect_item.setPen(QPen(QColor("#D32F2F"), 0.9, Qt.PenStyle.DashLine))
            self.edit_drag_rect_item.setZValue(99)
            self.scene().addItem(self.edit_drag_rect_item)
            event.accept()
            return

        if self.mode in ["pen", "highlight"]:
            self._drawing = True
            self.current_path = QPainterPath()
            self.current_path.moveTo(pos)
            self.current_path_item = QGraphicsPathItem(self.current_path)

            pen = QPen(self.pen_color, self.pen_width)
            if self.mode == "highlight":
                color = QColor(self.pen_color)
                color.setAlpha(100)
                pen.setColor(color)
                pen.setWidth(self.pen_width * 5)

            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            self.current_path_item.setPen(pen)
            self.current_path_item.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            self.current_path_item.setZValue(1.5)
            self.add_item_to_scene(self.current_path_item)
            event.accept()

        elif self.mode == "text":
            dlg = SmartTextEditDialog(
                parent=self.window(),
                title="Metin Ekle",
                initial_text="",
                font_family="Arial",
                font_size=self.font_size,
                text_color=self.text_color,
                show_cover_option=False,
            )
            if dlg.exec() == QDialog.DialogCode.Accepted:
                vals = dlg.get_values()
                if vals["text"].strip():
                    self.font_size = vals["font_size"]
                    self.text_color = vals["text_color"]
                    txt_item = SmartPdfTextItem(
                        text=vals["text"],
                        font_family=vals["font_family"],
                        pdf_font_size=vals["font_size"],
                        bold=vals["bold"],
                        italic=vals["italic"],
                        text_color=vals["text_color"],
                    )
                    txt_item.setPos(pos)
                    self.add_item_to_scene(txt_item)
                    self.mode = "select"
                    if hasattr(self.parent(), 'set_tool'):
                        self.parent().set_tool("select")
            event.accept()

        elif self.mode == "whiteout":
            self._drawing = True
            self.start_pos = pos
            self.current_rect_item = CoverRectItem(QRectF(pos, pos), QColor(255, 255, 255), is_redact=False)
            self.current_rect_item.setPen(QPen(QColor(150, 150, 150), 1, Qt.PenStyle.DashLine))
            self.scene().addItem(self.current_rect_item)
            event.accept()

        elif self.mode == "select":
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
            super().mousePressEvent(event)
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pos = self.mapToScene(event.pos())

        if self.mode == "edit_text":
            if self._drawing and self.edit_drag_rect_item and self.edit_start_pos is not None:
                rect = QRectF(self.edit_start_pos, pos).normalized()
                self.edit_drag_rect_item.setRect(rect)
                event.accept()
                return
            else:
                span = self._find_span_at(pos)
                if span:
                    self.viewport().setCursor(Qt.CursorShape.IBeamCursor)
                    if self.hover_rect_item is None or self.hover_rect_item.scene() is None:
                        self.hover_rect_item = QGraphicsRectItem()
                        self.hover_rect_item.setBrush(QBrush(QColor(33, 150, 243, 45)))
                        self.hover_rect_item.setPen(QPen(QColor(33, 150, 243, 200), 0.8))
                        self.hover_rect_item.setZValue(98)
                        self.scene().addItem(self.hover_rect_item)
                    self.hover_rect_item.setRect(span["rect"].adjusted(-1, -1, 1, 1))
                    self.hover_rect_item.show()
                else:
                    self.viewport().setCursor(Qt.CursorShape.CrossCursor)
                    if self.hover_rect_item:
                        self.hover_rect_item.hide()
                super().mouseMoveEvent(event)
                return

        if self._drawing and self.mode in ["pen", "highlight"] and self.current_path and self.current_path_item:
            self.current_path.lineTo(pos)
            self.current_path_item.setPath(self.current_path)
            event.accept()
        elif self._drawing and self.mode == "whiteout" and hasattr(self, 'current_rect_item') and self.current_rect_item:
            rect = QRectF(self.start_pos, pos).normalized()
            self.current_rect_item.setRect(rect)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._drawing and self.mode == "edit_text":
            self._drawing = False
            end_pos = self.mapToScene(event.pos())
            drag_rect = QRectF(self.edit_start_pos, end_pos).normalized() if self.edit_start_pos else QRectF()
            if self.edit_drag_rect_item and self.edit_drag_rect_item.scene():
                self.scene().removeItem(self.edit_drag_rect_item)
            self.edit_drag_rect_item = None

            if drag_rect.width() > 6 or drag_rect.height() > 6:
                # Dragged area (works for scanned PDFs, partial words inside a line, AND multi-span cells!)
                spans = self._find_spans_in_rect(drag_rect)
                if spans:
                    ref = max(spans, key=lambda s: len(s["text"].strip()))
                    # Compute union of matched spans
                    union_span_rect = QRectF(spans[0]["rect"])
                    for s in spans[1:]:
                        union_span_rect = union_span_rect.united(s["rect"])

                    # Check if user intentionally dragged a smaller sub-region (e.g., a single number in a long line)
                    matched_words = [w for w in self.page_words if drag_rect.intersects(w["rect"])]
                    if matched_words and drag_rect.width() < union_span_rect.width() * 0.75:
                        word_rect = QRectF(matched_words[0]["rect"])
                        for w in matched_words[1:]:
                            word_rect = word_rect.united(w["rect"])
                        target_r = word_rect.united(drag_rect)
                        combined_text = " ".join(w["text"] for w in matched_words)
                    else:
                        target_r = union_span_rect.united(drag_rect)
                        combined_text = " ".join(s["text"].strip() for s in spans if s["text"].strip())

                    self._open_replace_dialog(
                        target_rect=target_r,
                        initial_text=combined_text,
                        font_family=guess_qt_font_family(ref["font"], ref.get("flags", 0)),
                        font_size=ref["size"],
                        bold=ref["bold"],
                        italic=ref["italic"],
                        text_color=ref["color"],
                        origin_pt=ref["origin"],
                        show_cover=True,
                        detected_pdf_font=ref["font"],
                    )
                else:
                    # Pure scanned / image area
                    est_size = max(7.0, min(28.0, round(drag_rect.height() * 0.72, 1)))
                    self._open_replace_dialog(
                        target_rect=drag_rect,
                        initial_text="",
                        font_family="Arial",
                        font_size=est_size,
                        text_color=QColor(20, 20, 20),
                        origin_pt=None,
                        show_cover=True,
                    )
            else:
                # Single click on existing text span
                span = self._find_span_at(self.edit_start_pos)
                if span:
                    self._open_replace_dialog(
                        target_rect=span["rect"],
                        initial_text=span["text"],
                        font_family=guess_qt_font_family(span["font"], span.get("flags", 0)),
                        font_size=span["size"],
                        bold=span["bold"],
                        italic=span["italic"],
                        text_color=span["color"],
                        origin_pt=span["origin"],
                        show_cover=True,
                        detected_pdf_font=span["font"],
                    )
                else:
                    # Clicked empty space or scanned area without dragging -> insert text there
                    self._open_replace_dialog(
                        target_rect=QRectF(self.edit_start_pos.x(), self.edit_start_pos.y(), 80, 14),
                        initial_text="",
                        font_family="Arial",
                        font_size=self.font_size,
                        text_color=self.text_color,
                        origin_pt=None,
                        show_cover=False,
                    )
            event.accept()
            return

        if self._drawing and self.mode in ["pen", "highlight"]:
            self._drawing = False
            self.current_path = None
            self.current_path_item = None
            event.accept()
        elif self._drawing and self.mode == "whiteout":
            self._drawing = False
            if hasattr(self, 'current_rect_item') and self.current_rect_item:
                self.current_rect_item.setPen(QPen(Qt.PenStyle.NoPen))
                self.undo_stack.append(self.current_rect_item)
                self.redo_stack.clear()
                self.item_added_signal.emit()
                self.current_rect_item = None
            event.accept()
        else:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        """Ctrl+Wheel zooms canvas; plain Wheel on selected item resizes it."""
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            factor = 1.15 if event.angleDelta().y() > 0 else 0.87
            curr_scale = self.transform().m11()
            if (factor > 1.0 and curr_scale < 6.0) or (factor < 1.0 and curr_scale > 0.2):
                self.scale(factor, factor)
                self.zoom_changed_signal.emit()
            event.accept()
            return

        if self.mode == "select":
            selected = self.scene().selectedItems()
            if selected:
                grow = event.angleDelta().y() > 0
                for item in selected:
                    if isinstance(item, SmartPdfTextItem):
                        item.pdf_font_size = max(4.0, round(item.pdf_font_size + (0.5 if grow else -0.5), 1))
                        item.apply_style()
                    elif isinstance(item, QGraphicsTextItem):
                        font = item.font()
                        new_size = max(6, font.pointSize() + (1 if grow else -1))
                        font.setPointSize(new_size)
                        item.setFont(font)
                    elif isinstance(item, ResizablePixmapItem):
                        factor = 1.08 if grow else 0.93
                        item.prepareGeometryChange()
                        item._w = max(20, item._w * factor)
                        item._h = max(20, item._h * factor)
                        item.update()
                    else:
                        factor = 1.08 if grow else 0.93
                        s = max(0.05, item.scale() * factor)
                        item.setScale(s)
                self.item_added_signal.emit()
                event.accept()
                return

        vsb = self.verticalScrollBar()
        old_val = vsb.value()
        delta = event.angleDelta().y()
        super().wheelEvent(event)
        new_val = vsb.value()
        if delta != 0 and old_val == new_val:
            import time as _time
            now = _time.monotonic()
            last_flip = getattr(self, "_last_wheel_page_flip", 0.0)
            if now - last_flip >= 0.38:
                if delta < 0 and vsb.value() >= vsb.maximum():
                    self._last_wheel_page_flip = now
                    self.page_next_signal.emit()
                    event.accept()
                elif delta > 0 and vsb.value() <= vsb.minimum():
                    self._last_wheel_page_flip = now
                    self.page_prev_signal.emit()
                    event.accept()



# --------------------------------------------------------------------------
# SIGNATURE PAD DIALOG (DRAW, SAVE TRANSPARENT PNG & REUSE)
# --------------------------------------------------------------------------
class SignatureCanvasWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(460, 190)
        self.setStyleSheet("background-color: #FFFFFF; border: 1px solid #444444; border-radius: 6px;")
        self.paths = []
        self._current_path = None
        self.pen_color = QColor("#111111")
        self.pen_width = 3.0
        self.setCursor(Qt.CursorShape.CrossCursor)

    def clear(self):
        self.paths.clear()
        self._current_path = None
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._current_path = QPainterPath()
            self._current_path.moveTo(event.position())
            self.paths.append((self._current_path, QColor(self.pen_color), float(self.pen_width)))
            self.update()

    def mouseMoveEvent(self, event):
        if self._current_path is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self._current_path.lineTo(event.position())
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._current_path = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.fillRect(self.rect(), QColor("#FFFFFF"))
        # Subtle baseline guide
        painter.setPen(QPen(QColor("#E0E0E0"), 1, Qt.PenStyle.DashLine))
        y_guide = int(self.height() * 0.78)
        painter.drawLine(24, y_guide, self.width() - 24, y_guide)
        for path, col, width in self.paths:
            pen = QPen(col, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.drawPath(path)
        painter.end()

    def export_cropped_pixmap(self):
        if not self.paths:
            return None
        valid_paths = [(p, c, w) for p, c, w in self.paths if p.elementCount() >= 2 and p.length() > 1.0]
        if not valid_paths:
            return None
        bounds = QRectF()
        for path, _, width in valid_paths:
            br = path.boundingRect().adjusted(-width - 4, -width - 4, width + 4, width + 4)
            bounds = br if bounds.isNull() else bounds.united(br)
        if bounds.width() < 4 or bounds.height() < 4:
            return None

        scale = 2.0
        w = max(8, int(round(bounds.width() * scale)))
        h = max(8, int(round(bounds.height() * scale)))
        img = QImage(w, h, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.scale(scale, scale)
        painter.translate(-bounds.left(), -bounds.top())
        for path, col, width in self.paths:
            pen = QPen(col, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.drawPath(path)
        painter.end()
        return QPixmap.fromImage(img)


class SignaturePadDialog(QDialog):
    SIG_DIR = os.path.join(os.path.expanduser("~"), ".pdf_studyo_signatures")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("İmza Çiz ve Kaydet")
        self.setMinimumSize(540, 420)
        apply_dark_title_bar(self)
        self.selected_pixmap = None
        os.makedirs(self.SIG_DIR, exist_ok=True)
        self._init_ui()

    def _init_ui(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        lbl = QLabel("Aşağıdaki beyaz alana fare veya dokunmatik yüzeyle imzanızı çizin:")
        lbl.setStyleSheet("color: #E2E2E2; font-weight: bold;")
        lay.addWidget(lbl)

        self.canvas = SignatureCanvasWidget()
        lay.addWidget(self.canvas)

        ctrl_row = QHBoxLayout()
        ctrl_row.addWidget(QLabel("Mürekkep:"))
        for name, hex_c in [("Siyah", "#111111"), ("Lacivert", "#0D2B6B"), ("Mavi", "#1565C0")]:
            b = QPushButton(name)
            b.setObjectName("neutralBtn")
            b.clicked.connect(lambda _, c=hex_c: setattr(self.canvas, "pen_color", QColor(c)))
            ctrl_row.addWidget(b)

        ctrl_row.addSpacing(8)
        ctrl_row.addWidget(QLabel("Kalınlık:"))
        self.width_spin = QSpinBox()
        self.width_spin.setRange(1, 8)
        self.width_spin.setValue(3)
        self.width_spin.valueChanged.connect(lambda v: setattr(self.canvas, "pen_width", float(v)))
        ctrl_row.addWidget(self.width_spin)

        ctrl_row.addStretch()
        btn_clear = QPushButton("Temizle")
        btn_clear.setObjectName("neutralBtn")
        btn_clear.clicked.connect(self.canvas.clear)
        ctrl_row.addWidget(btn_clear)

        btn_use = QPushButton("Kaydet ve Belgeye Ekle")
        btn_use.setObjectName("primaryRedBtn")
        btn_use.clicked.connect(self._save_and_use_drawn)
        ctrl_row.addWidget(btn_use)
        lay.addLayout(ctrl_row)

        saved_lbl = QLabel("Kayıtlı İmzalarım (Yerel):")
        saved_lbl.setStyleSheet("color: #CCCCCC; font-weight: bold; margin-top: 6px;")
        lay.addWidget(saved_lbl)

        self.saved_list = QListWidget()
        self.saved_list.setViewMode(QListWidget.ViewMode.IconMode)
        self.saved_list.setIconSize(QSize(130, 52))
        self.saved_list.setMaximumHeight(110)
        self.saved_list.setSpacing(8)
        self.saved_list.setStyleSheet("QListWidget { background-color: #161616; border: 1px solid #2C2C2C; border-radius: 4px; }")
        self.saved_list.itemDoubleClicked.connect(self._use_saved_item)
        lay.addWidget(self.saved_list)

        bot_row = QHBoxLayout()
        btn_use_saved = QPushButton("Seçili İmzayı Ekle")
        btn_use_saved.setObjectName("neutralBtn")
        btn_use_saved.clicked.connect(self._use_selected_saved)
        bot_row.addWidget(btn_use_saved)

        btn_del_saved = QPushButton("Seçiliyi Sil")
        btn_del_saved.setObjectName("neutralBtn")
        btn_del_saved.clicked.connect(self._delete_selected_saved)
        bot_row.addWidget(btn_del_saved)

        bot_row.addStretch()
        btn_cancel = QPushButton("Kapat")
        btn_cancel.setObjectName("neutralBtn")
        btn_cancel.clicked.connect(self.reject)
        bot_row.addWidget(btn_cancel)
        lay.addLayout(bot_row)

        self._refresh_saved_list()

    def _refresh_saved_list(self):
        self.saved_list.clear()
        if not os.path.isdir(self.SIG_DIR):
            return
        files = sorted(
            [f for f in os.listdir(self.SIG_DIR) if f.lower().endswith(".png")],
            reverse=True,
        )
        for fn in files:
            fp = os.path.join(self.SIG_DIR, fn)
            pix = QPixmap(fp)
            if not pix.isNull():
                # Preview on a small white chip so dark signatures are visible
                chip = QPixmap(130, 52)
                chip.fill(QColor("#FFFFFF"))
                p = QPainter(chip)
                scaled = pix.scaled(120, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                p.drawPixmap((130 - scaled.width()) // 2, (52 - scaled.height()) // 2, scaled)
                p.end()
                it = QListWidgetItem(QIcon(chip), fn.replace(".png", ""))
                it.setData(Qt.ItemDataRole.UserRole, fp)
                self.saved_list.addItem(it)

    def _save_and_use_drawn(self):
        pix = self.canvas.export_cropped_pixmap()
        if pix is None or pix.isNull():
            QMessageBox.warning(self, "Uyarı", "Lütfen önce beyaz alana imzanızı çizin.")
            return
        fname = f"imza_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        fpath = os.path.join(self.SIG_DIR, fname)
        pix.save(fpath, "PNG")
        self.selected_pixmap = pix
        self.accept()

    def _use_saved_item(self, item):
        fp = item.data(Qt.ItemDataRole.UserRole)
        if fp and os.path.exists(fp):
            self.selected_pixmap = QPixmap(fp)
            self.accept()

    def _use_selected_saved(self):
        it = self.saved_list.currentItem()
        if it:
            self._use_saved_item(it)

    def _delete_selected_saved(self):
        it = self.saved_list.currentItem()
        if not it:
            return
        fp = it.data(Qt.ItemDataRole.UserRole)
        try:
            if fp and os.path.exists(fp):
                os.remove(fp)
        except Exception:
            pass
        self._refresh_saved_list()


class AcroFormFillDialog(QDialog):
    """Lists and edits interactive AcroForm fields (Text, Checkbox, ComboBox) inside a PDF."""
    def __init__(self, doc, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.setWindowTitle("Etkileşimli PDF Formu Doldur (AcroForm)")
        self.setMinimumSize(560, 460)
        apply_dark_title_bar(self)
        self.field_controls = []  # list of (page_idx, field_name, widget_type, qt_control)
        self._init_ui()

    def _init_ui(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        info = QLabel("Belgede algılanan etkileşimli form alanlarını doldurup 'Uygula ve Kaydet' butonuna tıklayın:")
        info.setStyleSheet("color: #CCCCCC; font-size: 12px;")
        lay.addWidget(info)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        form_lay = QVBoxLayout(inner)
        form_lay.setSpacing(8)

        for p_idx in range(len(self.doc)):
            page = self.doc[p_idx]
            widgets = list(page.widgets() or [])
            for w in widgets:
                wtype = w.field_type
                fname = w.field_name or f"Alan_{p_idx}_{len(self.field_controls)}"
                label_txt = w.field_label or fname
                row_frame = QFrame()
                row_frame.setObjectName("cleanCard")
                r_lay = QHBoxLayout(row_frame)
                r_lay.setContentsMargins(10, 8, 10, 8)
                lbl = QLabel(f"S.{p_idx + 1} | {label_txt}:")
                lbl.setMinimumWidth(180)
                lbl.setStyleSheet("color: #E2E2E2; font-weight: bold;")
                r_lay.addWidget(lbl)

                if wtype == fitz.PDF_WIDGET_TYPE_CHECKBOX:
                    ctrl = QCheckBox("İşaretli")
                    val = str(w.field_value or "").lower()
                    ctrl.setChecked(val not in ("", "off", "false", "0", "none"))
                    r_lay.addWidget(ctrl, stretch=1)
                elif wtype in (fitz.PDF_WIDGET_TYPE_COMBOBOX, fitz.PDF_WIDGET_TYPE_LISTBOX):
                    ctrl = QComboBox()
                    ctrl.setEditable(True)
                    choices = w.choice_values or []
                    for ch in choices:
                        ctrl.addItem(ch[0] if isinstance(ch, (list, tuple)) else str(ch))
                    if w.field_value:
                        ctrl.setCurrentText(str(w.field_value))
                    r_lay.addWidget(ctrl, stretch=1)
                else:
                    ctrl = QLineEdit(str(w.field_value or ""))
                    r_lay.addWidget(ctrl, stretch=1)

                form_lay.addWidget(row_frame)
                self.field_controls.append((p_idx, fname, wtype, ctrl))

        form_lay.addStretch()
        scroll.setWidget(inner)
        lay.addWidget(scroll, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("İptal")
        btn_cancel.setObjectName("neutralBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Formu Uygula ve Kaydet")
        btn_save.setObjectName("primaryRedBtn")
        btn_save.clicked.connect(self.accept)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_save)
        lay.addLayout(btn_row)

    def apply_values_to_doc(self, out_doc):
        val_map = {}
        for p_idx, fname, wtype, ctrl in self.field_controls:
            if isinstance(ctrl, QCheckBox):
                val = True if ctrl.isChecked() else False
            elif isinstance(ctrl, QComboBox):
                val = ctrl.currentText()
            else:
                val = ctrl.text()
            val_map[(p_idx, fname)] = val

        for p_idx in range(len(out_doc)):
            page = out_doc[p_idx]
            for w in (page.widgets() or []):
                key = (p_idx, w.field_name)
                if key in val_map:
                    w.field_value = val_map[key]
                    w.update()


class PdfEditorTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.doc = None
        self.current_page_idx = 0
        self.is_modified = False
        self._manual_zoom = False
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        toolbar = QFrame()
        toolbar.setObjectName("cleanCard")
        tb_vbox = QVBoxLayout(toolbar)
        tb_vbox.setContentsMargins(8, 6, 8, 6)
        tb_vbox.setSpacing(6)

        # Row 1: File, Navigation & Save
        row1 = QHBoxLayout()
        row1.setSpacing(6)

        open_btn = QPushButton(" PDF Aç")
        open_btn.setObjectName("primaryRedBtn")
        open_btn.setIcon(make_svg_icon("folder", "#FFFFFF", size=14))
        open_btn.setIconSize(QSize(14, 14))
        open_btn.clicked.connect(self.open_pdf)
        row1.addWidget(open_btn)

        self.btn_undo = QPushButton(" Geri Al")
        self.btn_undo.setObjectName("neutralBtn")
        self.btn_undo.setIcon(make_svg_icon("undo", "#D4D4D4", size=14))
        self.btn_undo.setIconSize(QSize(14, 14))
        self.btn_undo.setToolTip("Son işlemi geri al (Ctrl+Z)")
        row1.addWidget(self.btn_undo)

        self.btn_redo = QPushButton(" İleri Al")
        self.btn_redo.setObjectName("neutralBtn")
        self.btn_redo.setIcon(make_svg_icon("redo", "#D4D4D4", size=14))
        self.btn_redo.setIconSize(QSize(14, 14))
        self.btn_redo.setToolTip("Geri alınan işlemi yinele (Ctrl+Y)")
        row1.addWidget(self.btn_redo)

        row1.addStretch()

        prev_btn = QPushButton(" Önceki")
        prev_btn.setObjectName("neutralBtn")
        prev_btn.setIcon(make_svg_icon("chev-left", "#D4D4D4", size=13))
        prev_btn.setIconSize(QSize(13, 13))
        prev_btn.clicked.connect(self.prev_page)
        row1.addWidget(prev_btn)

        self.page_spin = QSpinBox()
        self.page_spin.setRange(0, 0)
        self.page_spin.setFixedWidth(62)
        self.page_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_spin.setKeyboardTracking(False)
        self.page_spin.setToolTip("Gitmek istediğiniz sayfa numarasını yazıp Enter'a basın (Ctrl+G)")
        self.page_spin.valueChanged.connect(self._on_page_spin_changed)
        row1.addWidget(self.page_spin)

        self.page_lbl = QLabel("/ 0")
        self.page_lbl.setStyleSheet("font-weight: bold; color: #CCCCCC; padding: 0 4px;")
        row1.addWidget(self.page_lbl)

        next_btn = QPushButton("Sonraki ")
        next_btn.setObjectName("neutralBtn")
        next_btn.setIcon(make_svg_icon("chev-right", "#D4D4D4", size=13))
        next_btn.setIconSize(QSize(13, 13))
        next_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        next_btn.clicked.connect(self.next_page)
        row1.addWidget(next_btn)

        row1.addStretch()

        save_btn = QPushButton(" PDF'i Kaydet")
        save_btn.setObjectName("primaryRedBtn")
        save_btn.setIcon(make_svg_icon("save", "#FFFFFF", size=14))
        save_btn.setIconSize(QSize(14, 14))
        save_btn.clicked.connect(self.save_edited_pdf)
        row1.addWidget(save_btn)
        tb_vbox.addLayout(row1)

        # Row 2: Editing Tools (stays readable even in half-screen split view)
        row2 = QHBoxLayout()
        row2.setSpacing(5)

        self.btn_select = QPushButton(" Seç / Taşı")
        self.btn_select.setObjectName("neutralBtn")
        self.btn_select.setIcon(make_svg_icon("pointer", "#D4D4D4", size=14))
        self.btn_select.setIconSize(QSize(14, 14))
        self.btn_select.setToolTip("Öğeleri taşıyın, çift tıklayıp düzenleyin veya Delete ile silin")
        self.btn_select.clicked.connect(lambda: self.set_tool("select"))
        row2.addWidget(self.btn_select)

        self.btn_edit_txt = QPushButton(" Metni Değiştir")
        self.btn_edit_txt.setObjectName("neutralBtn")
        self.btn_edit_txt.setIcon(make_svg_icon("type", "#D4D4D4", size=14))
        self.btn_edit_txt.setIconSize(QSize(14, 14))
        self.btn_edit_txt.setToolTip("Mevcut yazıya tıklayın veya (taranmış PDF'te) hücreyi sürükleyerek seçip değiştirin")
        self.btn_edit_txt.clicked.connect(lambda: self.set_tool("edit_text"))
        row2.addWidget(self.btn_edit_txt)

        self.btn_txt = QPushButton(" Metin Ekle")
        self.btn_txt.setObjectName("neutralBtn")
        self.btn_txt.setIcon(make_svg_icon("plus", "#D4D4D4", size=14))
        self.btn_txt.setIconSize(QSize(14, 14))
        self.btn_txt.setToolTip("Sayfada herhangi bir yere yeni metin ekleyin")
        self.btn_txt.clicked.connect(lambda: self.set_tool("text"))
        row2.addWidget(self.btn_txt)

        self.btn_pen = QPushButton(" Kalem")
        self.btn_pen.setObjectName("neutralBtn")
        self.btn_pen.setIcon(make_svg_icon("pen", "#D4D4D4", size=14))
        self.btn_pen.setIconSize(QSize(14, 14))
        self.btn_pen.clicked.connect(lambda: self.set_tool("pen"))
        row2.addWidget(self.btn_pen)

        self.btn_hl = QPushButton(" Vurgula")
        self.btn_hl.setObjectName("neutralBtn")
        self.btn_hl.setIcon(make_svg_icon("highlight", "#D4D4D4", size=14))
        self.btn_hl.setIconSize(QSize(14, 14))
        self.btn_hl.clicked.connect(lambda: self.set_tool("highlight"))
        row2.addWidget(self.btn_hl)

        self.btn_img = QPushButton("İmza ▾")
        self.btn_img.setObjectName("neutralBtn")
        self.btn_img.setToolTip("El imzası çizin, kayıtlı imzalarınızı kullanın veya resim/damga ekleyin")
        sig_menu = QMenu(self)
        act_draw_sig = QAction("✍ İmza Çiz / Kayıtlı İmzalarım", self)
        act_draw_sig.triggered.connect(self.open_signature_pad)
        sig_menu.addAction(act_draw_sig)
        act_img_sig = QAction("🖼 Dosyadan İmza / Damga Resmi Ekle", self)
        act_img_sig.triggered.connect(self.add_image_stamp)
        sig_menu.addAction(act_img_sig)
        self.btn_img.setMenu(sig_menu)
        row2.addWidget(self.btn_img)

        self.btn_form = QPushButton("Form Doldur")
        self.btn_form.setObjectName("neutralBtn")
        self.btn_form.setToolTip("Belgedeki etkileşimli PDF form alanlarını (AcroForm) doldurun")
        self.btn_form.clicked.connect(self.open_acroform_filler)
        row2.addWidget(self.btn_form)

        self.btn_white = QPushButton(" Beyazlat")
        self.btn_white.setObjectName("neutralBtn")
        self.btn_white.setIcon(make_svg_icon("eraser", "#D4D4D4", size=14))
        self.btn_white.setIconSize(QSize(14, 14))
        self.btn_white.clicked.connect(lambda: self.set_tool("whiteout"))
        row2.addWidget(self.btn_white)

        self.color_btn = QPushButton(" Renk")
        self.color_btn.setObjectName("neutralBtn")
        self.color_btn.setIcon(make_svg_icon("palette", "#D4D4D4", size=14))
        self.color_btn.setIconSize(QSize(14, 14))
        self.color_btn.setStyleSheet("border-left: 4px solid #D32F2F; padding-left: 8px;")
        self.color_btn.setToolTip("Kalem ve metin rengini seç")
        self.color_btn.clicked.connect(self.choose_color)
        row2.addWidget(self.color_btn)

        row2.addStretch()
        tb_vbox.addLayout(row2)

        layout.addWidget(toolbar)

        self.scene = QGraphicsScene(self)
        self.canvas_view = EditorCanvasView(self.scene, self)
        self.canvas_view.item_added_signal.connect(self.mark_as_modified)
        self.zoom_render_timer = QTimer(self)
        self.zoom_render_timer.setSingleShot(True)
        self.zoom_render_timer.setInterval(80)
        self.zoom_render_timer.timeout.connect(self._refresh_bg_for_current_zoom)
        self.canvas_view.zoom_changed_signal.connect(self._on_manual_zoom)
        self.canvas_view.page_next_signal.connect(self.next_page)
        self.canvas_view.page_prev_signal.connect(lambda: self.prev_page(to_bottom=True))
        layout.addWidget(self.canvas_view)

        self.btn_undo.clicked.connect(self.canvas_view.undo)
        self.btn_redo.clicked.connect(self.canvas_view.redo)
        self.set_tool("select")

        undo_shortcut = QShortcut(QKeySequence("Ctrl+Z"), self)
        undo_shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        undo_shortcut.activated.connect(self.canvas_view.undo)

        redo_shortcut1 = QShortcut(QKeySequence("Ctrl+Y"), self)
        redo_shortcut1.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        redo_shortcut1.activated.connect(self.canvas_view.redo)
        redo_shortcut2 = QShortcut(QKeySequence("Ctrl+Shift+Z"), self)
        redo_shortcut2.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        redo_shortcut2.activated.connect(self.canvas_view.redo)

        goto_shortcut = QShortcut(QKeySequence("Ctrl+G"), self)
        goto_shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        goto_shortcut.activated.connect(lambda: (self.page_spin.setFocus(), self.page_spin.selectAll()))

    def mark_as_modified(self):
        self.is_modified = True
        self.status_callback("Değişiklik yapıldı (Kaydedilmedi).")

    def change_font_size(self, val):
        if hasattr(self, 'canvas_view'):
            self.canvas_view.font_size = float(val)
            for item in self.scene.selectedItems():
                if isinstance(item, SmartPdfTextItem):
                    item.pdf_font_size = float(val)
                    item.apply_style()
                    self.mark_as_modified()
                elif isinstance(item, QGraphicsTextItem):
                    font = item.font()
                    font.setPointSize(val)
                    item.setFont(font)
                    self.mark_as_modified()

    def set_tool(self, tool_name):
        self.canvas_view.mode = tool_name
        if tool_name != "edit_text":
            self.canvas_view.clear_helper_overlays()
            self.canvas_view.viewport().unsetCursor()

        for btn in [self.btn_select, self.btn_edit_txt, self.btn_pen, self.btn_hl, self.btn_txt, self.btn_img, self.btn_white]:
            btn.setStyleSheet("")

        active_map = {
            "select": self.btn_select,
            "edit_text": self.btn_edit_txt,
            "pen": self.btn_pen,
            "highlight": self.btn_hl,
            "text": self.btn_txt,
            "whiteout": self.btn_white
        }

        if tool_name in active_map:
            btn = active_map[tool_name]
            btn.setStyleSheet("background-color: #D32F2F; color: #FFFFFF; border: 1px solid #D32F2F; font-weight: bold;")

        if tool_name == "select":
            self.canvas_view.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        else:
            self.canvas_view.setDragMode(QGraphicsView.DragMode.NoDrag)

        if tool_name == "edit_text":
            self.status_callback("Metni Değiştir: Yazıya tıklayın veya (taranmış PDF'te) hücreyi fareyle sürükleyerek seçin.")

    def prompt_save_if_modified(self):
        if self.is_modified:
            reply = QMessageBox.question(
                self,
                "Değişiklikleri Kaydet",
                "Düzenleme yapılan belgede kaydedilmemiş değişiklikler var.\nKaydetmek istiyor musunuz?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )
            if reply == QMessageBox.StandardButton.Save:
                return self.save_edited_pdf()
            elif reply == QMessageBox.StandardButton.Cancel:
                return False
        return True

    def choose_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.canvas_view.pen_color = color
            self.canvas_view.text_color = color
            if hasattr(self, "color_btn"):
                self.color_btn.setStyleSheet(f"border-left: 4px solid {color.name()}; padding-left: 8px;")

    def open_pdf(self):
        if not self.prompt_save_if_modified():
            return
        fpath, _ = QFileDialog.getOpenFileName(
            self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if not fpath:
            return
        self.open_pdf_by_path(fpath)

    def _on_page_spin_changed(self, val):
        if not self.doc or val < 1 or val > len(self.doc):
            return
        target_idx = val - 1
        if target_idx == self.current_page_idx:
            return
        self.go_to_page(target_idx)

    def go_to_page(self, page_idx):
        if not self.doc or not (0 <= page_idx < len(self.doc)):
            return
        if page_idx == self.current_page_idx:
            return
        if not self.prompt_save_if_modified():
            self.page_spin.blockSignals(True)
            self.page_spin.setValue(self.current_page_idx + 1)
            self.page_spin.blockSignals(False)
            return
        self.current_page_idx = page_idx
        self.is_modified = False
        self.render_current_page()

    def prev_page(self, *args, to_bottom=False):
        if self.doc and self.current_page_idx > 0:
            if not self.prompt_save_if_modified():
                return
            self.current_page_idx -= 1
            self.is_modified = False
            self.render_current_page()
            if to_bottom:
                QTimer.singleShot(45, lambda: self.canvas_view.verticalScrollBar().setValue(self.canvas_view.verticalScrollBar().maximum()))

    def next_page(self):
        if self.doc and self.current_page_idx < len(self.doc) - 1:
            if not self.prompt_save_if_modified():
                return
            self.current_page_idx += 1
            self.is_modified = False
            self.render_current_page()

    def open_pdf_by_path(self, fpath):
        if not os.path.exists(fpath):
            return
        self.current_pdf_path = fpath
        if self.doc:
            self.doc.close()
        self.doc = fitz.open(fpath)
        if self.doc.needs_pass:
            self.doc.close()
            self.doc = None
            self.current_pdf_path = None
            self.is_modified = False
            self.scene.clear()
            self.canvas_view.undo_stack.clear()
            self.canvas_view.redo_stack.clear()
            if hasattr(self, "page_spin"):
                self.page_spin.blockSignals(True)
                self.page_spin.setRange(0, 0)
                self.page_spin.setValue(0)
                self.page_spin.blockSignals(False)
            if hasattr(self, "page_lbl"):
                self.page_lbl.setText("/ 0")
            return
        self.current_page_idx = 0
        self.is_modified = False
        self.render_current_page()

    def _extract_page_words(self, page, has_pct_i=False, has_semi_i=False):
        words = []
        try:
            for w in page.get_text("words"):
                x0, y0, x1, y1, txt = w[0], w[1], w[2], w[3], w[4]
                if txt and txt.strip():
                    txt = repair_corrupted_pdf_text(txt, has_pct_i, has_semi_i)
                    words.append({
                        "rect": QRectF(x0, y0, x1 - x0, y1 - y0),
                        "text": txt,
                    })
        except Exception:
            pass
        return words

    def _extract_page_text_spans(self, page, has_pct_i=False, has_semi_i=False):
        spans = []
        try:
            d = page.get_text("dict")
            for b in d.get("blocks", []):
                if b.get("type") != 0:
                    continue
                for l in b.get("lines", []):
                    for s in l.get("spans", []):
                        txt = s.get("text", "")
                        if not txt.strip():
                            continue
                        txt = repair_corrupted_pdf_text(txt, has_pct_i, has_semi_i)
                        x0, y0, x1, y1 = s["bbox"]
                        c = s.get("color", 0)
                        qcol = QColor((c >> 16) & 255, (c >> 8) & 255, c & 255)
                        flags = s.get("flags", 0)
                        font_name = s.get("font", "Arial")
                        fn_low = font_name.lower()
                        is_bold = bool(flags & 16) or ("bold" in fn_low) or ("cmbx" in fn_low) or ("lmbx" in fn_low) or ("ecbx" in fn_low)
                        is_italic = bool(flags & 2) or ("italic" in fn_low) or ("oblique" in fn_low) or ("cmti" in fn_low) or ("cmsl" in fn_low) or ("cmmi" in fn_low)
                        ox, oy = s.get("origin", (x0, y1))
                        spans.append({
                            "rect": QRectF(x0, y0, x1 - x0, y1 - y0),
                            "text": txt,
                            "size": float(s.get("size", 11.0)),
                            "font": font_name,
                            "flags": flags,
                            "color": qcol,
                            "bold": is_bold,
                            "italic": is_italic,
                            "origin": QPointF(ox, oy),
                        })
        except Exception:
            pass
        return spans

    def render_current_page(self):
        if not self.doc:
            return

        self._manual_zoom = False
        self.canvas_view.clear_helper_overlays()
        self.canvas_view.undo_stack.clear()
        self.canvas_view.redo_stack.clear()
        self.scene.clear()
        page = self.doc[self.current_page_idx]

        # Native PDF page size (72 DPI)
        page_w = page.rect.width
        page_h = page.rect.height
        self.scene.setSceneRect(0, 0, page_w, page_h)
        self.canvas_view.setSceneRect(0, 0, page_w, page_h)

        # Detect broken ToUnicode CMap once per page and extract repaired spans & words
        raw_page_txt = page.get_text()
        has_pct_i, has_semi_i = detect_page_broken_cmap(raw_page_txt)
        self.canvas_view.page_text_spans = self._extract_page_text_spans(page, has_pct_i, has_semi_i)
        self.canvas_view.page_words = self._extract_page_words(page, has_pct_i, has_semi_i)
        page_font_buffers = {}
        try:
            for f_info in (page.get_fonts(full=True) or []):
                xref = f_info[0]
                basefont = f_info[3] if len(f_info) > 3 else ""
                if not xref or not basefont:
                    continue
                try:
                    _, _, _, content = self.doc.extract_font(xref)
                    if content:
                        page_font_buffers[basefont] = content
                        if "+" in basefont:
                            page_font_buffers[basefont.split("+", 1)[1]] = content
                except Exception:
                    pass
        except Exception:
            pass
        self.canvas_view.page_font_buffers = page_font_buffers

        # Create background pixmap item (Lanczos3 1:1 physical pixel resolution)
        self.bg_pixmap_item = QGraphicsPixmapItem()
        self.bg_pixmap_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self.bg_pixmap_item.setPos(0, 0)
        self.bg_pixmap_item.setZValue(0)
        self.scene.addItem(self.bg_pixmap_item)

        vw = self.canvas_view.viewport().width()
        if vw > 50 and page_w > 0:
            scale = (vw - 24) / page_w
            self._update_bg_pixmap(page, view_scale=scale)
            self.canvas_view.setTransform(QTransform.fromScale(scale, scale))
            self.canvas_view.centerOn(page_w / 2.0, 0)
            self.canvas_view.verticalScrollBar().setValue(0)
        else:
            self._update_bg_pixmap(page, view_scale=1.0)
            self.canvas_view.resetTransform()
            QTimer.singleShot(30, self._fit_to_width)
        if hasattr(self, "page_spin"):
            self.page_spin.blockSignals(True)
            self.page_spin.setRange(1, len(self.doc))
            self.page_spin.setValue(self.current_page_idx + 1)
            self.page_spin.blockSignals(False)
        self.page_lbl.setText(f"/ {len(self.doc)}")

    def _refresh_bg_for_current_zoom(self):
        if self.doc and 0 <= self.current_page_idx < len(self.doc):
            curr_scale = max(0.2, self.canvas_view.transform().m11())
            self._update_bg_pixmap(self.doc[self.current_page_idx], view_scale=curr_scale)

    def _update_bg_pixmap(self, page, view_scale):
        """Renders PDF background via 2x MuPDF + Lanczos3 to exact 1:1 physical pixels (up to 450 DPI on zoom)."""
        dpr = self.devicePixelRatioF()
        if dpr < 1.0:
            dpr = 1.0
        phys_w = min(3800, max(300, int(round(page.rect.width * view_scale * dpr))))
        phys_h = max(16, int(round(phys_w * (page.rect.height / max(1.0, page.rect.width)))))
        img = render_crisp_pdf_qimage(page, phys_w, phys_h)
        eff_dpi = (phys_w / max(1.0, page.rect.width)) * 72.0
        self.canvas_view.bg_qimage = img
        self.canvas_view.bg_dpi = eff_dpi
        pixmap = QPixmap.fromImage(img)
        if hasattr(self, 'bg_pixmap_item') and self.bg_pixmap_item and self.bg_pixmap_item.scene():
            self.bg_pixmap_item.setPixmap(pixmap)
            self.bg_pixmap_item.setScale(page.rect.width / phys_w)
        phys_scale = phys_w / max(1.0, page.rect.width)
        for it in self.scene.items():
            if isinstance(it, SmartPdfTextItem):
                it.invalidate_render_cache(phys_scale)

    def _on_manual_zoom(self):
        self._manual_zoom = True
        self.zoom_render_timer.start()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.doc and not self._manual_zoom:
            QTimer.singleShot(40, self._fit_to_width)

    def _fit_to_width(self):
        """Scale canvas so page fills the viewport width with crisp 2.0x supersampled rendering."""
        sr = self.scene.sceneRect()
        if sr.width() <= 0 or not self.doc:
            return
        vw = self.canvas_view.viewport().width()
        if vw <= 0:
            return
        margin = 24
        scale = (vw - margin) / sr.width()
        self._update_bg_pixmap(self.doc[self.current_page_idx], view_scale=scale)
        self.canvas_view.resetTransform()
        self.canvas_view.scale(scale, scale)
        self.canvas_view.centerOn(sr.center().x(), 0)
        self.canvas_view.verticalScrollBar().setValue(0)

    def _place_stamp_pixmap(self, pixmap):
        if pixmap and not pixmap.isNull():
            scaled = pixmap.scaled(220, 220, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            item = ResizablePixmapItem(scaled)
            view_center = self.canvas_view.mapToScene(
                self.canvas_view.viewport().rect().center())
            item.setPos(view_center.x() - scaled.width() / 2,
                        view_center.y() - scaled.height() / 2)
            self.canvas_view.add_item_to_scene(item)
            item.setSelected(True)

    def open_signature_pad(self):
        if not self.doc:
            QMessageBox.information(self, "Bilgi", "Lütfen önce bir PDF dosyası açın.")
            return
        dlg = SignaturePadDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.selected_pixmap:
            self._place_stamp_pixmap(dlg.selected_pixmap)
            self.set_tool("select")

    def open_acroform_filler(self):
        if not self.doc:
            QMessageBox.information(self, "Bilgi", "Lütfen önce bir PDF dosyası açın.")
            return
        total_widgets = sum(len(list(self.doc[i].widgets() or [])) for i in range(len(self.doc)))
        if total_widgets == 0:
            QMessageBox.information(
                self,
                "Form Alanı Bulunamadı",
                "Bu PDF belgesinde etkileşimli form alanı (AcroForm) bulunmuyor.\n"
                "Üzerine doğrudan yazı yazmak için 'Metin Ekle' veya 'Metni Değiştir' aracını kullanabilirsiniz."
            )
            return
        dlg = AcroFormFillDialog(self.doc, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            base = os.path.splitext(os.path.basename(self.current_pdf_path or "Form"))[0]
            save_path, _ = QFileDialog.getSaveFileName(self, "Doldurulmuş Formu Kaydet", f"{base}_doldurulmus.pdf", "PDF Dosyası (*.pdf)")
            if not save_path:
                return
            if self.current_pdf_path and os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
                QMessageBox.warning(self, "Uyarı", "Açık dosyanın üzerine doğrudan yazılamaz. Lütfen farklı bir dosya adı seçin.")
                return
            try:
                out_doc = fitz.open()
                out_doc.insert_pdf(self.doc)
                dlg.apply_values_to_doc(out_doc)
                out_doc.save(save_path, garbage=4, deflate=True)
                out_doc.close()
                self.status_callback(f"Doldurulmuş PDF formu kaydedildi: {save_path}")
                QMessageBox.information(self, "Başarılı", f"Form alanları dolduruldu ve kaydedildi:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Form kaydedilirken hata oluştu:\n{str(e)}")

    def add_image_stamp(self):
        if not self.doc:
            QMessageBox.information(self, "Bilgi", "Lütfen önce bir PDF dosyası açın.")
            return
        fpath, _ = QFileDialog.getOpenFileName(
            self, "Resim / İmza Seçin", "", "Resim Dosyaları (*.png *.jpg *.jpeg *.bmp)"
        )
        if fpath:
            pixmap = QPixmap(fpath)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(220, 220, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                item = ResizablePixmapItem(pixmap)
                view_center = self.canvas_view.mapToScene(
                    self.canvas_view.viewport().rect().center())
                item.setPos(view_center.x() - pixmap.width() / 2,
                            view_center.y() - pixmap.height() / 2)
                self.canvas_view.add_item_to_scene(item)
                item.setSelected(True)

    def apply_edits_to_pdf_page(self, page):
        """Applies all scene edits to a PyMuPDF page cleanly as native vector elements."""
        items = self.scene.items(Qt.SortOrder.AscendingOrder)

        # 1. Redactions for CoverRectItems (removes old text cleanly while preserving table lines & images)
        cover_items = []
        for item in items:
            if item is self.canvas_view.hover_rect_item or item is self.canvas_view.edit_drag_rect_item:
                continue
            if isinstance(item, CoverRectItem) and item.isVisible():
                r = item.mapRectToScene(item.rect())
                frect = fitz.Rect(r.left(), r.top(), r.right(), r.bottom())
                fill_rgb = (item.bg_color.redF(), item.bg_color.greenF(), item.bg_color.blueF())
                cover_items.append((frect, fill_rgb, item.is_redact))
                if item.is_redact:
                    page.add_redact_annot(frect, fill=fill_rgb)

        if any(is_red for _, _, is_red in cover_items):
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_NONE,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE
            )

        # Draw crisp vector cover rects (ensures scanned/image PDFs are also covered cleanly)
        for frect, fill_rgb, _ in cover_items:
            page.draw_rect(frect, color=None, fill=fill_rgb, overlay=True)

        # 2. Vector Drawings (Pen & Highlight)
        for item in items:
            if isinstance(item, QGraphicsPathItem) and item.isVisible():
                pen = item.pen()
                col = pen.color()
                rgb = (col.redF(), col.greenF(), col.blueF())
                opacity = col.alphaF()
                width = max(0.5, pen.widthF())
                shape = page.new_shape()
                for poly in item.path().toSubpathPolygons():
                    pts = []
                    for pt in poly:
                        spt = item.mapToScene(pt)
                        pts.append(fitz.Point(spt.x(), spt.y()))
                    if len(pts) >= 2:
                        shape.draw_polyline(pts)
                shape.finish(color=rgb, width=width, lineCap=1, lineJoin=1, stroke_opacity=opacity)
                shape.commit(overlay=True)

        # 3. Image Stamps (ResizablePixmapItem)
        for item in items:
            if isinstance(item, ResizablePixmapItem) and item.isVisible():
                r = item.mapRectToScene(item.boundingRect())
                frect = fitz.Rect(r.left(), r.top(), r.right(), r.bottom())
                buf = QBuffer()
                buf.open(QIODevice.OpenModeFlag.WriteOnly)
                item._pixmap.save(buf, "PNG")
                png_bytes = bytes(buf.data())
                buf.close()
                if png_bytes:
                    page.insert_image(frect, stream=png_bytes, overlay=True)

        # 4. Vector Text (SmartPdfTextItem & QGraphicsTextItem) with Turkish Unicode TTF font embedding
        loaded_fonts = {}
        for item in items:
            if isinstance(item, QGraphicsTextItem) and item.isVisible():
                text = item.toPlainText()
                if not text:
                    continue
                if isinstance(item, SmartPdfTextItem):
                    family = item.font_family
                    fontsize = item.pdf_font_size
                    bold = item.is_bold
                    italic = item.is_italic
                    col = item.text_color
                else:
                    qfont = item.font()
                    family = qfont.family()
                    fontsize = float(qfont.pointSizeF() if qfont.pointSizeF() > 0 else 12.0)
                    bold = qfont.bold()
                    italic = qfont.italic()
                    col = item.defaultTextColor()

                emb_buf = None
                if isinstance(item, SmartPdfTextItem) and item.embedded_font_buffer and can_use_embedded_font(item.embedded_font_buffer, text):
                    emb_buf = item.embedded_font_buffer
                if emb_buf is not None:
                    buf_key = ("emb", len(emb_buf), emb_buf[:32])
                    if buf_key not in loaded_fonts:
                        fname = f"F_edit_{len(loaded_fonts)}"
                        page.insert_font(fontname=fname, fontbuffer=emb_buf)
                        loaded_fonts[buf_key] = fname
                    pdf_fontname = loaded_fonts[buf_key]
                else:
                    font_file = resolve_windows_font_file(family, bold, italic)
                    if font_file:
                        if font_file not in loaded_fonts:
                            fname = f"F_edit_{len(loaded_fonts)}"
                            page.insert_font(fontname=fname, fontfile=font_file)
                            loaded_fonts[font_file] = fname
                        pdf_fontname = loaded_fonts[font_file]
                    else:
                        pdf_fontname = "helv"

                base_pos = item.scenePos()
                rgb = (col.redF(), col.greenF(), col.blueF())
                if isinstance(item, SmartPdfTextItem):
                    base_off_y = item.baseline_offset_y
                    line_step = item.line_height_pt
                    margin = 0.0
                else:
                    fm = QFontMetricsF(item.font())
                    margin = item.document().documentMargin()
                    base_off_y = margin + fm.ascent()
                    line_step = fm.lineSpacing()
                for line_idx, line in enumerate(text.split("\n")):
                    if not line:
                        continue
                    bx = base_pos.x() + margin
                    by = base_pos.y() + base_off_y + line_idx * line_step
                    page.insert_text(
                        fitz.Point(bx, by),
                        line,
                        fontname=pdf_fontname,
                        fontsize=fontsize,
                        color=rgb,
                        overlay=True,
                    )

    def save_edited_pdf(self):
        if not self.doc:
            return False

        default_name = "Duzenlenmis_Belge.pdf"
        if self.current_pdf_path:
            base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
            default_name = f"{base}_duzenlenmis.pdf"

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Düzenlenmiş PDF'i Kaydet", default_name, "PDF Dosyası (*.pdf)"
        )
        if not save_path:
            return False

        try:
            out_doc = fitz.open()
            out_doc.insert_pdf(self.doc)
            target_page = out_doc[self.current_page_idx]
            self.apply_edits_to_pdf_page(target_page)

            # Safe save even if overwriting the currently open PDF
            same_file = self.current_pdf_path and os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path)
            if same_file:
                tmp_path = save_path + ".tmp_save.pdf"
                out_doc.save(tmp_path, garbage=4, deflate=True)
                out_doc.close()
                try:
                    self.doc.close()
                    os.replace(tmp_path, save_path)
                    self.doc = fitz.open(save_path)
                    self.render_current_page()
                except PermissionError:
                    self.doc = fitz.open(self.current_pdf_path)
                    try:
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)
                    except Exception:
                        pass
                    QMessageBox.warning(self, "Dosya Kullanımda", "Bu PDF dosyası başka bir sekmede veya programda açık olduğu için üzerine yazılamadı.\nLütfen farklı bir dosya adı ile kaydedin.")
                    return False
            else:
                out_doc.save(save_path, garbage=4, deflate=True)
                out_doc.close()

            self.is_modified = False
            QMessageBox.information(self, "Başarılı", f"Düzenlenmiş PDF vektörel kalitede kaydedildi:\n{save_path}")
            self.status_callback(f"Kaydedildi: {save_path}")
            return True
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF kaydedilirken hata oluştu:\n{str(e)}")
            return False


