import sys
import os
import io
import re
import json
import datetime
import ctypes
import subprocess
import tempfile
import difflib
import zipfile
import shutil
import urllib.request
import fitz  # PyMuPDF
from PIL import Image as PilImage, ImageOps
try:
    import winreg
except ImportError:
    winreg = None

# Offline Conversion Libraries
try:
    from pdf2docx import Converter as Pdf2DocxConverter
    PDF2DOCX_AVAILABLE = True
except ImportError:
    PDF2DOCX_AVAILABLE = False

try:
    import docx
    PYTHON_DOCX_AVAILABLE = True
except ImportError:
    PYTHON_DOCX_AVAILABLE = False

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
from pypdf import PdfWriter, PdfReader

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QListWidget, QListWidgetItem, QFileDialog, QMessageBox,
    QScrollArea, QToolBar, QColorDialog, QSpinBox, QLineEdit, QTextEdit, QComboBox,
    QSplitter, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QGraphicsPathItem,
    QGraphicsTextItem, QGraphicsRectItem, QGraphicsItem, QFrame, QAbstractItemView,
    QHeaderView, QTableWidget, QTableWidgetItem, QProgressBar, QDialog, QStackedWidget,
    QButtonGroup, QToolButton, QGraphicsDropShadowEffect, QMenuBar, QMenu, QTabWidget,
    QTabBar, QGridLayout, QSizePolicy, QFontComboBox, QInputDialog, QRadioButton,
    QDoubleSpinBox, QCheckBox, QTreeWidget, QTreeWidgetItem
)
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import (
    QPixmap, QImage, QColor, QPen, QBrush, QFont, QPainter, QPainterPath,
    QCursor, QTransform, QIcon, QKeySequence, QShortcut, QAction, QActionGroup, QDragEnterEvent, QDropEvent,
    QWheelEvent, QKeyEvent, QFontMetricsF, QFontDatabase, QDesktopServices
)
from PyQt6.QtCore import Qt, QPoint, QPointF, QRect, QRectF, QSize, pyqtSignal, QThread, QTimer, QEvent, QObject, QBuffer, QIODevice, QUrl
try:
    from PyQt6.QtNetwork import QLocalServer, QLocalSocket
    QT_NETWORK_AVAILABLE = True
except ImportError:
    QT_NETWORK_AVAILABLE = False
try:
    from PyQt6.QtSvg import QSvgRenderer
    QT_SVG_AVAILABLE = True
except ImportError:
    QT_SVG_AVAILABLE = False

# Crisp Monochrome Vector SVG Icon Library (Lucide-style, 24x24 viewBox, High-DPI rendered)
_SVG_PATHS = {
    "home": '<path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"/>',
    "file-text": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 12 12 17 22 12"/><polyline points="2 17 12 22 22 17"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "scan": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><line x1="7" y1="12" x2="17" y2="12"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="9" y1="16" x2="15" y2="16"/>',
    "repeat": '<polyline points="17 2 21 6 17 10"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 22 3 18 7 14"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/>',
    "minimize": '<polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "folder": '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>',
    "panel": '<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/>',
    "chev-left": '<polyline points="15 18 9 12 15 6"/>',
    "chev-right": '<polyline points="9 18 15 12 9 6"/>',
    "minus": '<line x1="5" y1="12" x2="19" y2="12"/>',
    "plus": '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
    "hand": '<path d="M18 11V6a2 2 0 0 0-4 0v5"/><path d="M14 10V4a2 2 0 0 0-4 0v6"/><path d="M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    "eye": '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
    "printer": '<polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
    "save": '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>',
    "undo": '<path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/>',
    "redo": '<path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3l3 2.7"/>',
    "pointer": '<path d="M3 3l7.07 16.97 2.51-7.39 7.39-2.51L3 3z"/>',
    "type": '<polyline points="4 7 4 4 20 4 20 7"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/>',
    "highlight": '<path d="M9 11l-6 6v3h9l3-3"/><path d="M22 12l-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/>',
    "eraser": '<path d="M20 20H7L3 16c-.8-.8-.8-2 0-2.8L13.4 2.8c.8-.8 2-.8 2.8 0l5 5c.8.8.8 2 0 2.8L11 20"/>',
    "palette": '<circle cx="13.5" cy="6.5" r="1.2"/><circle cx="17.5" cy="10.5" r="1.2"/><circle cx="8.5" cy="7.5" r="1.2"/><circle cx="6.5" cy="12.5" r="1.2"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.93 0 1.5-.67 1.5-1.5 0-.39-.15-.74-.39-1.01-.23-.26-.38-.61-.38-.99 0-.83.67-1.5 1.5-1.5H16c3.31 0 6-2.69 6-6 0-4.96-4.49-9-10-9z"/>',
}
_SVG_ICON_CACHE = {}


def make_svg_icon(name, color="#CCCCCC", active_color=None, size=16):
    key = (name, color, active_color, size)
    if key in _SVG_ICON_CACHE:
        return _SVG_ICON_CACHE[key]
    if not QT_SVG_AVAILABLE or name not in _SVG_PATHS:
        return QIcon()

    def _render_pix(stroke_col):
        svg_str = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size*2}" height="{size*2}" '
            f'viewBox="0 0 24 24" fill="none" stroke="{stroke_col}" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round">{_SVG_PATHS[name]}</svg>'
        )
        renderer = QSvgRenderer(svg_str.encode("utf-8"))
        pix = QPixmap(size * 2, size * 2)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(p)
        p.end()
        pix.setDevicePixelRatio(2.0)
        return pix

    icon = QIcon()
    normal_pix = _render_pix(color)
    icon.addPixmap(normal_pix, QIcon.Mode.Normal, QIcon.State.Off)
    if active_color:
        act_pix = _render_pix(active_color)
        icon.addPixmap(act_pix, QIcon.Mode.Normal, QIcon.State.On)
        icon.addPixmap(act_pix, QIcon.Mode.Active, QIcon.State.On)
    _SVG_ICON_CACHE[key] = icon
    return icon

# Application Version & Remote Update Repository (GitHub Releases)
APP_VERSION = "1.0.0"
GITHUB_REPO = "alpyrdm/PDF_Studio"

# Application Base Directories and Asset Paths
if getattr(sys, 'frozen', False):
    APP_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
APP_ICON_PATH = os.path.join(APP_DIR, "app_icon.ico")
APP_LOGO_PATH = os.path.join(APP_DIR, "logo_transparent.png")

# Windows Taskbar AppUserModelID
APP_USER_MODEL_ID = "PDFStudyo.DesktopApp.Unique.v1"
if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except Exception:
        pass

def set_windows_taskbar_icon(hwnd, ico_path=APP_ICON_PATH):
    """Explicitly assigns the 32x32 and 16x16 native Win32 icons to the window handle for Windows Taskbar."""
    if sys.platform != "win32" or not os.path.exists(ico_path):
        return
    try:
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x00000010
        hicon_big = ctypes.windll.user32.LoadImageW(None, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
        hicon_small = ctypes.windll.user32.LoadImageW(None, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        WM_SETICON = 0x0080
        if hicon_big:
            ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
        if hicon_small:
            ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
    except Exception:
        pass


# --------------------------------------------------------------------------
# HIGH-DEFINITION LANCZOS3 + ACROBAT INK CONTRAST RENDERER & CMAP REPAIR
# --------------------------------------------------------------------------
_CRISP_INK_SINGLE_LUT = [
    255 if v >= 250 else int(((v / 250.0) ** 1.24) * 250.0 + 0.5)
    for v in range(256)
]
_CRISP_INK_RGB_LUT = _CRISP_INK_SINGLE_LUT * 3

# Night Mode LUT: comfortable dark charcoal (#1E1E1E) background, soft high-contrast text (#DCDCDC)
_DARK_SINGLE_LUT = [
    int(30 + ((255 - _CRISP_INK_SINGLE_LUT[v]) / 255.0) * 192)
    for v in range(256)
]
_DARK_RGB_LUT = _DARK_SINGLE_LUT * 3

# Sepia Mode LUT: warm e-reader parchment tone (reduces blue light strain)
_SEPIA_RGB_LUT = (
    [int(_CRISP_INK_SINGLE_LUT[v] * 0.97) for v in range(256)] +
    [int(_CRISP_INK_SINGLE_LUT[v] * 0.92) for v in range(256)] +
    [int(_CRISP_INK_SINGLE_LUT[v] * 0.82) for v in range(256)]
)


def render_crisp_pdf_qimage(page, target_phys_w, target_phys_h, reading_theme="normal"):
    """
    Renders a PDF page at 2x supersampling in MuPDF, downsamples with Lanczos3
    to exact 1:1 physical screen pixels (eliminating Qt scaling blur/aliasing),
    and applies ink-density / reading theme LUTs (normal, dark, sepia).
    """
    target_phys_w = max(16, int(round(target_phys_w)))
    target_phys_h = max(16, int(round(target_phys_h)))
    supersample = 2.0 if max(target_phys_w, target_phys_h) <= 2400 else 1.5
    sx = (target_phys_w * supersample) / max(1.0, page.rect.width)
    sy = (target_phys_h * supersample) / max(1.0, page.rect.height)
    pix = page.get_pixmap(matrix=fitz.Matrix(sx, sy), alpha=False)

    pil_im = PilImage.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if (pix.width, pix.height) != (target_phys_w, target_phys_h):
        pil_im = pil_im.resize((target_phys_w, target_phys_h), PilImage.Resampling.LANCZOS)

    if reading_theme == "dark":
        pil_im = pil_im.point(_DARK_RGB_LUT)
    elif reading_theme == "sepia":
        pil_im = pil_im.point(_SEPIA_RGB_LUT)
    else:
        pil_im = pil_im.point(_CRISP_INK_RGB_LUT)

    raw = pil_im.tobytes()
    stride = target_phys_w * 3
    return QImage(raw, target_phys_w, target_phys_h, stride, QImage.Format.Format_RGB888).copy()


# --------------------------------------------------------------------------
# PERSISTENT RECENT FILES & LAST-READ PAGE MEMORY
# --------------------------------------------------------------------------
class RecentFilesStore:
    STATE_FILE = os.path.join(os.path.expanduser("~"), ".pdf_studyo_state.json")
    MAX_RECENT = 12

    @classmethod
    def _load(cls):
        try:
            if os.path.exists(cls.STATE_FILE):
                with open(cls.STATE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
        except Exception:
            pass
        return {"recent": [], "last_pages": {}}

    @classmethod
    def _save(cls, data):
        try:
            with open(cls.STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    @classmethod
    def record_open(cls, fpath, total_pages=0, page_idx=None):
        abs_p = os.path.abspath(fpath)
        data = cls._load()
        recent = [r for r in data.get("recent", []) if os.path.abspath(r.get("path", "")) != abs_p]
        prev_page = data.get("last_pages", {}).get(abs_p, 0)
        cur_page = prev_page if page_idx is None else page_idx
        recent.insert(0, {
            "path": abs_p,
            "filename": os.path.basename(abs_p),
            "total_pages": total_pages,
            "last_page": cur_page,
            "timestamp": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
        })
        data["recent"] = recent[:cls.MAX_RECENT]
        data.setdefault("last_pages", {})[abs_p] = cur_page
        cls._save(data)

    @classmethod
    def update_page(cls, fpath, page_idx, total_pages=None):
        if not fpath:
            return
        abs_p = os.path.abspath(fpath)
        data = cls._load()
        data.setdefault("last_pages", {})[abs_p] = int(page_idx)
        for r in data.get("recent", []):
            if os.path.abspath(r.get("path", "")) == abs_p:
                r["last_page"] = int(page_idx)
                if total_pages is not None:
                    r["total_pages"] = int(total_pages)
                break
        cls._save(data)

    @classmethod
    def get_last_page(cls, fpath):
        abs_p = os.path.abspath(fpath)
        data = cls._load()
        return int(data.get("last_pages", {}).get(abs_p, 0))

    @classmethod
    def get_recent_files(cls):
        data = cls._load()
        return [r for r in data.get("recent", []) if os.path.exists(r.get("path", ""))]

    @classmethod
    def clear_recent(cls):
        data = cls._load()
        data["recent"] = []
        cls._save(data)


def detect_page_broken_cmap(raw_page_text):
    """Detects corrupted macOS Quartz ToUnicode CMaps where lowercase 'i' became '%', ';', '<', or '0'."""
    if not raw_page_text:
        return False, False
    has_pct_i = bool(re.search(r"[A-Za-z]%[A-Za-z]|%\.e\.", raw_page_text))
    has_semi_i = bool(re.search(r"[A-Za-z][;<0][a-z]", raw_page_text))
    return has_pct_i, has_semi_i


def repair_corrupted_pdf_text(txt, has_pct_i=None, has_semi_i=None):
    """Repairs broken ToUnicode 'i' -> '%', ';', '<', '0' substitutions without touching numbers or punctuation."""
    if not txt:
        return txt
    if has_pct_i is None or has_semi_i is None:
        auto_pct, auto_semi = detect_page_broken_cmap(txt)
        if has_pct_i is None:
            has_pct_i = auto_pct
        if has_semi_i is None:
            has_semi_i = auto_semi
    if has_pct_i and "%" in txt:
        txt = txt.replace("%.e.", "i.e.")
        txt = re.sub(r"(?<=[A-Za-z])%(?=[A-Za-z’'])", "i", txt)
        txt = re.sub(r"(?<![0-9\w])%(?=[A-Za-z])", "i", txt)
        txt = re.sub(r"(?<=[A-Za-z])%(?![0-9])", "i", txt)
    if has_semi_i:
        if ";" in txt:
            txt = re.sub(r"(?<=[A-Za-z]);(?=[A-Za-z])", "i", txt)
            txt = re.sub(r"(?<![0-9\w]);(?=[a-z])", "i", txt)
        if "<" in txt:
            txt = re.sub(r"(?<=[A-Za-z])<(?=[A-Za-z])", "i", txt)
        if "0" in txt:
            txt = re.sub(r"(?<=[A-Za-z])0(?=[a-z])", "i", txt)
    return txt


# Crisp 1px Pixel-Aligned Sidebar Toggle Icon
def create_sidebar_toggle_icon():
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    pen = QPen(QColor("#D0D0D0"), 1)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    painter.drawRect(2, 3, 15, 13)
    painter.drawLine(6, 3, 6, 15)

    painter.end()
    return QIcon(pixmap)


# --------------------------------------------------------------------------
# WINDOWS IMMERSIVE DARK TITLE BAR HELPER
# --------------------------------------------------------------------------
def apply_dark_title_bar(window):
    """Enables Windows 10/11 native dark title bar matching dark theme."""
    if sys.platform != "win32":
        return
    try:
        hwnd = int(window.winId())
        DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1 = 19
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20

        value = ctypes.c_int(1)
        res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value)
        )
        if res != 0:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1, ctypes.byref(value), ctypes.sizeof(value)
            )
    except Exception:
        pass


# --------------------------------------------------------------------------
# UNIFIED SLEEK DARK STYLESHEET (ADOBE / CHROME LEVEL UNIFIED TOP BAR)
# --------------------------------------------------------------------------
FLAT_DARK_STYLE = """
QMainWindow {
    background-color: #181818;
}
QWidget {
    background-color: #181818;
    color: #E2E2E2;
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    font-size: 12px;
    outline: none;
}

QCheckBox, QRadioButton {
    background-color: transparent;
    color: #E2E2E2;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #4A4A4A;
    background-color: #161616;
}
QCheckBox::indicator:hover {
    border-color: #D32F2F;
}
QCheckBox::indicator:checked {
    background-color: #D32F2F;
    border-color: #D32F2F;
}
QRadioButton::indicator {
    width: 15px;
    height: 15px;
    border-radius: 8px;
    border: 1px solid #4A4A4A;
    background-color: #161616;
}
QRadioButton::indicator:hover {
    border-color: #D32F2F;
}
QRadioButton::indicator:checked {
    background-color: #D32F2F;
    border: 3px solid #161616;
    outline: 1px solid #D32F2F;
}
QLabel {
    background-color: transparent;
    border: none;
    outline: none;
}
QStatusBar {
    background-color: #111111;
    color: #9A9A9A;
    border-top: 1px solid #242424;
    font-size: 11px;
}
QPushButton::menu-indicator {
    image: none;
    width: 0px;
}

/* Menu Bar */
QMenuBar {
    background-color: #111111;
    color: #CCCCCC;
    border-bottom: 1px solid #222222;
    padding: 1px 4px;
    font-size: 12px;
}
QMenuBar::item {
    background: transparent;
    padding: 3px 8px;
    border-radius: 3px;
}
QMenuBar::item:selected {
    background-color: #282828;
    color: #FFFFFF;
}
QMenu {
    background-color: #202020;
    color: #E2E2E2;
    border: 1px solid #333333;
    padding: 4px;
}
QMenu::item {
    padding: 5px 20px 5px 10px;
    border-radius: 3px;
}
QMenu::item:selected {
    background-color: #D32F2F;
    color: #FFFFFF;
}
QMenu::item:disabled {
    color: #666666;
}
QMenu::separator {
    height: 1px;
    background: #333333;
    margin: 4px 6px;
}

/* Top Tab Bar */
QFrame#topNavFrame {
    background-color: #141414;
    border-bottom: 1px solid #242424;
}
QPushButton#topTabBtn {
    background-color: transparent;
    color: #999999;
    border: none;
    padding: 7px 12px;
    font-weight: 600;
    font-size: 12px;
    border-bottom: 2px solid transparent;
    outline: none;
}
QPushButton#topTabBtn:hover {
    color: #FFFFFF;
    background-color: #1F1F1F;
}
QPushButton#topTabBtn:checked {
    color: #FFFFFF;
    border-bottom: 2px solid #D32F2F;
    font-weight: bold;
}

/* Unified Sleek Chrome / Adobe Style Document Tab Bar */
QFrame#compactToolbar {
    background-color: #141414;
    border-bottom: 1px solid #222222;
    padding: 4px 8px;
}
QTabBar#docTabBar {
    background-color: transparent;
    border: none;
    outline: none;
    qproperty-drawBase: 0;
}
QTabBar#docTabBar::tab {
    background-color: #1D1D1D;
    color: #9A9A9A;
    border: 1px solid #282828;
    border-radius: 6px;
    padding: 5px 8px 5px 12px;
    margin-right: 6px;
    font-size: 12px;
    min-width: 120px;
    max-width: 220px;
    height: 20px;
    outline: none;
}
QTabBar#docTabBar::tab:selected {
    background-color: #282828;
    color: #FFFFFF;
    border: 1px solid #3A3A3A;
    border-bottom: 2px solid #D32F2F;
    font-weight: 600;
}
QTabBar#docTabBar::tab:hover:!selected {
    background-color: #242424;
    color: #E0E0E0;
    border-color: #363636;
}

/* Manual Close Button Inside Document Tab */
QPushButton#tabCloseBtn {
    background-color: transparent;
    border: none;
    border-radius: 9px;
    color: #888888;
    font-size: 13px;
    font-weight: bold;
    padding: 0px 0px 1px 0px;
    margin: 0px;
    outline: none;
    min-width: 18px;
    max-width: 18px;
    min-height: 18px;
    max-height: 18px;
}
QPushButton#tabCloseBtn:hover {
    background-color: rgba(211, 47, 47, 0.35);
    color: #FFFFFF;
}

/* Sidebar */
QFrame#sidebar {
    background-color: #111111;
    border-right: 1px solid #222222;
}
QLabel#sidebarHeader {
    color: #7A7A7A;
    font-size: 10px;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 1px;
    padding-left: 6px;
    margin-top: 10px;
    margin-bottom: 4px;
}
QPushButton#sidebarNavBtn {
    background-color: transparent;
    color: #999999;
    border: none;
    border-radius: 4px;
    padding: 6px 10px;
    text-align: left;
    font-size: 12px;
    outline: none;
}
QPushButton#sidebarNavBtn:hover {
    background-color: #1F1F1F;
    color: #FFFFFF;
}
QPushButton#sidebarNavBtn:checked {
    background-color: #262626;
    color: #D32F2F;
    font-weight: bold;
}

/* Table Widget Dark Theme */
QTableWidget {
    background-color: #181818;
    gridline-color: #2E2E2E;
    color: #E2E2E2;
    border: 1px solid #2E2E2E;
    border-radius: 4px;
    outline: none;
}
QHeaderView::section {
    background-color: #222222;
    color: #FFFFFF;
    border: 1px solid #333333;
    padding: 6px 8px;
    font-weight: bold;
}
QTableWidget::item {
    padding: 4px;
    border-bottom: 1px solid #242424;
}
QTableWidget::item:selected {
    background-color: #D32F2F;
    color: #FFFFFF;
}

/* Seamless Card */
QFrame#cleanCard {
    background-color: #222222;
    border: 1px solid #2E2E2E;
    border-radius: 6px;
    outline: none;
}
QFrame#dashboardCard {
    background-color: #202020;
    border: 1px solid #2D2D2D;
    border-radius: 8px;
    outline: none;
}
QFrame#dashboardCard:hover {
    background-color: #272727;
    border-color: #484848;
}

/* Buttons */
QPushButton#primaryRedBtn, QPushButton#sleekPrimaryBtn {
    background-color: #D32F2F;
    color: #FFFFFF;
    border: none;
    padding: 4px 10px;
    border-radius: 3px;
    font-weight: 600;
    font-size: 12px;
    outline: none;
}
QPushButton#primaryRedBtn:hover, QPushButton#sleekPrimaryBtn:hover {
    background-color: #B71C1C;
}

QPushButton#primaryRedBtn:disabled, QPushButton#sleekPrimaryBtn:disabled {
    background-color: #333333;
    color: #666666;
}

QPushButton#sleekOpenBtn {
    background-color: #242424;
    color: #FFFFFF;
    border: 1px solid #333333;
    padding: 4px 12px;
    border-radius: 4px;
    font-weight: 600;
    font-size: 12px;
    outline: none;
}
QPushButton#sleekOpenBtn:hover {
    background-color: #D32F2F;
    border-color: #D32F2F;
}

QPushButton#neutralBtn {
    background-color: #222222;
    color: #E2E2E2;
    border: 1px solid #303030;
    padding: 4px 8px;
    border-radius: 3px;
    font-size: 12px;
    outline: none;
}
QPushButton#neutralBtn:hover {
    background-color: #2A2A2A;
    color: #FFFFFF;
}
QPushButton#neutralBtn:checked {
    background-color: #D32F2F;
    border-color: #D32F2F;
    color: #FFFFFF;
    font-weight: 600;
}
QPushButton#neutralBtn:disabled {
    background-color: #1B1B1B;
    color: #555555;
    border-color: #252525;
}
QPushButton#toolActiveBtn {
    background-color: #D32F2F;
    color: #FFFFFF;
    border: 1px solid #D32F2F;
    padding: 4px 8px;
    border-radius: 3px;
    font-weight: bold;
    font-size: 12px;
    outline: none;
}

/* Frameless Icon Button */
QPushButton#framelessIconBtn {
    background-color: transparent;
    border: none;
    border-radius: 3px;
    padding: 2px;
    outline: none;
}
QPushButton#framelessIconBtn:hover {
    background-color: #262626;
}

QPushButton#toolMenuBtn {
    background-color: #222222;
    color: #E2E2E2;
    border: 1px solid #303030;
    padding: 4px 10px;
    border-radius: 3px;
    font-weight: 600;
    font-size: 12px;
    outline: none;
}
QPushButton#toolMenuBtn:hover {
    background-color: #D32F2F;
    color: #FFFFFF;
    border-color: #D32F2F;
}

/* Progress Bar */
QProgressBar {
    background-color: #141414;
    border: 1px solid #2E2E2E;
    border-radius: 4px;
    text-align: center;
    color: #FFFFFF;
    font-weight: bold;
}
QProgressBar::chunk {
    background-color: #D32F2F;
    border-radius: 3px;
}

/* Scroll Area */
QScrollArea {
    background-color: #262626;
    border: none;
    outline: none;
}
QGraphicsView#editorCanvas {
    background-color: #3A3A3A;
    border: none;
    outline: none;
}

/* Modern Sleek Dark ScrollBar */
QScrollBar:vertical {
    background-color: #1E1E1E;
    width: 10px;
    margin: 0px 0px 0px 0px;
    border: none;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background-color: #484848;
    min-height: 28px;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar::handle:vertical:hover {
    background-color: #646464;
}
QScrollBar::handle:vertical:pressed {
    background-color: #848484;
}
QScrollBar::sub-line:vertical, QScrollBar::add-line:vertical {
    background: none;
    height: 0px;
    border: none;
}
QScrollBar::up-arrow:vertical, QScrollBar::down-arrow:vertical {
    background: none;
    width: 0px;
    height: 0px;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #1E1E1E;
    height: 10px;
    margin: 0px 0px 0px 0px;
    border: none;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background-color: #484848;
    min-width: 28px;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #646464;
}
QScrollBar::handle:horizontal:pressed {
    background-color: #848484;
}
QScrollBar::sub-line:horizontal, QScrollBar::add-line:horizontal {
    background: none;
    width: 0px;
    border: none;
}
QScrollBar::left-arrow:horizontal, QScrollBar::right-arrow:horizontal {
    background: none;
    width: 0px;
    height: 0px;
}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}
QScrollBar::corner {
    background: #181818;
    border: none;
}


/* Inputs & Combo Box */
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #141414;
    border: 1px solid #2E2E2E;
    border-radius: 4px;
    padding: 4px 8px;
    color: #F0F0F0;
    font-size: 12px;
    outline: none;
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #D32F2F;
}
QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::down-button {
    background-color: #242424;
    border-left: 1px solid #333333;
    width: 16px;
}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background-color: #333333;
}
QComboBox {
    background-color: #202020;
    border: 1px solid #333333;
    border-radius: 4px;
    padding: 2px 6px;
    color: #E2E2E2;
    font-size: 11px;
    min-height: 22px;
}
QComboBox:hover {
    border-color: #555555;
    background-color: #262626;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 18px;
    border-left: 1px solid #333333;
}
QComboBox QAbstractItemView {
    background-color: #202020;
    color: #E2E2E2;
    selection-background-color: #D32F2F;
    selection-color: #FFFFFF;
    border: 1px solid #333333;
    outline: none;
    padding: 2px;
}

"""


# --------------------------------------------------------------------------
# HOME DASHBOARD
# --------------------------------------------------------------------------
class HomeDashboardWidget(QWidget):
    tool_selected = pyqtSignal(int)
    file_open_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #181818; border: none; }")
        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #181818;")
        scroll.setWidget(content_widget)
        outer_layout.addWidget(scroll)

        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title_lbl = QLabel("Sizin İçin Önerilen Araçlar")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title_lbl)

        grid_layout = QGridLayout()
        grid_layout.setSpacing(14)

        tools = [
            (
                "PDF Birleştir",
                "Birden fazla PDF belgesini dilediğiniz sırada sıralayın ve tek belgede birleştirin.",
                2
            ),
            (
                "Sayfa Düzenle & Ayır",
                "Sayfaları sürükleyerek sıralayın, döndürün veya gereksiz sayfaları silin.",
                3
            ),
            (
                "Doldur ve İmzala",
                "Akıllı metin değiştirme, çizilebilir şeffaf imza, AcroForm doldurma ve çizim.",
                4
            ),
            (
                "OCR Metin Tanıma",
                "Taranmış/resim PDF'lerden Türkçe & İngilizce metin çıkarın ve aranabilir PDF üretin.",
                5
            ),
            (
                "PDF Dönüştürücü",
                "PDF belgelerini Word (.docx), Excel (.xlsx), Resim (.png) ve Metin'e dönüştürün.",
                6
            ),
            (
                "PDF Sıkıştırıcı",
                "PDF dosyalarınızı kayıpsız optimize edin veya yüksek oranda küçültün.",
                7
            ),
            (
                "Güvenlik & Gizlilik",
                "AES-256 şifreleme, şifre kaldırma, kalıcı sansür (TC/IBAN/Tel) ve meta veri temizleme.",
                8
            ),
            (
                "Belge Araçları",
                "Filigran & sayfa numarası, PDF bölme, resimlerden PDF, iki PDF karşılaştırma ve görsel ayıklama.",
                9
            )
        ]

        col = 0
        row = 0
        for name, desc, tab_idx in tools:
            card = QFrame()
            card.setObjectName("dashboardCard")
            card.setMinimumHeight(124)
            c_layout = QVBoxLayout(card)
            c_layout.setContentsMargins(16, 14, 16, 14)

            t_name = QLabel(name)
            t_name.setStyleSheet("font-size: 15px; font-weight: bold; color: #FFFFFF;")

            t_desc = QLabel(desc)
            t_desc.setWordWrap(True)
            t_desc.setStyleSheet("color: #999999; font-size: 12px; margin-top: 4px; margin-bottom: 12px;")

            btn = QPushButton("Şimdi Kullan")
            btn.setObjectName("neutralBtn")
            btn.setMinimumHeight(28)
            btn.clicked.connect(lambda _, idx=tab_idx: self.tool_selected.emit(idx))

            c_layout.addWidget(t_name)
            c_layout.addWidget(t_desc)
            c_layout.addStretch()
            c_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)

            grid_layout.addWidget(card, row, col)
            col += 1
            if col > 1:
                col = 0
                row += 1

        layout.addLayout(grid_layout)

        recent_header = QHBoxLayout()
        recent_title = QLabel("En Son Açılan Belgeler")
        recent_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF; margin-top: 12px;")
        recent_header.addWidget(recent_title)
        recent_header.addStretch()

        clear_recent_btn = QPushButton("Listeyi Temizle")
        clear_recent_btn.setObjectName("neutralBtn")
        clear_recent_btn.clicked.connect(self.clear_recent_list)
        recent_header.addWidget(clear_recent_btn)
        layout.addLayout(recent_header)

        self.recent_container = QWidget()
        self.recent_layout = QVBoxLayout(self.recent_container)
        self.recent_layout.setContentsMargins(0, 0, 0, 0)
        self.recent_layout.setSpacing(6)
        layout.addWidget(self.recent_container)
        layout.addStretch()

        self.refresh_recent_files()

    def clear_recent_list(self):
        RecentFilesStore.clear_recent()
        self.refresh_recent_files()

    def refresh_recent_files(self):
        while self.recent_layout.count():
            item = self.recent_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        recents = RecentFilesStore.get_recent_files()
        if not recents:
            empty_card = QFrame()
            empty_card.setObjectName("cleanCard")
            e_layout = QHBoxLayout(empty_card)
            e_layout.setContentsMargins(16, 14, 16, 14)
            e_lbl = QLabel("Henüz açılmış belge bulunmuyor. Bir PDF açtığınızda burada görünecek ve kaldığınız sayfa hatırlanacaktır.")
            e_lbl.setStyleSheet("color: #777777; font-size: 12px;")
            e_layout.addWidget(e_lbl)
            e_layout.addStretch()
            self.recent_layout.addWidget(empty_card)
            return

        for entry in recents[:6]:
            card = QFrame()
            card.setObjectName("cleanCard")
            row_l = QHBoxLayout(card)
            row_l.setContentsMargins(14, 10, 14, 10)
            row_l.setSpacing(12)

            info_l = QVBoxLayout()
            info_l.setSpacing(2)
            fname_lbl = QLabel(entry.get("filename", ""))
            fname_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #FFFFFF;")
            info_l.addWidget(fname_lbl)

            fpath = entry.get("path", "")
            last_p = entry.get("last_page", 0) + 1
            total_p = entry.get("total_pages", 0)
            page_txt = f"Kaldığınız yer: Sayfa {last_p} / {total_p}" if total_p > 0 else ""
            ts_txt = entry.get("timestamp", "")
            meta_lbl = QLabel(f"{page_txt}   •   {ts_txt}   •   {os.path.dirname(fpath)}")
            meta_lbl.setStyleSheet("color: #888888; font-size: 11px;")
            info_l.addWidget(meta_lbl)

            row_l.addLayout(info_l, stretch=1)

            open_btn = QPushButton("Devam Et" if last_p > 1 else "Aç")
            open_btn.setObjectName("neutralBtn")
            open_btn.clicked.connect(lambda _, p=fpath: self.file_open_requested.emit(p))
            row_l.addWidget(open_btn)

            self.recent_layout.addWidget(card)


# --------------------------------------------------------------------------
# OPEN PDF DOCUMENT DATA OBJECT FOR MULTI-TAB SUPPORT
# --------------------------------------------------------------------------
class OpenPdfDocument:
    def __init__(self, fpath, doc=None):
        self.fpath = fpath
        self.doc = doc if doc is not None else fitz.open(fpath)
        self.current_page_idx = 0
        self.zoom_mode = "fit_width"  # "fit_width", "fit_page", "actual_size", "manual"
        self.zoom_factor = 1.0        # 1.0 = 100% actual size
        self.filename = os.path.basename(fpath)


# --------------------------------------------------------------------------
# SMART REORDERABLE MULTI-TAB PDF DOCUMENT VIEWER (UNIFIED ADOBE/CHROME HEADER)
# --------------------------------------------------------------------------
class PdfViewerScrollArea(QScrollArea):
    zoom_step_signal = pyqtSignal(float)
    page_next = pyqtSignal()
    page_prev = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background-color: #262626; border: none; outline: none;")
        self.scroll_jump_enabled = False

    def wheelEvent(self, event: QWheelEvent):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoom_step_signal.emit(0.12)
            else:
                self.zoom_step_signal.emit(-0.12)
            event.accept()
        else:
            vsb = self.verticalScrollBar()
            old_val = vsb.value()
            super().wheelEvent(event)
            new_val = vsb.value()
            
            delta = event.angleDelta().y()
            if self.scroll_jump_enabled and old_val == new_val and delta != 0:
                if delta < 0 and vsb.value() == vsb.maximum():
                    self.page_next.emit()
                    event.accept()
                elif delta > 0 and vsb.value() == vsb.minimum():
                    self.page_prev.emit()
                    event.accept()

    def keyPressEvent(self, event: QKeyEvent):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.key() in [Qt.Key.Key_Plus, Qt.Key.Key_Equal]:
                self.zoom_step_signal.emit(0.12)
                event.accept()
                return
            elif event.key() in [Qt.Key.Key_Minus, Qt.Key.Key_Underscore]:
                self.zoom_step_signal.emit(-0.12)
                event.accept()
                return
        if event.key() in [Qt.Key.Key_PageDown, Qt.Key.Key_Right, Qt.Key.Key_Down]:
            self.page_next.emit()
            event.accept()
        elif event.key() in [Qt.Key.Key_PageUp, Qt.Key.Key_Left, Qt.Key.Key_Up]:
            self.page_prev.emit()
            event.accept()
        else:
            super().keyPressEvent(event)



class _AutoScrollAnchorWidget(QWidget):
    """Chrome/Acrobat-style circular middle-click auto-scroll anchor indicator."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(28, 28)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.hide()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(211, 47, 47, 220), 1.6))
        p.setBrush(QColor(24, 24, 24, 215))
        p.drawEllipse(2, 2, 24, 24)
        # Center dot
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 235))
        p.drawEllipse(12, 12, 4, 4)
        # Up & down arrows
        p.setPen(QPen(QColor(240, 240, 240, 230), 1.6))
        p.drawLine(14, 6, 11, 9)
        p.drawLine(14, 6, 17, 9)
        p.drawLine(14, 22, 11, 19)
        p.drawLine(14, 22, 17, 19)
        p.end()


class ViewerWheelFilter(QObject):
    def __init__(self, viewer_tab):
        super().__init__()
        self.viewer = viewer_tab
        self._autoscroll_active = False
        self._autoscroll_origin = None
        self._autoscroll_dragged = False
        self._autoscroll_anchor = None
        self._autoscroll_timer = QTimer(self)
        self._autoscroll_timer.setInterval(16)
        self._autoscroll_timer.timeout.connect(self._autoscroll_tick)

    def _is_in_viewer_scroll(self, obj):
        if not isinstance(obj, QWidget) or not hasattr(self.viewer, 'scroll_area'):
            return False
        sa = self.viewer.scroll_area
        return sa.isVisible() and (sa.isAncestorOf(obj) or obj is sa or obj is sa.viewport())

    def _start_autoscroll(self):
        sa = self.viewer.scroll_area
        vp = sa.viewport()
        self._autoscroll_active = True
        self._autoscroll_dragged = False
        self._autoscroll_origin = QCursor.pos()
        if self._autoscroll_anchor is None or self._autoscroll_anchor.parent() is not vp:
            self._autoscroll_anchor = _AutoScrollAnchorWidget(vp)
        local_pt = vp.mapFromGlobal(self._autoscroll_origin)
        self._autoscroll_anchor.move(local_pt.x() - 14, local_pt.y() - 14)
        self._autoscroll_anchor.show()
        self._autoscroll_anchor.raise_()
        QApplication.setOverrideCursor(Qt.CursorShape.SizeAllCursor)
        self._autoscroll_timer.start()

    def _stop_autoscroll(self):
        if not self._autoscroll_active:
            return
        self._autoscroll_active = False
        self._autoscroll_origin = None
        self._autoscroll_dragged = False
        self._autoscroll_timer.stop()
        if self._autoscroll_anchor is not None:
            self._autoscroll_anchor.hide()
        while QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()

    def _autoscroll_tick(self):
        if not self._autoscroll_active or self._autoscroll_origin is None:
            self._stop_autoscroll()
            return
        sa = getattr(self.viewer, 'scroll_area', None)
        if not sa or not sa.isVisible():
            self._stop_autoscroll()
            return
        cur = QCursor.pos()
        dx = cur.x() - self._autoscroll_origin.x()
        dy = cur.y() - self._autoscroll_origin.y()
        if abs(dx) > 10 or abs(dy) > 10:
            self._autoscroll_dragged = True

        def _speed(d):
            ad = abs(d)
            if ad < 8:
                return 0
            eff = ad - 8
            val = min(90.0, eff * 0.16 + (eff * eff) * 0.0018)
            return int(round(val)) if d > 0 else -int(round(val))

        sx = _speed(dx)
        sy = _speed(dy)
        if sy != 0:
            vsb = sa.verticalScrollBar()
            vsb.setValue(vsb.value() + sy)
        if sx != 0:
            hsb = sa.horizontalScrollBar()
            hsb.setValue(hsb.value() + sx)

    def eventFilter(self, obj, event):
        etype = event.type()
        if etype == QEvent.Type.Wheel:
            if self._autoscroll_active:
                self._stop_autoscroll()
            if self._is_in_viewer_scroll(obj):
                if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                    delta = event.angleDelta().y()
                    if delta != 0:
                        step = 1 if delta > 0 else -1
                        vp = self.viewer.scroll_area.viewport()
                        pos_in_vp = vp.mapFromGlobal(QCursor.pos())
                        self.viewer.zoom_around_cursor(step, pos_in_vp)
                    return True
        elif etype == QEvent.Type.MouseButtonPress:
            if self._autoscroll_active:
                self._stop_autoscroll()
                return True
            if event.button() == Qt.MouseButton.MiddleButton and self._is_in_viewer_scroll(obj):
                self._start_autoscroll()
                return True
        elif etype == QEvent.Type.MouseButtonRelease:
            if self._autoscroll_active and event.button() == Qt.MouseButton.MiddleButton:
                if self._autoscroll_dragged:
                    self._stop_autoscroll()
                return True
        elif etype == QEvent.Type.MouseMove:
            if self._autoscroll_active and self._autoscroll_origin is not None:
                cur = QCursor.pos()
                dx = cur.x() - self._autoscroll_origin.x()
                dy = cur.y() - self._autoscroll_origin.y()
                if abs(dx) > 10 or abs(dy) > 10:
                    self._autoscroll_dragged = True
                    desired = Qt.CursorShape.SizeVerCursor if abs(dy) >= abs(dx) * 1.5 else (
                        Qt.CursorShape.SizeHorCursor if abs(dx) >= abs(dy) * 1.5 else Qt.CursorShape.SizeAllCursor
                    )
                    if QApplication.overrideCursor() is None or QApplication.overrideCursor().shape() != desired:
                        QApplication.changeOverrideCursor(desired)
        elif etype == QEvent.Type.KeyPress:
            if self._autoscroll_active and event.key() == Qt.Key.Key_Escape:
                self._stop_autoscroll()
                return True
        elif etype == QEvent.Type.WindowDeactivate:
            if self._autoscroll_active:
                self._stop_autoscroll()
        return super().eventFilter(obj, event)


class SelectablePdfPageLabel(QLabel):
    """Interactive PDF page label supporting mouse-drag text selection, double-click word select, and Ctrl+C copy."""
    def __init__(self, page_idx, viewer, parent=None):
        super().__init__(parent)
        self.page_idx = page_idx
        self.viewer = viewer
        self.is_loaded = False
        self._selecting = False
        self._sel_start_pdf = None
        self._sel_end_pdf = None
        self.selected_rects_pdf = []
        self.selected_text = ""
        self._words_cache = None
        self._links_cache = None
        self._notes_cache = None
        self._hovered_link = None
        self._hovered_note = None
        self._press_pos_widget = None
        self._panning = False
        self._pan_start_global = None
        self._pan_start_scroll = (0, 0)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCursor(Qt.CursorShape.OpenHandCursor if getattr(self.viewer, "pan_mode", False) else Qt.CursorShape.IBeamCursor)
        self.setMouseTracking(True)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    def _get_page(self):
        curr = self.viewer.get_current_doc()
        if curr and curr.doc and 0 <= self.page_idx < len(curr.doc):
            return curr.doc[self.page_idx]
        return None

    def _get_words(self):
        if self._words_cache is None:
            page = self._get_page()
            if not page:
                return []
            try:
                raw_txt = page.get_text()
                has_pct, has_semi = detect_page_broken_cmap(raw_txt)
                words = []
                for w in page.get_text("words"):
                    txt = repair_corrupted_pdf_text(w[4], has_pct, has_semi)
                    words.append((w[0], w[1], w[2], w[3], txt, w[5], w[6]))
                self._words_cache = words
            except Exception:
                self._words_cache = []
        return self._words_cache

    def _get_links(self):
        if self._links_cache is None:
            page = self._get_page()
            if not page:
                return []
            links = []
            try:
                raw_links = page.get_links() or []
                for lk in raw_links:
                    r = lk.get("from")
                    if not r:
                        continue
                    qrect = QRectF(r.x0, r.y0, r.width, r.height)
                    kind = lk.get("kind")
                    uri = lk.get("uri")
                    if uri:
                        links.append({"rect": qrect, "kind": "uri", "uri": str(uri).strip()})
                    elif kind == fitz.LINK_GOTO and lk.get("page", -1) >= 0:
                        links.append({"rect": qrect, "kind": "goto", "page": int(lk["page"])})
                    elif kind == fitz.LINK_NAMED:
                        named = str(lk.get("name", "")).lower()
                        curr = self.viewer.get_current_doc()
                        total = len(curr.doc) if (curr and curr.doc) else 0
                        if named == "nextpage" and self.page_idx + 1 < total:
                            links.append({"rect": qrect, "kind": "goto", "page": self.page_idx + 1})
                        elif named == "prevpage" and self.page_idx > 0:
                            links.append({"rect": qrect, "kind": "goto", "page": self.page_idx - 1})
                        elif named == "firstpage":
                            links.append({"rect": qrect, "kind": "goto", "page": 0})
                        elif named == "lastpage" and total > 0:
                            links.append({"rect": qrect, "kind": "goto", "page": total - 1})

                # Also detect plain-text URLs not wrapped in PDF link annotations
                url_re = re.compile(r"^(?:https?://|www\.|mailto:)[^\s<>\"']+$", re.IGNORECASE)
                for w in self._get_words():
                    txt = w[4].strip("()[]{}<>,.;:\"'")
                    if url_re.match(txt):
                        wr = QRectF(w[0], w[1], w[2] - w[0], w[3] - w[1])
                        if any(existing["rect"].intersects(wr) for existing in links):
                            continue
                        full_uri = txt if (txt.lower().startswith(("http://", "https://", "mailto:"))) else f"https://{txt}"
                        links.append({"rect": wr, "kind": "uri", "uri": full_uri})
            except Exception:
                pass
            self._links_cache = links
        return self._links_cache

    def _link_at_pdf(self, pt):
        for lk in self._get_links():
            if lk["rect"].adjusted(-1.5, -1.5, 1.5, 1.5).contains(pt):
                return lk
        return None

    def _get_sticky_notes(self):
        if self._notes_cache is None:
            page = self._get_page()
            if not page:
                return []
            notes = []
            try:
                for annot in (page.annots(types=[fitz.PDF_ANNOT_TEXT]) or []):
                    r = annot.rect
                    info = annot.info or {}
                    notes.append({
                        "xref": annot.xref,
                        "rect": QRectF(r.x0, r.y0, max(18.0, r.width), max(18.0, r.height)),
                        "content": str(info.get("content", "") or ""),
                        "author": str(info.get("title", "") or "Not"),
                    })
            except Exception:
                pass
            self._notes_cache = notes
        return self._notes_cache

    def _note_at_pdf(self, pt):
        for n in self._get_sticky_notes():
            if n["rect"].adjusted(-4.0, -4.0, 4.0, 4.0).contains(pt):
                return n
        return None

    def _open_sticky_note_dialog(self, note=None, new_pt_pdf=None):
        page = self._get_page()
        if not page:
            return
        dlg = QDialog(self.window())
        dlg.setWindowTitle("Yapışkan Not" if note else "Yeni Yapışkan Not Ekle")
        dlg.setMinimumSize(380, 250)
        dlg.setStyleSheet(FLAT_DARK_STYLE)
        apply_dark_title_bar(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(10)

        hdr = QLabel(f"📌 {note['author']} (Sayfa {self.page_idx + 1})" if note else f"📌 Yeni Yapışkan Not (Sayfa {self.page_idx + 1})")
        hdr.setStyleSheet("font-size: 13px; font-weight: bold; color: #FFD54F;")
        lay.addWidget(hdr)

        txt_edit = QTextEdit()
        txt_edit.setPlaceholderText("Notunuzu buraya yazın...")
        if note:
            txt_edit.setPlainText(note["content"])
        lay.addWidget(txt_edit, stretch=1)

        btn_row = QHBoxLayout()
        deleted = {"flag": False}
        if note:
            btn_del = QPushButton("Notu Sil")
            btn_del.setObjectName("neutralBtn")
            def _do_del():
                deleted["flag"] = True
                dlg.accept()
            btn_del.clicked.connect(_do_del)
            btn_row.addWidget(btn_del)
        btn_row.addStretch()

        btn_cancel = QPushButton("İptal")
        btn_cancel.setObjectName("neutralBtn")
        btn_cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(btn_cancel)

        btn_save = QPushButton("Kaydet")
        btn_save.setObjectName("primaryRedBtn")
        btn_save.clicked.connect(dlg.accept)
        btn_row.addWidget(btn_save)
        lay.addLayout(btn_row)

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            if note:
                target_annot = None
                for a in (page.annots(types=[fitz.PDF_ANNOT_TEXT]) or []):
                    if a.xref == note["xref"]:
                        target_annot = a
                        break
                if target_annot is not None:
                    if deleted["flag"]:
                        page.delete_annot(target_annot)
                        self.viewer.status_callback("Yapışkan not silindi (Değişikliği kaydetmek için Farklı Kaydet / Ctrl+S).")
                    else:
                        new_content = txt_edit.toPlainText().strip()
                        target_annot.set_info(content=new_content)
                        target_annot.update()
                        self.viewer.status_callback("Yapışkan not güncellendi (Kaydetmek için Farklı Kaydet / Ctrl+S).")
            elif new_pt_pdf is not None:
                content = txt_edit.toPlainText().strip()
                if not content:
                    return
                annot = page.add_text_annot(fitz.Point(new_pt_pdf.x(), new_pt_pdf.y()), content, icon="Note")
                annot.set_info(title="PDF Stüdyosu", content=content)
                annot.update()
                self.viewer.status_callback("Yapışkan not eklendi (Kaydetmek için Farklı Kaydet / Ctrl+S).")
            self._notes_cache = None
            curr = self.viewer.get_current_doc()
            if curr:
                self.viewer.load_page_pixmap(self.page_idx, self, curr)
            self.update()
        except Exception as e:
            QMessageBox.critical(self.window(), "Not Hatası", f"Yapışkan not işlenemedi:\n{str(e)}")

    def _activate_link(self, link):
        if not link:
            return
        if link["kind"] == "uri":
            uri = link["uri"]
            qurl = QUrl(uri)
            scheme = qurl.scheme().lower()
            if scheme in ("http", "https", "mailto"):
                QDesktopServices.openUrl(qurl)
                if hasattr(self.viewer, "status_callback"):
                    self.viewer.status_callback(f"Bağlantı açıldı: {uri}")
        elif link["kind"] == "goto":
            target = link["page"]
            self.viewer.go_to_page(target, announce=False)
            if hasattr(self.viewer, "status_callback"):
                self.viewer.status_callback(f"Sayfa {target + 1}'e gidildi.")

    def _widget_to_pdf(self, pt):
        page = self._get_page()
        if not page or self.width() <= 0 or self.height() <= 0:
            return QPointF(0, 0)
        px = pt.x() * (page.rect.width / self.width())
        py = pt.y() * (page.rect.height / self.height())
        return QPointF(px, py)

    def clear_selection(self):
        if self.selected_rects_pdf or self.selected_text:
            self.selected_rects_pdf = []
            self.selected_text = ""
            self.update()

    def select_all_text(self):
        words = self._get_words()
        if not words:
            return
        self.selected_rects_pdf = [QRectF(w[0], w[1], w[2] - w[0], w[3] - w[1]) for w in words]
        lines = []
        cur_key = None
        cur_line = []
        for w in words:
            key = (w[5], w[6])
            if cur_key is not None and key != cur_key:
                lines.append(" ".join(cur_line))
                cur_line = []
            cur_key = key
            cur_line.append(w[4])
        if cur_line:
            lines.append(" ".join(cur_line))
        self.selected_text = "\n".join(lines)
        self.update()

    def _update_selection_from_points(self, p1, p2):
        words = self._get_words()
        if not words:
            return
        # Normalize reading order (top-to-bottom, left-to-right)
        if p1.y() > p2.y() + 6 or (abs(p1.y() - p2.y()) <= 6 and p1.x() > p2.x()):
            start_pt, end_pt = p2, p1
        else:
            start_pt, end_pt = p1, p2

        # Find nearest word indices to start_pt and end_pt
        def nearest_word_idx(pt):
            best_i = -1
            best_d = float("inf")
            for i, w in enumerate(words):
                x0, y0, x1, y1 = w[0], w[1], w[2], w[3]
                cx = max(x0, min(pt.x(), x1))
                cy = max(y0, min(pt.y(), y1))
                d = (pt.x() - cx) ** 2 + ((pt.y() - cy) * 2.5) ** 2
                if d < best_d:
                    best_d = d
                    best_i = i
            return best_i if best_d < 900 else -1

        i1 = nearest_word_idx(start_pt)
        i2 = nearest_word_idx(end_pt)
        if i1 < 0 or i2 < 0:
            # Fallback to bounding rectangle intersection
            sel_r = QRectF(p1, p2).normalized()
            chosen = [w for w in words if sel_r.intersects(QRectF(w[0], w[1], w[2] - w[0], w[3] - w[1]))]
        else:
            lo, hi = min(i1, i2), max(i1, i2)
            chosen = words[lo:hi + 1]

        self.selected_rects_pdf = [QRectF(w[0], w[1], w[2] - w[0], w[3] - w[1]) for w in chosen]
        lines = []
        cur_key = None
        cur_line = []
        for w in chosen:
            key = (w[5], w[6])
            if cur_key is not None and key != cur_key:
                lines.append(" ".join(cur_line))
                cur_line = []
            cur_key = key
            cur_line.append(w[4])
        if cur_line:
            lines.append(" ".join(cur_line))
        self.selected_text = "\n".join(lines)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and getattr(self.viewer, "pan_mode", False):
            self._panning = True
            self._pan_start_global = event.globalPosition()
            sa = self.viewer.scroll_area
            self._pan_start_scroll = (sa.horizontalScrollBar().value(), sa.verticalScrollBar().value())
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self.viewer.clear_all_selections()
            self._selecting = True
            self._press_pos_widget = event.position()
            self._sel_start_pdf = self._widget_to_pdf(event.position())
            self._sel_end_pdf = self._sel_start_pdf
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._panning and self._pan_start_global is not None:
            delta = event.globalPosition() - self._pan_start_global
            sa = self.viewer.scroll_area
            sa.horizontalScrollBar().setValue(int(self._pan_start_scroll[0] - delta.x()))
            sa.verticalScrollBar().setValue(int(self._pan_start_scroll[1] - delta.y()))
            event.accept()
            return
        if self._selecting and self._sel_start_pdf is not None:
            self._sel_end_pdf = self._widget_to_pdf(event.position())
            if (self._sel_end_pdf - self._sel_start_pdf).manhattanLength() > 3.0:
                self._update_selection_from_points(self._sel_start_pdf, self._sel_end_pdf)
            event.accept()
            return
        # Hover detection over sticky notes and clickable PDF links
        pt_pdf = self._widget_to_pdf(event.position())
        nt = self._note_at_pdf(pt_pdf)
        lk = None if nt else self._link_at_pdf(pt_pdf)
        if nt is not self._hovered_note or lk is not self._hovered_link:
            self._hovered_note = nt
            self._hovered_link = lk
            if nt:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
                preview = nt["content"][:180] + ("..." if len(nt["content"]) > 180 else "")
                self.setToolTip(f"📌 {nt['author']}: {preview}" if preview else "📌 Yapışkan Not (Açmak için tıklayın)")
            elif lk:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
                if lk["kind"] == "uri":
                    self.setToolTip(lk["uri"])
                else:
                    self.setToolTip(f"Sayfa {lk['page'] + 1}'e git")
            else:
                self.setCursor(Qt.CursorShape.OpenHandCursor if getattr(self.viewer, "pan_mode", False) else Qt.CursorShape.IBeamCursor)
                self.setToolTip("")
        elif not nt and not lk:
            desired = Qt.CursorShape.OpenHandCursor if getattr(self.viewer, "pan_mode", False) else Qt.CursorShape.IBeamCursor
            if self.cursor().shape() != desired:
                self.setCursor(desired)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hovered_link is not None or self._hovered_note is not None:
            self._hovered_link = None
            self._hovered_note = None
            self.setCursor(Qt.CursorShape.OpenHandCursor if getattr(self.viewer, "pan_mode", False) else Qt.CursorShape.IBeamCursor)
            self.setToolTip("")
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._panning and event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.LeftButton):
            self._panning = False
            self._pan_start_global = None
            self.setCursor(Qt.CursorShape.OpenHandCursor if getattr(self.viewer, "pan_mode", False) else Qt.CursorShape.IBeamCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and self._selecting:
            self._selecting = False
            drag_dist = 999.0
            if self._press_pos_widget is not None:
                drag_dist = (event.position() - self._press_pos_widget).manhattanLength()
            self._press_pos_widget = None
            if drag_dist < 5.0 and not self.selected_text:
                pt_pdf = self._widget_to_pdf(event.position())
                nt = self._note_at_pdf(pt_pdf)
                if nt:
                    self._open_sticky_note_dialog(note=nt)
                else:
                    lk = self._link_at_pdf(pt_pdf)
                    if lk:
                        self._activate_link(lk)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.viewer.clear_all_selections()
            pt = self._widget_to_pdf(event.position())
            for w in self._get_words():
                r = QRectF(w[0], w[1], w[2] - w[0], w[3] - w[1])
                if r.adjusted(-2, -2, 2, 2).contains(pt):
                    self.selected_rects_pdf = [r]
                    self.selected_text = w[4]
                    self.update()
                    break
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def _show_context_menu(self, pos):
        menu = QMenu(self.window())
        menu.setStyleSheet(
            "QMenu { background-color: #202020; color: #E2E2E2; border: 1px solid #3A3A3A; padding: 4px; }"
            "QMenu::item { padding: 6px 24px 6px 12px; border-radius: 3px; color: #E2E2E2; }"
            "QMenu::item:selected { background-color: #D32F2F; color: #FFFFFF; }"
            "QMenu::separator { height: 1px; background: #333333; margin: 4px 6px; }"
        )
        if self.selected_text:
            act_copy = QAction("Kopyala\tCtrl+C", self)
            act_copy.triggered.connect(self.viewer.copy_selected_text)
            menu.addAction(act_copy)
            menu.addSeparator()
        pt_pdf_ctx = self._widget_to_pdf(QPointF(pos))
        clicked_note = self._note_at_pdf(pt_pdf_ctx)
        if clicked_note:
            act_edit_note = QAction("📌 Yapışkan Notu Aç / Düzenle...", self)
            act_edit_note.triggered.connect(lambda: self._open_sticky_note_dialog(note=clicked_note))
            menu.addAction(act_edit_note)
            menu.addSeparator()
        else:
            act_add_note = QAction("📌 Buraya Yapışkan Not Ekle...", self)
            act_add_note.triggered.connect(lambda: self._open_sticky_note_dialog(new_pt_pdf=pt_pdf_ctx))
            menu.addAction(act_add_note)
            menu.addSeparator()

        clicked_link = self._link_at_pdf(pt_pdf_ctx)
        if clicked_link:
            if clicked_link["kind"] == "uri":
                act_open_link = QAction("Bağlantıyı Tarayıcıda Aç", self)
                act_open_link.triggered.connect(lambda: self._activate_link(clicked_link))
                menu.addAction(act_open_link)
                act_copy_link = QAction("Bağlantı Adresini Kopyala", self)
                act_copy_link.triggered.connect(lambda: QApplication.clipboard().setText(clicked_link["uri"]))
                menu.addAction(act_copy_link)
                menu.addSeparator()
            elif clicked_link["kind"] == "goto":
                act_goto = QAction(f"Sayfa {clicked_link['page'] + 1}'e Git", self)
                act_goto.triggered.connect(lambda: self._activate_link(clicked_link))
                menu.addAction(act_goto)
                menu.addSeparator()
        act_sel_all = QAction("Sayfadaki Tüm Metni Seç	Ctrl+A", self)
        act_sel_all.triggered.connect(lambda: self.viewer.select_all_page_text(self.page_idx))
        menu.addAction(act_sel_all)
        act_print = QAction("Yazdır...	Ctrl+P", self)
        act_print.triggered.connect(self.viewer.print_document)
        menu.addAction(act_print)
        menu.exec(self.mapToGlobal(pos))

    def paintEvent(self, event):
        super().paintEvent(event)
        page = self._get_page()
        if not page or page.rect.width <= 0 or page.rect.height <= 0:
            return
        search_matches = getattr(self.viewer, "search_results", [])
        active_search_idx = getattr(self.viewer, "current_search_idx", -1)
        has_search_here = any(p_i == self.page_idx for p_i, _ in search_matches)
        notes_here = self._get_sticky_notes()
        if not self.selected_rects_pdf and not has_search_here and not notes_here:
            return
        sx = self.width() / page.rect.width
        sy = self.height() / page.rect.height
        painter = QPainter(self)
        if has_search_here:
            for idx_m, (p_i, rect) in enumerate(search_matches):
                if p_i != self.page_idx:
                    continue
                qr = QRectF(rect.x0 * sx, rect.y0 * sy, rect.width * sx, rect.height * sy).adjusted(-1, -1, 1, 1)
                if idx_m == active_search_idx:
                    painter.setPen(QPen(QColor(230, 81, 0, 230), 1.5))
                    painter.setBrush(QColor(255, 152, 0, 145))
                else:
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QColor(255, 235, 59, 115))
                painter.drawRoundedRect(qr, 2.0, 2.0)
        if self.selected_rects_pdf:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 120, 215, 85))
            for r in self.selected_rects_pdf:
                painter.drawRect(QRectF(r.left() * sx, r.top() * sy, r.width() * sx, r.height() * sy))
        if notes_here:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            for n in notes_here:
                nr = n["rect"]
                bx = nr.left() * sx
                by = nr.top() * sy
                bw = max(20.0, min(26.0, nr.width() * sx))
                bh = max(20.0, min(26.0, nr.height() * sy))
                box = QRectF(bx, by, bw, bh)
                painter.setPen(QPen(QColor(180, 120, 0, 235), 1.4))
                painter.setBrush(QColor(255, 213, 79, 235))
                painter.drawRoundedRect(box, 4.0, 4.0)
                painter.setPen(QPen(QColor(95, 65, 0, 210), 1.3))
                painter.drawLine(QPointF(bx + 4.5, by + bh * 0.36), QPointF(bx + bw - 4.5, by + bh * 0.36))
                painter.drawLine(QPointF(bx + 4.5, by + bh * 0.56), QPointF(bx + bw - 4.5, by + bh * 0.56))
                painter.drawLine(QPointF(bx + 4.5, by + bh * 0.76), QPointF(bx + bw - 7.5, by + bh * 0.76))
        painter.end()

class PdfDocumentViewerTab(QWidget):
    action_triggered = pyqtSignal(str, str)
    toggle_sidebar_signal = pyqtSignal()
    search_updated = pyqtSignal(int, int)
    recent_files_changed = pyqtSignal()

    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.documents = []  # List of OpenPdfDocument
        self.active_doc_idx = -1
        self.search_term = ""
        self.search_results = []
        self.current_search_idx = -1
        self.reading_theme = "normal"  # "normal", "dark", "sepia"
        self._thumb_load_idx = 0
        self._thumb_timer = QTimer(self)
        self._thumb_timer.setInterval(15)
        self._thumb_timer.timeout.connect(self._load_next_thumb_batch)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 2-Row Modern Header (Row 1: Tabs, Row 2: Controls — never overflows at 1100px or half-screen)
        header_wrap = QFrame()
        header_wrap.setObjectName("compactToolbar")
        header_vbox = QVBoxLayout(header_wrap)
        header_vbox.setContentsMargins(0, 0, 0, 0)
        header_vbox.setSpacing(0)

        # Row 1: Sidebar Toggle + Open + Full-Width Document Tabs
        tab_row_frame = QFrame()
        tab_row_frame.setObjectName("tabRowFrame")
        tab_row_frame.setStyleSheet("QFrame#tabRowFrame { background-color: #141414; border-bottom: 1px solid #242424; }")
        tab_row = QHBoxLayout(tab_row_frame)
        tab_row.setContentsMargins(8, 5, 8, 5)
        tab_row.setSpacing(6)

        toggle_sidebar_btn = QPushButton()
        toggle_sidebar_btn.setObjectName("framelessIconBtn")
        toggle_sidebar_btn.setIcon(create_sidebar_toggle_icon())
        toggle_sidebar_btn.setIconSize(QSize(18, 18))
        toggle_sidebar_btn.setFixedSize(26, 26)
        toggle_sidebar_btn.setToolTip("Kenar Çubuğunu Gizle / Göster (Ctrl+B)")
        toggle_sidebar_btn.clicked.connect(self.toggle_sidebar_signal.emit)
        tab_row.addWidget(toggle_sidebar_btn)

        open_btn = QPushButton(" Aç")
        open_btn.setObjectName("sleekOpenBtn")
        open_btn.setIcon(make_svg_icon("folder", "#FFFFFF", size=14))
        open_btn.setIconSize(QSize(14, 14))
        open_btn.setToolTip("PDF Dosyası Aç (Ctrl+O)")
        open_btn.clicked.connect(self.open_pdf)
        tab_row.addWidget(open_btn)

        # Reorderable Movable Multi-Document Tab Bar
        self.doc_tab_bar = QTabBar()
        self.doc_tab_bar.setObjectName("docTabBar")
        self.doc_tab_bar.setTabsClosable(False)   # We manage close buttons manually
        self.doc_tab_bar.setDrawBase(False)       # Removes the bottom line artifact
        self.doc_tab_bar.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.doc_tab_bar.setMovable(True)
        self.doc_tab_bar.setElideMode(Qt.TextElideMode.ElideRight)
        self.doc_tab_bar.setExpanding(False)
        self.doc_tab_bar.currentChanged.connect(self.switch_doc_tab)
        self.doc_tab_bar.tabMoved.connect(self.reorder_doc_tabs)
        self.doc_tab_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        tab_row.addSpacing(4)
        tab_row.addWidget(self.doc_tab_bar, stretch=1)
        header_vbox.addWidget(tab_row_frame)

        # Row 2: Panel, Page Navigation, Zoom, Hand Tool, View Menu, Print & Save As
        ctrl_row_frame = QFrame()
        ctrl_row_frame.setObjectName("ctrlRowFrame")
        ctrl_row_frame.setStyleSheet("QFrame#ctrlRowFrame { background-color: #1A1A1A; border-bottom: 1px solid #262626; }")
        tb_layout = QHBoxLayout(ctrl_row_frame)
        tb_layout.setContentsMargins(8, 4, 8, 4)
        tb_layout.setSpacing(6)

        self.nav_panel_btn = QPushButton(" Panel")
        self.nav_panel_btn.setObjectName("neutralBtn")
        self.nav_panel_btn.setIcon(make_svg_icon("panel", "#D4D4D4", "#FFFFFF", size=14))
        self.nav_panel_btn.setIconSize(QSize(14, 14))
        self.nav_panel_btn.setCheckable(True)
        self.nav_panel_btn.setToolTip("İçindekiler ve Sayfa Önizleme Panelini Aç / Kapat (F4)")
        self.nav_panel_btn.clicked.connect(self.toggle_nav_drawer)
        tb_layout.addWidget(self.nav_panel_btn)

        tb_layout.addStretch()

        # Navigation & Zoom Controls
        prev_btn = QPushButton()
        prev_btn.setObjectName("neutralBtn")
        prev_btn.setIcon(make_svg_icon("chev-left", "#E0E0E0", size=14))
        prev_btn.setIconSize(QSize(14, 14))
        prev_btn.setFixedWidth(28)
        prev_btn.setToolTip("Önceki Sayfa")
        prev_btn.clicked.connect(self.prev_page)
        tb_layout.addWidget(prev_btn)

        self.page_lbl = QLabel("0 / 0")
        self.page_lbl.setStyleSheet("font-weight: bold; color: #E2E2E2; font-size: 11px; min-width: 44px;")
        self.page_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tb_layout.addWidget(self.page_lbl)

        next_btn = QPushButton()
        next_btn.setObjectName("neutralBtn")
        next_btn.setIcon(make_svg_icon("chev-right", "#E0E0E0", size=14))
        next_btn.setIconSize(QSize(14, 14))
        next_btn.setFixedWidth(28)
        next_btn.setToolTip("Sonraki Sayfa")
        next_btn.clicked.connect(self.next_page)
        tb_layout.addWidget(next_btn)

        tb_layout.addSpacing(8)

        zoom_out_btn = QPushButton()
        zoom_out_btn.setObjectName("neutralBtn")
        zoom_out_btn.setIcon(make_svg_icon("minus", "#E0E0E0", size=13))
        zoom_out_btn.setIconSize(QSize(13, 13))
        zoom_out_btn.setFixedWidth(28)
        zoom_out_btn.setToolTip("Uzaklaştır (Ctrl + -)")
        zoom_out_btn.clicked.connect(self.zoom_out)
        tb_layout.addWidget(zoom_out_btn)

        self.zoom_combo = QComboBox()
        self.zoom_combo.setEditable(True)
        self.zoom_combo.setFixedWidth(158)
        self.zoom_combo.addItems([
            "↔ Genişliğe Sığdır",
            "↕ Sayfayı Sığdır",
            "%25",
            "%50",
            "%75",
            "%100 (Gerçek Boyut)",
            "%125",
            "%150",
            "%200",
            "%300",
            "%400",
            "%500"
        ])
        self.zoom_combo.setToolTip("Yakınlaştırma Oranı (Ctrl+Tekerlek veya istediğiniz yüzdeyi yazın)")
        self.zoom_combo.activated.connect(self.on_zoom_combo_activated)
        self.zoom_combo.lineEdit().returnPressed.connect(self.on_zoom_custom_entered)
        tb_layout.addWidget(self.zoom_combo)

        zoom_in_btn = QPushButton()
        zoom_in_btn.setObjectName("neutralBtn")
        zoom_in_btn.setIcon(make_svg_icon("plus", "#E0E0E0", size=13))
        zoom_in_btn.setIconSize(QSize(13, 13))
        zoom_in_btn.setFixedWidth(28)
        zoom_in_btn.setToolTip("Yakınlaştır (Ctrl + +)")
        zoom_in_btn.clicked.connect(self.zoom_in)
        tb_layout.addWidget(zoom_in_btn)

        self.pan_mode = False
        self.pan_btn = QPushButton(" El")
        self.pan_btn.setObjectName("neutralBtn")
        self.pan_btn.setIcon(make_svg_icon("hand", "#D4D4D4", "#FFFFFF", size=14))
        self.pan_btn.setIconSize(QSize(14, 14))
        self.pan_btn.setCheckable(True)
        self.pan_btn.setToolTip("El Aracı (Sol tıkla sayfayı sürükle) — Orta tuş: Otomatik Kaydırma")
        self.pan_btn.toggled.connect(self.toggle_pan_mode)
        tb_layout.addWidget(self.pan_btn)

        view_btn = QPushButton(" Görünüm ▾")
        view_btn.setObjectName("neutralBtn")
        view_btn.setIcon(make_svg_icon("eye", "#D4D4D4", size=14))
        view_btn.setIconSize(QSize(14, 14))
        
        view_menu = QMenu(self)
        
        self.view_mode_group = QActionGroup(self)
        self.view_mode_group.setExclusive(True)
        
        self.act_continuous = QAction("Sürekli Kaydırma", self)
        self.act_continuous.setCheckable(True)
        self.act_continuous.setChecked(True)
        self.act_continuous.triggered.connect(self.set_continuous_mode)
        self.view_mode_group.addAction(self.act_continuous)
        view_menu.addAction(self.act_continuous)
        
        self.act_single_page = QAction("Tek Sayfa Görünümü", self)
        self.act_single_page.setCheckable(True)
        self.act_single_page.triggered.connect(self.set_single_page_mode)
        self.view_mode_group.addAction(self.act_single_page)
        view_menu.addAction(self.act_single_page)

        self.act_two_page = QAction("📖 Yan Yana İki Sayfa (Kitap)", self)
        self.act_two_page.setCheckable(True)
        self.act_two_page.triggered.connect(self.set_two_page_mode)
        self.view_mode_group.addAction(self.act_two_page)
        view_menu.addAction(self.act_two_page)
        
        view_menu.addSeparator()
        
        act_actual_size = QAction("🔍 Gerçek Boyut (%100)	Ctrl+1", self)
        act_actual_size.triggered.connect(self.reset_to_actual_size)
        view_menu.addAction(act_actual_size)

        act_fit_width = QAction("↔ Genişliğe Sığdır	Ctrl+2", self)
        act_fit_width.triggered.connect(self.reset_to_fit_width)
        view_menu.addAction(act_fit_width)
        
        act_fit_page = QAction("↕ Tüm Sayfayı Sığdır	Ctrl+0", self)
        act_fit_page.triggered.connect(self.reset_to_fit_page)
        view_menu.addAction(act_fit_page)

        view_menu.addSeparator()

        act_rotate_cw = QAction("↷ Saat Yönünde Döndür	Ctrl+R", self)
        act_rotate_cw.triggered.connect(self.rotate_clockwise)
        view_menu.addAction(act_rotate_cw)

        act_rotate_ccw = QAction("↶ Saat Yönünün Tersine Döndür	Ctrl+Shift+R", self)
        act_rotate_ccw.triggered.connect(self.rotate_counter_clockwise)
        view_menu.addAction(act_rotate_ccw)
        
        view_menu.addSeparator()
        
        self.act_scroll_jump = QAction("Sayfa Sonunda Diğerine Atla", self)
        self.act_scroll_jump.setCheckable(True)
        self.act_scroll_jump.setChecked(False)
        self.act_scroll_jump.setEnabled(False)
        self.act_scroll_jump.toggled.connect(self.toggle_scroll_jump)
        view_menu.addAction(self.act_scroll_jump)

        view_menu.addSeparator()

        theme_menu = view_menu.addMenu("Okuma Teması")
        self.theme_group = QActionGroup(self)
        self.theme_group.setExclusive(True)

        self.act_theme_normal = QAction("☀ Normal (Açık)", self)
        self.act_theme_normal.setCheckable(True)
        self.act_theme_normal.setChecked(True)
        self.act_theme_normal.triggered.connect(lambda: self.set_reading_theme("normal"))
        self.theme_group.addAction(self.act_theme_normal)
        theme_menu.addAction(self.act_theme_normal)

        self.act_theme_dark = QAction("🌙 Gece Modu (Karanlık)	Ctrl+Shift+D", self)
        self.act_theme_dark.setCheckable(True)
        self.act_theme_dark.triggered.connect(lambda: self.set_reading_theme("dark"))
        self.theme_group.addAction(self.act_theme_dark)
        theme_menu.addAction(self.act_theme_dark)

        self.act_theme_sepia = QAction("📜 Sepya (Göz Koruma)	Ctrl+Shift+E", self)
        self.act_theme_sepia.setCheckable(True)
        self.act_theme_sepia.triggered.connect(lambda: self.set_reading_theme("sepia"))
        self.theme_group.addAction(self.act_theme_sepia)
        theme_menu.addAction(self.act_theme_sepia)

        view_btn.setMenu(view_menu)
        tb_layout.addWidget(view_btn)

        tb_layout.addStretch()

        print_btn = QPushButton(" Yazdır")
        print_btn.setObjectName("neutralBtn")
        print_btn.setIcon(make_svg_icon("printer", "#D4D4D4", size=14))
        print_btn.setIconSize(QSize(14, 14))
        print_btn.setToolTip("Belgeyi Yazdır (Ctrl+P)")
        print_btn.clicked.connect(self.print_document)
        tb_layout.addWidget(print_btn)

        save_btn = QPushButton(" Farklı Kaydet")
        save_btn.setObjectName("neutralBtn")
        save_btn.setIcon(make_svg_icon("save", "#D4D4D4", size=14))
        save_btn.setIconSize(QSize(14, 14))
        save_btn.setToolTip("Farklı Kaydet (Ctrl+S)")
        save_btn.clicked.connect(self.save_as)
        tb_layout.addWidget(save_btn)

        header_vbox.addWidget(ctrl_row_frame)
        layout.addWidget(header_wrap)

        self.scroll_area = PdfViewerScrollArea(self)
        self.scroll_area.zoom_step_signal.connect(self.adjust_zoom)
        self.scroll_area.page_next.connect(self.next_page)
        self.scroll_area.page_prev.connect(lambda: self.prev_page(to_bottom=True))

        self.wheel_filter = ViewerWheelFilter(self)
        QApplication.instance().installEventFilter(self.wheel_filter)

        # Continuous Scrolling Container
        self.pages_container = QWidget()
        self.pages_container.setStyleSheet("background-color: transparent;")
        
        self.pages_layout = QGridLayout(self.pages_container)
        self.pages_layout.setContentsMargins(0, 0, 0, 0)
        self.pages_layout.setHorizontalSpacing(18)
        self.pages_layout.setVerticalSpacing(20)
        self.pages_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        
        self.page_widgets = [] # List of tuples: (frame, label)
        self.continuous_mode = True
        self.two_page_mode = False

        # Clean Dark Empty State Widget (Frameless - No Dotted Focus Outlines)
        self.empty_state_card = QFrame()
        self.empty_state_card.setStyleSheet("background-color: #222222; border: 1px solid #2E2E2E; border-radius: 8px; outline: none;")
        e_card_layout = QVBoxLayout(self.empty_state_card)
        e_card_layout.setContentsMargins(36, 36, 36, 36)
        e_card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_icon_lbl = QLabel("📄")
        empty_icon_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        empty_icon_lbl.setStyleSheet("font-size: 42px; color: #555555; border: none; outline: none;")
        
        e_title_lbl = QLabel("Açık Belge Bulunmuyor")
        e_title_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        e_title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #CCCCCC; margin-top: 10px; border: none; outline: none;")
        
        e_sub_lbl = QLabel("Yukarıdaki 'Aç' butonuna tıklayarak veya bir PDF dosyasını buraya sürükleyerek görüntüleyebilirsiniz.")
        e_sub_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        e_sub_lbl.setStyleSheet("color: #777777; font-size: 12px; margin-top: 6px; border: none; outline: none;")

        e_card_layout.addWidget(empty_icon_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        e_card_layout.addWidget(e_title_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        e_card_layout.addWidget(e_sub_lbl, alignment=Qt.AlignmentFlag.AlignCenter)

        center_widget = QWidget()
        center_widget.setStyleSheet("background-color: #262626; outline: none;")
        c_layout = QVBoxLayout(center_widget)
        c_layout.setContentsMargins(20, 20, 20, 20)
        c_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(self.pages_container)
        c_layout.addWidget(self.empty_state_card)

        self.pages_container.hide()

        self.scroll_area.setWidget(center_widget)

        # Collapsible Left Navigation Drawer (İçindekiler / Sayfalar)
        self.nav_drawer = QTabWidget()
        self.nav_drawer.setFixedWidth(220)
        self.nav_drawer.setStyleSheet(
            "QTabWidget::pane { background-color: #161616; border-right: 1px solid #2A2A2A; }"
            "QTabBar::tab { background-color: #1C1C1C; color: #999999; padding: 6px 12px; border: none; font-size: 11px; }"
            "QTabBar::tab:selected { background-color: #262626; color: #FFFFFF; font-weight: bold; border-bottom: 2px solid #D32F2F; }"
        )

        # Tab 1: Bookmarks (İçindekiler)
        self.toc_tree = QTreeWidget()
        self.toc_tree.setHeaderHidden(True)
        self.toc_tree.setStyleSheet(
            "QTreeWidget { background-color: #161616; color: #DDDDDD; border: none; font-size: 12px; padding: 4px; }"
            "QTreeWidget::item { padding: 4px 2px; }"
            "QTreeWidget::item:selected { background-color: #D32F2F; color: #FFFFFF; border-radius: 3px; }"
            "QTreeWidget::item:hover { background-color: #242424; }"
        )
        self.toc_tree.itemClicked.connect(self._on_toc_item_clicked)
        self.nav_drawer.addTab(self.toc_tree, "İçindekiler")

        # Tab 2: Page Thumbnails (Sayfalar)
        self.thumb_list = QListWidget()
        self.thumb_list.setViewMode(QListWidget.ViewMode.IconMode)
        self.thumb_list.setIconSize(QSize(130, 175))
        self.thumb_list.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.thumb_list.setMovement(QListWidget.Movement.Static)
        self.thumb_list.setSpacing(10)
        self.thumb_list.setStyleSheet(
            "QListWidget { background-color: #161616; color: #CCCCCC; border: none; padding: 6px; }"
            "QListWidget::item { padding: 4px; border-radius: 4px; }"
            "QListWidget::item:selected { background-color: #D32F2F; color: #FFFFFF; }"
            "QListWidget::item:hover { background-color: #252525; }"
        )
        self.thumb_list.itemClicked.connect(self._on_thumb_item_clicked)
        self.nav_drawer.addTab(self.thumb_list, "Sayfalar")

        self.nav_drawer.hide()

        self.viewer_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.viewer_splitter.setHandleWidth(2)
        self.viewer_splitter.setStyleSheet("QSplitter::handle { background-color: #2A2A2A; }")
        self.viewer_splitter.addWidget(self.nav_drawer)
        self.viewer_splitter.addWidget(self.scroll_area)
        self.viewer_splitter.setStretchFactor(0, 0)
        self.viewer_splitter.setStretchFactor(1, 1)
        layout.addWidget(self.viewer_splitter, stretch=1)
        
        # Connect scrollbar for lazy loading
        self.scroll_area.verticalScrollBar().valueChanged.connect(self.check_visibility)

    def reorder_doc_tabs(self, from_idx, to_idx):
        if 0 <= from_idx < len(self.documents) and 0 <= to_idx < len(self.documents):
            doc = self.documents.pop(from_idx)
            self.documents.insert(to_idx, doc)
            self.active_doc_idx = to_idx

    def get_current_doc(self) -> OpenPdfDocument:
        if 0 <= self.active_doc_idx < len(self.documents):
            return self.documents[self.active_doc_idx]
        return None

    def open_pdf(self):
        fpaths, _ = QFileDialog.getOpenFileNames(
            self, "PDF Dosyalarını Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if fpaths:
            for fpath in fpaths:
                self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if not os.path.exists(fpath):
            return

        # Check if already open
        for idx, open_doc in enumerate(self.documents):
            if os.path.abspath(open_doc.fpath) == os.path.abspath(fpath):
                self.doc_tab_bar.setCurrentIndex(idx)
                self.active_doc_idx = idx
                self.init_page_widgets()
                return

        try:
            raw_doc = fitz.open(fpath)
            if raw_doc.needs_pass:
                authenticated = False
                while not authenticated:
                    pwd, ok = QInputDialog.getText(
                        self,
                        "Şifreli PDF",
                        f"'{os.path.basename(fpath)}' parola korumalıdır.\nLütfen şifreyi girin:",
                        QLineEdit.EchoMode.Password
                    )
                    if not ok:
                        raw_doc.close()
                        return
                    if raw_doc.authenticate(pwd):
                        authenticated = True
                    else:
                        QMessageBox.warning(self, "Hatalı Şifre", "Girilen şifre yanlış. Lütfen tekrar deneyin.")
            doc_obj = OpenPdfDocument(fpath, doc=raw_doc)
            saved_pg = RecentFilesStore.get_last_page(fpath)
            if 0 <= saved_pg < len(doc_obj.doc):
                doc_obj.current_page_idx = saved_pg
            RecentFilesStore.record_open(fpath, total_pages=len(doc_obj.doc), page_idx=doc_obj.current_page_idx)
            self.recent_files_changed.emit()
            self.documents.append(doc_obj)
            tab_idx = len(self.documents) - 1

            self.doc_tab_bar.blockSignals(True)
            self.doc_tab_bar.addTab(doc_obj.filename)

            # Explicitly clear left-side button slot so Qt reserves NO left margin
            # (left margin reservation is the root cause of the "C" being clipped)
            self.doc_tab_bar.setTabButton(tab_idx, QTabBar.ButtonPosition.LeftSide, None)

            # Close button wrapped with right inset so × sits cleanly inside the rounded tab border
            close_wrap = QWidget()
            close_wrap.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            close_wrap.setStyleSheet("background: transparent;")
            cw_lay = QHBoxLayout(close_wrap)
            cw_lay.setContentsMargins(0, 0, 10, 0)
            cw_lay.setSpacing(0)

            close_btn = QPushButton("×")
            close_btn.setObjectName("tabCloseBtn")
            close_btn.setFixedSize(18, 18)
            close_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            cw_lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignVCenter)

            def make_close(wrap):
                def do_close():
                    for i in range(self.doc_tab_bar.count()):
                        if self.doc_tab_bar.tabButton(i, QTabBar.ButtonPosition.RightSide) is wrap:
                            self.close_doc_tab(i)
                            break
                return do_close

            close_btn.clicked.connect(make_close(close_wrap))
            self.doc_tab_bar.setTabButton(tab_idx, QTabBar.ButtonPosition.RightSide, close_wrap)

            self.doc_tab_bar.setCurrentIndex(tab_idx)
            self.doc_tab_bar.blockSignals(False)

            self.active_doc_idx = tab_idx
            QTimer.singleShot(20, self.init_page_widgets)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF açılamadı: {fpath}\n{str(e)}")

    def switch_doc_tab(self, index):
        if 0 <= index < len(self.documents):
            self.active_doc_idx = index
            QTimer.singleShot(20, self.init_page_widgets)

    def close_doc_tab(self, index):
        if 0 <= index < len(self.documents):
            closed_doc = self.documents.pop(index)
            RecentFilesStore.update_page(closed_doc.fpath, closed_doc.current_page_idx, len(closed_doc.doc))
            self.recent_files_changed.emit()
            try:
                closed_doc.doc.close()
            except Exception:
                pass
            
            self.doc_tab_bar.blockSignals(True)
            self.doc_tab_bar.removeTab(index)
            self.doc_tab_bar.blockSignals(False)

            if len(self.documents) == 0:
                self.active_doc_idx = -1
                self._thumb_timer.stop()
                self.toc_tree.clear()
                self.thumb_list.clear()
                self.search_results.clear()
                self.current_search_idx = -1
                self.search_updated.emit(0, 0)
                self.clear_pages()
                self.pages_container.hide()
                self.empty_state_card.show()
                self.page_lbl.setText("0 / 0")
                if hasattr(self, 'zoom_combo'):
                    self.zoom_combo.setEditText("%100")
            else:
                new_idx = min(index, len(self.documents) - 1)
                self.doc_tab_bar.blockSignals(True)
                self.doc_tab_bar.setCurrentIndex(new_idx)
                self.doc_tab_bar.blockSignals(False)
                self.active_doc_idx = new_idx
                self.init_page_widgets()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        curr = self.get_current_doc()
        if curr and curr.zoom_mode in ("fit_width", "fit_page"):
            QTimer.singleShot(20, self.render_current_page)

    def reset_to_fit_width(self):
        curr = self.get_current_doc()
        if curr:
            curr.zoom_mode = "fit_width"
            self.render_current_page()

    def reset_to_fit_page(self):
        curr = self.get_current_doc()
        if curr and curr.doc:
            curr.zoom_mode = "fit_page"
            self.render_current_page()

    def reset_to_actual_size(self):
        curr = self.get_current_doc()
        if curr:
            curr.zoom_mode = "actual_size"
            curr.zoom_factor = 1.0
            self.render_current_page()

    def zoom_in(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        curr.zoom_mode = "manual"
        presets = [0.25, 0.33, 0.50, 0.67, 0.75, 0.90, 1.0, 1.10, 1.25, 1.50, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0]
        chosen = None
        for p in presets:
            if p > curr.zoom_factor + 0.03:
                chosen = p
                break
        if chosen is None:
            chosen = min(6.0, round(curr.zoom_factor * 1.25, 2))
        curr.zoom_factor = chosen
        self.render_current_page()

    def zoom_out(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        curr.zoom_mode = "manual"
        presets = [0.25, 0.33, 0.50, 0.67, 0.75, 0.90, 1.0, 1.10, 1.25, 1.50, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0]
        chosen = None
        for p in reversed(presets):
            if p < curr.zoom_factor - 0.03:
                chosen = p
                break
        if chosen is None:
            chosen = max(0.10, round(curr.zoom_factor / 1.25, 2))
        curr.zoom_factor = chosen
        self.render_current_page()

    def zoom_around_cursor(self, step, cursor_pos=None):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        old_factor = curr.zoom_factor
        curr.zoom_mode = "manual"
        
        if step > 0:
            new_factor = old_factor * 1.15
        else:
            new_factor = old_factor / 1.15
            
        new_factor = max(0.10, min(6.0, new_factor))
        ratio = new_factor / old_factor
        curr.zoom_factor = new_factor
        
        h_bar = self.scroll_area.horizontalScrollBar()
        v_bar = self.scroll_area.verticalScrollBar()
        
        if cursor_pos is None:
            vp = self.scroll_area.viewport()
            cursor_pos = QPoint(vp.width() // 2, vp.height() // 2)
            
        old_cx = h_bar.value() + cursor_pos.x()
        old_cy = v_bar.value() + cursor_pos.y()
        
        self.render_current_page()
        
        new_cx = old_cx * ratio
        new_cy = old_cy * ratio
        
        h_bar.setValue(int(new_cx - cursor_pos.x()))
        v_bar.setValue(int(new_cy - cursor_pos.y()))

    def on_zoom_combo_activated(self, index):
        curr = self.get_current_doc()
        if not curr: return
        text = self.zoom_combo.currentText()
        if "Genişliğe" in text:
            self.reset_to_fit_width()
        elif "Sayfayı" in text:
            self.reset_to_fit_page()
        else:
            m = re.search(r"(\d+)", text)
            if m:
                pct = int(m.group(1))
                curr.zoom_mode = "manual"
                curr.zoom_factor = pct / 100.0
                self.render_current_page()

    def on_zoom_custom_entered(self):
        curr = self.get_current_doc()
        if not curr: return
        text = self.zoom_combo.lineEdit().text()
        m = re.search(r"(\d+(\.\d+)?)", text)
        if m:
            val = float(m.group(1))
            if val > 0:
                curr.zoom_mode = "manual"
                curr.zoom_factor = val / 100.0
                self.render_current_page()

    def rotate_clockwise(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        idx = curr.current_page_idx
        page = curr.doc[idx]
        page.set_rotation((page.rotation + 90) % 360)
        if 0 <= idx < len(self.page_widgets):
            lbl = self.page_widgets[idx][1]
            if isinstance(lbl, SelectablePdfPageLabel):
                lbl._words_cache = None
                lbl._links_cache = None
                lbl._notes_cache = None
                lbl.clear_selection()
        self.render_current_page()

    def rotate_counter_clockwise(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        idx = curr.current_page_idx
        page = curr.doc[idx]
        page.set_rotation((page.rotation - 90) % 360)
        if 0 <= idx < len(self.page_widgets):
            lbl = self.page_widgets[idx][1]
            if isinstance(lbl, SelectablePdfPageLabel):
                lbl._words_cache = None
                lbl._links_cache = None
                lbl._notes_cache = None
                lbl.clear_selection()
        self.render_current_page()

    def first_page(self):
        curr = self.get_current_doc()
        if not curr: return
        self.scroll_area.verticalScrollBar().setValue(0)
        if not self.continuous_mode:
            curr.current_page_idx = 0
            self.render_current_page()

    def last_page(self):
        curr = self.get_current_doc()
        if not curr: return
        vsb = self.scroll_area.verticalScrollBar()
        vsb.setValue(vsb.maximum())
        if not self.continuous_mode:
            curr.current_page_idx = len(curr.doc) - 1
            self.render_current_page()

    def page_down_action(self):
        vsb = self.scroll_area.verticalScrollBar()
        if not self.continuous_mode and vsb.value() >= vsb.maximum():
            self.next_page()
            return
        step = int(self.scroll_area.viewport().height() * 0.85)
        vsb.setValue(vsb.value() + step)

    def page_up_action(self):
        vsb = self.scroll_area.verticalScrollBar()
        if not self.continuous_mode and vsb.value() <= vsb.minimum():
            self.prev_page(to_bottom=True)
            return
        step = int(self.scroll_area.viewport().height() * 0.85)
        vsb.setValue(vsb.value() - step)

    def prompt_go_to_page(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc: return
        from PyQt6.QtWidgets import QInputDialog
        page_num, ok = QInputDialog.getInt(
            self, "Sayfaya Git", "Sayfa Numarası:",
            curr.current_page_idx + 1, 1, len(curr.doc)
        )
        if ok:
            target_idx = page_num - 1
            curr.current_page_idx = target_idx
            if self.continuous_mode and target_idx < len(self.page_widgets):
                target_frame = self.page_widgets[target_idx][0]
                self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top())
            else:
                self.render_current_page()

    def close_current_tab(self):
        if 0 <= self.active_doc_idx < len(self.documents):
            self.close_doc_tab(self.active_doc_idx)

    def next_tab(self):
        if len(self.documents) > 1:
            next_idx = (self.active_doc_idx + 1) % len(self.documents)
            self.doc_tab_bar.setCurrentIndex(next_idx)

    def prev_tab(self):
        if len(self.documents) > 1:
            prev_idx = (self.active_doc_idx - 1) % len(self.documents)
            self.doc_tab_bar.setCurrentIndex(prev_idx)

    def toggle_scroll_jump(self, checked):
        if hasattr(self, 'scroll_area'):
            self.scroll_area.scroll_jump_enabled = checked

    def adjust_zoom(self, step):
        curr = self.get_current_doc()
        if curr:
            if step > 0:
                self.zoom_in()
            else:
                self.zoom_out()

    def trigger_action(self, action_type):
        curr = self.get_current_doc()
        if curr:
            self.action_triggered.emit(action_type, curr.fpath)

    def toggle_pan_mode(self, checked):
        self.pan_mode = bool(checked)
        if self.pan_mode:
            self.pan_btn.setStyleSheet("background-color: #D32F2F; color: #FFFFFF; font-weight: bold;")
            self.status_callback("El Aracı aktif: Sayfayı sol tuşla sürükleyebilirsiniz.")
        else:
            self.pan_btn.setStyleSheet("")
            self.status_callback("Metin Seçim Aracı aktif.")
        for _, lbl in self.page_widgets:
            if isinstance(lbl, SelectablePdfPageLabel):
                lbl.setCursor(Qt.CursorShape.OpenHandCursor if self.pan_mode else Qt.CursorShape.IBeamCursor)

    def set_search_term(self, term):
        self.search_term = term
        self.search_results = []
        self.current_search_idx = -1
        
        curr = self.get_current_doc()
        if curr and curr.doc and term:
            for page_idx in range(len(curr.doc)):
                page = curr.doc[page_idx]
                rects = page.search_for(term)
                for rect in rects:
                    self.search_results.append((page_idx, rect))
                    
        if self.search_results:
            self.current_search_idx = 0
            self.jump_to_current_search_result()
        else:
            self.search_updated.emit(0, 0)
            self.render_current_page()
            for _, lbl in self.page_widgets:
                lbl.update()

    def jump_to_current_search_result(self):
        if not self.search_results or self.current_search_idx < 0: return
        page_idx, rect = self.search_results[self.current_search_idx]
        curr = self.get_current_doc()
        if curr:
            curr.current_page_idx = page_idx
            self.render_current_page()
            for _, lbl in self.page_widgets:
                lbl.update()
            
            if self.continuous_mode and page_idx < len(self.page_widgets):
                target_frame, target_lbl = self.page_widgets[page_idx]
                page = curr.doc[page_idx]
                def _scroll_to_match():
                    top_y = target_frame.geometry().top()
                    if page.rect.height > 0 and target_lbl.height() > 0:
                        rel_y = int((rect.y0 / page.rect.height) * target_lbl.height())
                        top_y = max(0, top_y + rel_y - 120)
                    self.scroll_area.verticalScrollBar().setValue(top_y)
                QTimer.singleShot(25, _scroll_to_match)
                
            self.search_updated.emit(self.current_search_idx + 1, len(self.search_results))

    def find_next(self):
        if not self.search_results: return
        self.current_search_idx = (self.current_search_idx + 1) % len(self.search_results)
        self.jump_to_current_search_result()

    def find_prev(self):
        if not self.search_results: return
        self.current_search_idx = (self.current_search_idx - 1) % len(self.search_results)
        self.jump_to_current_search_result()


    def clear_pages(self):
        for frame, lbl in self.page_widgets:
            self.pages_layout.removeWidget(frame)
            frame.deleteLater()
        self.page_widgets.clear()

    def init_page_widgets(self):
        self.clear_pages()
        self.search_results = []
        self.current_search_idx = -1
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            self.search_updated.emit(0, 0)
            self.pages_container.hide()
            self.empty_state_card.show()
            return
            
        self.empty_state_card.hide()
        self.pages_container.show()
        
        for i in range(len(curr.doc)):
            frame = QFrame()
            bg_map = {"normal": "#FFFFFF", "dark": "#1E1E1E", "sepia": "#F7EBD1"}
            frame.setStyleSheet(f"background-color: {bg_map.get(self.reading_theme, '#FFFFFF')}; border-radius: 2px;")
            shadow = QGraphicsDropShadowEffect(frame)
            shadow.setBlurRadius(16)
            shadow.setColor(QColor(0, 0, 0, 140))
            shadow.setOffset(0, 3)
            frame.setGraphicsEffect(shadow)
            
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(0, 0, 0, 0)
            
            lbl = SelectablePdfPageLabel(i, self)
            layout.addWidget(lbl)
            
            if self.two_page_mode:
                self.pages_layout.addWidget(frame, i // 2, i % 2, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
            else:
                self.pages_layout.addWidget(frame, i, 0, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
            self.page_widgets.append((frame, lbl))
            
        self.render_current_page()
        self.populate_nav_drawer()
        if curr.current_page_idx > 0:
            QTimer.singleShot(50, lambda idx=curr.current_page_idx: self.go_to_page(idx, announce=True))

    def apply_view_mode(self):
        curr = self.get_current_doc()
        if not curr: return
        # Re-place frames in grid for 1-column vs 2-column (book) layout
        for frame, _ in self.page_widgets:
            self.pages_layout.removeWidget(frame)
        for i, (frame, lbl) in enumerate(self.page_widgets):
            if self.two_page_mode:
                self.pages_layout.addWidget(frame, i // 2, i % 2, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
                frame.setVisible(True)
            else:
                self.pages_layout.addWidget(frame, i, 0, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
                if self.continuous_mode:
                    frame.setVisible(True)
                else:
                    frame.setVisible(i == curr.current_page_idx)
        self.pages_layout.invalidate()
        self.pages_layout.activate()
        self.pages_container.updateGeometry()
        self.pages_container.adjustSize()
        if self.scroll_area.widget():
            self.scroll_area.widget().updateGeometry()
            self.scroll_area.widget().adjustSize()

    def set_continuous_mode(self):
        self.continuous_mode = True
        self.two_page_mode = False
        self.act_scroll_jump.setEnabled(False)
        self.render_current_page()
        curr = self.get_current_doc()
        def _sync_after_layout():
            self.pages_layout.activate()
            self.pages_container.adjustSize()
            if self.scroll_area.widget():
                self.scroll_area.widget().adjustSize()
            if curr and 0 <= curr.current_page_idx < len(self.page_widgets):
                target_frame = self.page_widgets[curr.current_page_idx][0]
                self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top())
            self.check_visibility()
        QTimer.singleShot(25, _sync_after_layout)

    def set_two_page_mode(self):
        self.continuous_mode = True
        self.two_page_mode = True
        self.act_scroll_jump.setEnabled(False)
        self.render_current_page()
        curr = self.get_current_doc()
        def _sync_after_layout():
            self.pages_layout.activate()
            self.pages_container.adjustSize()
            if self.scroll_area.widget():
                self.scroll_area.widget().adjustSize()
            if curr and 0 <= curr.current_page_idx < len(self.page_widgets):
                target_frame = self.page_widgets[curr.current_page_idx][0]
                self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top())
            self.check_visibility()
        QTimer.singleShot(25, _sync_after_layout)
        self.status_callback("Yan Yana İki Sayfa (Kitap) görünümü aktif.")

    def set_single_page_mode(self):
        self.continuous_mode = False
        self.two_page_mode = False
        self.act_scroll_jump.setEnabled(True)
        self.render_current_page()
        self.scroll_area.verticalScrollBar().setValue(0)
        QTimer.singleShot(20, self.check_visibility)
        
    def check_visibility(self):
        if getattr(self, '_in_check_visibility', False): return
        self._in_check_visibility = True
        
        try:
            curr = self.get_current_doc()
            if not curr or not curr.doc: return

            # In single-page mode, always guarantee the active page is loaded regardless of layout geometry
            if not self.continuous_mode:
                for i, (frame, lbl) in enumerate(self.page_widgets):
                    if i == curr.current_page_idx:
                        if not frame.isVisible():
                            frame.setVisible(True)
                        if not lbl.is_loaded:
                            self.load_page_pixmap(i, lbl, curr)
                    else:
                        if lbl.is_loaded:
                            lbl.setPixmap(QPixmap())
                            lbl.is_loaded = False
                return
            
            scroll_y = self.scroll_area.verticalScrollBar().value()
            viewport_rect = self.scroll_area.viewport().rect()
            
            visible_rect = QRect(0, scroll_y, viewport_rect.width(), viewport_rect.height())
            load_rect = visible_rect.adjusted(0, -800, 0, 800)
            
            center_y = visible_rect.center().y()
            closest_page_idx = curr.current_page_idx
            min_dist = float('inf')
            
            for i, (frame, lbl) in enumerate(self.page_widgets):
                if not frame.isVisible():
                    if lbl.is_loaded:
                        lbl.setPixmap(QPixmap())
                        lbl.is_loaded = False
                    continue
                    
                frame_rect = frame.geometry()
                dist = abs(frame_rect.center().y() - center_y)
                if dist < min_dist:
                    min_dist = dist
                    closest_page_idx = i
                
                if frame_rect.intersects(load_rect):
                    if not lbl.is_loaded:
                        self.load_page_pixmap(i, lbl, curr)
                else:
                    if lbl.is_loaded:
                        lbl.setPixmap(QPixmap())
                        lbl.is_loaded = False
                        
            if self.continuous_mode and curr.current_page_idx != closest_page_idx:
                curr.current_page_idx = closest_page_idx
                self.page_lbl.setText(f"{curr.current_page_idx + 1} / {len(curr.doc)}")
                self.status_callback(f"{curr.filename} - Sayfa {curr.current_page_idx + 1}")
                RecentFilesStore.update_page(curr.fpath, curr.current_page_idx, len(curr.doc))
                
        finally:
            self._in_check_visibility = False

    def load_page_pixmap(self, page_idx, lbl, curr):
        page = curr.doc[page_idx]
        dpr = self.devicePixelRatioF()
        if dpr < 1.0: dpr = 1.0

        frame = self.page_widgets[page_idx][0]
        logical_w = max(16, frame.width())
        logical_h = max(16, frame.height())
        phys_w = max(16, int(round(logical_w * dpr)))
        phys_h = max(16, int(round(logical_h * dpr)))

        img = render_crisp_pdf_qimage(page, phys_w, phys_h, reading_theme=self.reading_theme)

        pixmap = QPixmap.fromImage(img)
        pixmap.setDevicePixelRatio(dpr)
        lbl.setPixmap(pixmap)
        lbl.is_loaded = True

    def render_current_page(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            self.pages_container.hide()
            self.empty_state_card.show()
            return
            
        self.empty_state_card.hide()
        self.pages_container.show()
        
        if len(self.page_widgets) != len(curr.doc):
            self.init_page_widgets()
            return

        pt_to_px = 96.0 / 72.0
        ref_page = curr.doc[curr.current_page_idx]

        if curr.zoom_mode == "fit_width":
            if self.two_page_mode:
                avail_w = max(180, (self.scroll_area.viewport().width() - 68) / 2.0)
            else:
                avail_w = max(200, self.scroll_area.viewport().width() - 40)
            curr.zoom_factor = avail_w / (ref_page.rect.width * pt_to_px)
        elif curr.zoom_mode == "fit_page":
            if self.two_page_mode:
                avail_w = max(180, (self.scroll_area.viewport().width() - 68) / 2.0)
            else:
                avail_w = max(200, self.scroll_area.viewport().width() - 40)
            avail_h = max(200, self.scroll_area.viewport().height() - 40)
            curr.zoom_factor = min(avail_w / (ref_page.rect.width * pt_to_px), avail_h / (ref_page.rect.height * pt_to_px))
        elif curr.zoom_mode == "actual_size":
            curr.zoom_factor = 1.0

        # Clamp zoom factor between 10% and 600%
        curr.zoom_factor = max(0.10, min(6.0, curr.zoom_factor))

        for i in range(len(curr.doc)):
            page = curr.doc[i]
            logical_w = int(page.rect.width * pt_to_px * curr.zoom_factor)
            logical_h = int(page.rect.height * pt_to_px * curr.zoom_factor)
            
            frame, lbl = self.page_widgets[i]
            frame.setFixedSize(logical_w, logical_h)
            lbl.setFixedSize(logical_w, logical_h)
            lbl.is_loaded = False
            
        zoom_pct = int(round(curr.zoom_factor * 100))
        if hasattr(self, 'zoom_combo'):
            self.zoom_combo.blockSignals(True)
            if curr.zoom_mode == "fit_width":
                self.zoom_combo.setEditText(f"Genişliğe Sığdır (%{zoom_pct})")
            elif curr.zoom_mode == "fit_page":
                self.zoom_combo.setEditText(f"Sayfayı Sığdır (%{zoom_pct})")
            else:
                self.zoom_combo.setEditText(f"{zoom_pct}%")
            self.zoom_combo.blockSignals(False)

        self.page_lbl.setText(f"{curr.current_page_idx + 1} / {len(curr.doc)}")
        if not self.continuous_mode:
            self.status_callback(f"{curr.filename} - Sayfa {curr.current_page_idx + 1}")
        
        self.apply_view_mode()
        QTimer.singleShot(0, self.check_visibility)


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
        curr = self.get_current_doc()
        if curr and curr.current_page_idx > 0:
            curr.current_page_idx -= 1
            if not self.continuous_mode:
                self.render_current_page()
                if to_bottom:
                    QTimer.singleShot(10, lambda: self.scroll_area.verticalScrollBar().setValue(self.scroll_area.verticalScrollBar().maximum()))
                else:
                    QTimer.singleShot(10, lambda: self.scroll_area.verticalScrollBar().setValue(0))
            else:
                target_frame = self.page_widgets[curr.current_page_idx][0]
                QTimer.singleShot(10, lambda: self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top()))

    def next_page(self, *args):
        curr = self.get_current_doc()
        if curr and curr.current_page_idx < len(curr.doc) - 1:
            curr.current_page_idx += 1
            if not self.continuous_mode:
                self.render_current_page()
                QTimer.singleShot(10, lambda: self.scroll_area.verticalScrollBar().setValue(0))
            else:
                target_frame = self.page_widgets[curr.current_page_idx][0]
                QTimer.singleShot(10, lambda: self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top()))

    def go_to_page(self, page_idx, announce=False):
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            return
        page_idx = max(0, min(len(curr.doc) - 1, int(page_idx)))
        curr.current_page_idx = page_idx
        self.page_lbl.setText(f"{page_idx + 1} / {len(curr.doc)}")
        RecentFilesStore.update_page(curr.fpath, page_idx, len(curr.doc))
        if self.continuous_mode and page_idx < len(self.page_widgets):
            target_frame = self.page_widgets[page_idx][0]
            self.scroll_area.verticalScrollBar().setValue(target_frame.geometry().top())
        else:
            self.render_current_page()
            self.scroll_area.verticalScrollBar().setValue(0)
        if announce:
            self.status_callback(f"Kaldığınız sayfadan devam ediliyor: Sayfa {page_idx + 1}")

    def clear_all_selections(self):
        for _, lbl in self.page_widgets:
            if isinstance(lbl, SelectablePdfPageLabel):
                lbl.clear_selection()

    def copy_selected_text(self):
        parts = []
        for _, lbl in self.page_widgets:
            if isinstance(lbl, SelectablePdfPageLabel) and lbl.selected_text:
                parts.append(lbl.selected_text)
        if parts:
            full = "\n".join(parts)
            QApplication.clipboard().setText(full)
            self.status_callback(f"Seçili metin panoya kopyalandı ({len(full)} karakter).")
            return True
        return False

    def select_all_page_text(self, page_idx):
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            return
        self.clear_all_selections()
        if 0 <= page_idx < len(self.page_widgets):
            lbl = self.page_widgets[page_idx][1]
            if isinstance(lbl, SelectablePdfPageLabel):
                lbl.select_all_text()
                self.status_callback(f"Sayfa {page_idx + 1} metni seçildi (Ctrl+C ile kopyalayabilirsiniz).")

    def select_all_current_page_text(self):
        curr = self.get_current_doc()
        if curr:
            self.select_all_page_text(curr.current_page_idx)

    def set_reading_theme(self, theme):
        self.reading_theme = theme
        if hasattr(self, "act_theme_normal"):
            self.act_theme_normal.setChecked(theme == "normal")
            self.act_theme_dark.setChecked(theme == "dark")
            self.act_theme_sepia.setChecked(theme == "sepia")
        bg_map = {"normal": "#FFFFFF", "dark": "#1E1E1E", "sepia": "#F7EBD1"}
        frame_bg = bg_map.get(theme, "#FFFFFF")
        for frame, lbl in self.page_widgets:
            frame.setStyleSheet(f"background-color: {frame_bg}; border-radius: 2px;")
            lbl.is_loaded = False
        QTimer.singleShot(0, self.check_visibility)
        labels = {"normal": "Normal (Açık)", "dark": "Gece Modu (Karanlık)", "sepia": "Sepya (Göz Koruma)"}
        self.status_callback(f"Okuma Teması: {labels.get(theme, theme)}")

    def toggle_night_mode(self):
        self.set_reading_theme("normal" if self.reading_theme == "dark" else "dark")

    def toggle_sepia_mode(self):
        self.set_reading_theme("normal" if self.reading_theme == "sepia" else "sepia")

    def toggle_nav_drawer(self):
        visible = not self.nav_drawer.isVisible()
        self.nav_drawer.setVisible(visible)
        if hasattr(self, "nav_panel_btn"):
            self.nav_panel_btn.setChecked(visible)
        if visible:
            self.populate_nav_drawer()
        QTimer.singleShot(30, self.render_current_page)

    def populate_nav_drawer(self):
        self._thumb_timer.stop()
        self.toc_tree.clear()
        self.thumb_list.clear()
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            return

        # 1. Populate Bookmarks (TOC)
        toc = curr.doc.get_toc()
        if not toc:
            empty_it = QTreeWidgetItem(["Bu belgede içindekiler yok."])
            empty_it.setDisabled(True)
            self.toc_tree.addTopLevelItem(empty_it)
        else:
            stack = []
            for level, title, page_num in toc:
                node = QTreeWidgetItem([title])
                node.setData(0, Qt.ItemDataRole.UserRole, max(0, page_num - 1))
                while stack and stack[-1][0] >= level:
                    stack.pop()
                if stack:
                    stack[-1][1].addChild(node)
                else:
                    self.toc_tree.addTopLevelItem(node)
                stack.append((level, node))
            self.toc_tree.expandToDepth(1)

        # 2. Populate Thumbnail placeholders and lazy-render via timer
        for i in range(len(curr.doc)):
            item = QListWidgetItem(f"Sayfa {i + 1}")
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.thumb_list.addItem(item)
        self._thumb_load_idx = 0
        if self.nav_drawer.isVisible():
            self._thumb_timer.start()

    def _load_next_thumb_batch(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc or not self.nav_drawer.isVisible():
            self._thumb_timer.stop()
            return
        end_idx = min(len(curr.doc), self._thumb_load_idx + 4)
        for i in range(self._thumb_load_idx, end_idx):
            try:
                page = curr.doc[i]
                pix = page.get_pixmap(dpi=36, alpha=False)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888).copy()
                icon_pix = QPixmap.fromImage(img).scaled(130, 175, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                it = self.thumb_list.item(i)
                if it:
                    it.setIcon(QIcon(icon_pix))
            except Exception:
                pass
        self._thumb_load_idx = end_idx
        if self._thumb_load_idx >= len(curr.doc):
            self._thumb_timer.stop()

    def _on_toc_item_clicked(self, item, column):
        pg = item.data(0, Qt.ItemDataRole.UserRole)
        if pg is not None:
            self.go_to_page(int(pg))

    def _on_thumb_item_clicked(self, item):
        pg = item.data(Qt.ItemDataRole.UserRole)
        if pg is not None:
            self.go_to_page(int(pg))

    def print_document(self):
        curr = self.get_current_doc()
        if not curr or not curr.doc:
            QMessageBox.information(self, "Yazdır", "Yazdırılacak açık bir PDF belgesi bulunmuyor.")
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setDocName(curr.filename)
        dlg = QPrintDialog(printer, self)
        dlg.setMinMax(1, len(curr.doc))
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            total = len(curr.doc)
            if printer.printRange() == QPrinter.PrintRange.PageRange:
                start_p = max(0, printer.fromPage() - 1)
                end_p = min(total - 1, printer.toPage() - 1)
                page_indices = list(range(start_p, end_p + 1))
            elif printer.printRange() == QPrinter.PrintRange.CurrentPage:
                page_indices = [curr.current_page_idx]
            else:
                page_indices = list(range(total))

            painter = QPainter(printer)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)

            for idx_pos, p_idx in enumerate(page_indices):
                if idx_pos > 0:
                    printer.newPage()
                page = curr.doc[p_idx]
                pix = page.get_pixmap(dpi=300, alpha=False)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888).copy()
                scale = min(page_rect.width() / max(1, img.width()), page_rect.height() / max(1, img.height()))
                draw_w = img.width() * scale
                draw_h = img.height() * scale
                dx = (page_rect.width() - draw_w) / 2.0
                dy = (page_rect.height() - draw_h) / 2.0
                painter.drawImage(QRectF(dx, dy, draw_w, draw_h), img)

            painter.end()
            self.status_callback(f"Yazdırma gönderildi ({len(page_indices)} sayfa): {curr.filename}")
        except Exception as e:
            QMessageBox.critical(self, "Yazdırma Hatası", f"Belge yazdırılamadı:\n{str(e)}")

    def save_as(self):
        curr = self.get_current_doc()
        if not curr:
            return
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Farklı Kaydet", curr.filename, "PDF Dosyası (*.pdf)"
        )
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(curr.fpath):
            QMessageBox.warning(self, "Uyarı", "Açık dosyanın üzerine doğrudan yazılamaz. Lütfen farklı bir dosya adı seçin.")
            return
        try:
            curr.doc.save(save_path)
            QMessageBox.information(self, "Başarılı", f"Dosya kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Kaydetme Hatası", f"Dosya kaydedilemedi:\n{str(e)}")


# --------------------------------------------------------------------------
# TAB 2: PDF BİRLEŞTİRİCİ
# --------------------------------------------------------------------------
class PdfMergerTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.pdf_files = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        top_card = QFrame()
        top_card.setObjectName("cleanCard")
        top_layout = QHBoxLayout(top_card)
        top_layout.setContentsMargins(14, 10, 14, 10)

        info_box = QVBoxLayout()
        title = QLabel("PDF Dosyalarını Birleştir")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        desc = QLabel("Birden fazla PDF belgesini sıraya dizin ve tek bir PDF belgesi olarak kaydetmek için birleştirin.")
        desc.setStyleSheet("color: #999999; font-size: 12px;")
        info_box.addWidget(title)
        info_box.addWidget(desc)
        top_layout.addLayout(info_box)
        top_layout.addStretch()

        add_btn = QPushButton("Dosya Ekle")
        add_btn.setObjectName("primaryRedBtn")
        add_btn.clicked.connect(self.add_pdf_files)
        top_layout.addWidget(add_btn)

        layout.addWidget(top_card)

        content_layout = QHBoxLayout()

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Belge Adı", "Sayfa Sayısı", "Boyut", "Dosya Yolu"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)

        content_layout.addWidget(self.table, stretch=3)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("cleanCard")
        ctrl_layout = QVBoxLayout(ctrl_card)
        ctrl_layout.setContentsMargins(12, 12, 12, 12)
        ctrl_layout.setSpacing(8)

        up_btn = QPushButton("Yukarı Taşı")
        up_btn.setObjectName("neutralBtn")
        up_btn.clicked.connect(self.move_up)
        ctrl_layout.addWidget(up_btn)

        down_btn = QPushButton("Aşağı Taşı")
        down_btn.setObjectName("neutralBtn")
        down_btn.clicked.connect(self.move_down)
        ctrl_layout.addWidget(down_btn)

        remove_btn = QPushButton("Seçileni Çıkar")
        remove_btn.setObjectName("neutralBtn")
        remove_btn.clicked.connect(self.remove_selected)
        ctrl_layout.addWidget(remove_btn)

        clear_btn = QPushButton("Temizle")
        clear_btn.setObjectName("neutralBtn")
        clear_btn.clicked.connect(self.clear_all)
        ctrl_layout.addWidget(clear_btn)

        ctrl_layout.addStretch()

        merge_btn = QPushButton("PDF'leri Birleştir")
        merge_btn.setObjectName("primaryRedBtn")
        merge_btn.clicked.connect(self.merge_pdfs)
        ctrl_layout.addWidget(merge_btn)

        content_layout.addWidget(ctrl_card, stretch=1)
        layout.addLayout(content_layout)

    def add_pdf_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "PDF Dosyalarını Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if files:
            for fpath in files:
                try:
                    doc = fitz.open(fpath)
                    page_count = len(doc)
                    size_mb = os.path.getsize(fpath) / (1024 * 1024)
                    doc.close()
                    fname = os.path.basename(fpath)

                    row = self.table.rowCount()
                    self.table.insertRow(row)
                    self.table.setItem(row, 0, QTableWidgetItem(fname))
                    self.table.setItem(row, 1, QTableWidgetItem(f"{page_count} Sayfa"))
                    self.table.setItem(row, 2, QTableWidgetItem(f"{size_mb:.2f} MB"))
                    self.table.setItem(row, 3, QTableWidgetItem(fpath))

                    self.pdf_files.append(fpath)
                except Exception as e:
                    QMessageBox.warning(self, "Hata", f"PDF okunamadı: {fpath}\n{str(e)}")

            self.status_callback(f"{len(files)} adet PDF eklendi.")

    def move_up(self):
        row = self.table.currentRow()
        if row > 0:
            self.swap_rows(row, row - 1)
            self.table.selectRow(row - 1)

    def move_down(self):
        row = self.table.currentRow()
        if row >= 0 and row < self.table.rowCount() - 1:
            self.swap_rows(row, row + 1)
            self.table.selectRow(row + 1)

    def swap_rows(self, row1, row2):
        for col in range(4):
            item1 = self.table.takeItem(row1, col)
            item2 = self.table.takeItem(row2, col)
            self.table.setItem(row1, col, item2)
            self.table.setItem(row2, col, item1)

    def remove_selected(self):
        row = self.table.currentRow()
        if row >= 0:
            self.table.removeRow(row)
            self.status_callback("Dosya çıkarıldı.")

    def clear_all(self):
        self.table.setRowCount(0)
        self.pdf_files.clear()
        self.status_callback("Liste temizlendi.")

    def merge_pdfs(self):
        count = self.table.rowCount()
        if count < 2:
            QMessageBox.information(
                self, "Bilgi", "Birleştirmek için listede en az 2 PDF dosyası olmalıdır."
            )
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Birleştirilmiş PDF'i Kaydet", "Birleştirilmiş_Belge.pdf", "PDF Dosyası (*.pdf)"
        )
        if not save_path:
            return

        src_paths = [self.table.item(i, 3).text() for i in range(count)]
        if any(os.path.abspath(save_path) == os.path.abspath(sp) for sp in src_paths):
            QMessageBox.warning(self, "Uyarı", "Çıktı dosyası birleştirilen kaynak dosyalardan biriyle aynı olamaz. Lütfen farklı bir ad seçin.")
            return
        try:
            out_doc = fitz.open()
            total_pages = 0
            for fpath in src_paths:
                src = fitz.open(fpath)
                if src.needs_pass:
                    src.close()
                    out_doc.close()
                    QMessageBox.warning(self, "Şifreli Dosya", f"'{os.path.basename(fpath)}' şifreli. Önce Güvenlik & Gizlilik sekmesinden şifresini kaldırın.")
                    return
                total_pages += len(src)
                out_doc.insert_pdf(src)
                src.close()

            out_doc.save(save_path, garbage=4, deflate=True)
            out_doc.close()
            QMessageBox.information(
                self, "Başarılı", f"PDF dosyaları başarıyla birleştirildi!\n\nToplam Sayfa: {total_pages}\nKonum: {save_path}"
            )
            self.status_callback(f"Birleştirme tamamlandı: {save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF birleştirilirken hata oluştu:\n{str(e)}")


# --------------------------------------------------------------------------
# TAB 3: SAYFA YÖNETİCİSİ
# --------------------------------------------------------------------------
class PageManagerTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        top_card = QFrame()
        top_card.setObjectName("cleanCard")
        top_layout = QHBoxLayout(top_card)
        top_layout.setContentsMargins(14, 10, 14, 10)

        open_btn = QPushButton("PDF Aç")
        open_btn.setObjectName("primaryRedBtn")
        open_btn.clicked.connect(self.open_pdf)
        top_layout.addWidget(open_btn)

        self.file_label = QLabel("Henüz PDF seçilmedi")
        self.file_label.setStyleSheet("font-weight: bold; color: #777777; margin-left: 10px;")
        top_layout.addWidget(self.file_label)
        top_layout.addStretch()

        rotate_r_btn = QPushButton("Sağa Döndür (90°)")
        rotate_r_btn.setObjectName("neutralBtn")
        rotate_r_btn.clicked.connect(lambda: self.rotate_selected(90))
        top_layout.addWidget(rotate_r_btn)

        rotate_l_btn = QPushButton("Sola Döndür (-90°)")
        rotate_l_btn.setObjectName("neutralBtn")
        rotate_l_btn.clicked.connect(lambda: self.rotate_selected(-90))
        top_layout.addWidget(rotate_l_btn)

        delete_btn = QPushButton("Sayfayı Sil")
        delete_btn.setObjectName("neutralBtn")
        delete_btn.clicked.connect(self.delete_selected_page)
        top_layout.addWidget(delete_btn)

        save_btn = QPushButton("Yeni PDF Olarak Kaydet")
        save_btn.setObjectName("primaryRedBtn")
        save_btn.clicked.connect(self.save_modified_pdf)
        top_layout.addWidget(save_btn)

        layout.addWidget(top_card)

        hint_lbl = QLabel("İpucu: Sayfaları fareyle sürükleyip bırakarak sıralayabilir, Ctrl/Shift ile birden fazla sayfa seçebilirsiniz.")
        hint_lbl.setStyleSheet("color: #888888; font-size: 11px; padding-left: 4px;")
        layout.addWidget(hint_lbl)

        self.page_list = QListWidget()
        self.page_list.setViewMode(QListWidget.ViewMode.ListMode)
        self.page_list.setFlow(QListWidget.Flow.LeftToRight)
        self.page_list.setWrapping(True)
        self.page_list.setIconSize(QSize(120, 160))
        self.page_list.setSpacing(12)
        self.page_list.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.page_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.page_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.page_list.setStyleSheet("""
            QListWidget {
                background-color: #161616;
                border: 1px solid #2C2C2C;
                border-radius: 8px;
                padding: 10px;
            }
            QListWidget::item {
                background-color: #222222;
                border: 1px solid #333333;
                border-radius: 4px;
                padding: 6px;
            }
            QListWidget::item:selected {
                background-color: #D32F2F;
                border: 1px solid #FF5252;
            }
        """)

        self.page_list.model().rowsMoved.connect(self.update_page_labels)
        layout.addWidget(self.page_list)

    def update_page_labels(self, parent, start, end, destination, row):
        for i in range(self.page_list.count()):
            item = self.page_list.item(i)
            item.setText(f"Sayfa {i + 1}")

    def open_pdf(self):
        fpath, _ = QFileDialog.getOpenFileName(
            self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if not fpath:
            return
        self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if not os.path.exists(fpath):
            return
        self.current_pdf_path = fpath
        self.file_label.setText(f"{os.path.basename(fpath)}")
        self.load_thumbnails()

    def load_thumbnails(self):
        self.page_list.clear()
        
        # Cancel any ongoing loading & close previous handle
        self._load_task_id = getattr(self, '_load_task_id', 0) + 1
        if hasattr(self, 'thumbnail_doc') and self.thumbnail_doc:
            try:
                self.thumbnail_doc.close()
            except Exception:
                pass
            self.thumbnail_doc = None
        
        try:
            self.thumbnail_doc = fitz.open(self.current_pdf_path)
            if self.thumbnail_doc.needs_pass:
                self.thumbnail_doc.close()
                self.thumbnail_doc = None
                self.file_label.setText(f"{os.path.basename(self.current_pdf_path)} (Şifreli)")
                self.status_callback("Sayfa Yönetimi: Şifreli PDF için önce Güvenlik sekmesinden şifreyi kaldırın.")
                return
            self.thumbnail_idx = 0
            self.total_pages = len(self.thumbnail_doc)
            self.status_callback("Sayfalar yükleniyor...")
            
            # Start asynchronous chunked loading
            QTimer.singleShot(10, lambda: self._load_next_thumbnail(self._load_task_id))
        except Exception as e:
            if hasattr(self, 'thumbnail_doc') and self.thumbnail_doc:
                try:
                    self.thumbnail_doc.close()
                except Exception:
                    pass
                self.thumbnail_doc = None
            QMessageBox.critical(self, "Hata", f"PDF yüklenirken hata oluştu:\n{str(e)}")

    def _load_next_thumbnail(self, task_id):
        if task_id != getattr(self, '_load_task_id', 0):
            return # Cancelled
            
        if not hasattr(self, 'thumbnail_doc') or self.thumbnail_doc is None or self.thumbnail_idx >= self.total_pages:
            if hasattr(self, 'thumbnail_doc') and self.thumbnail_doc is not None:
                try:
                    self.thumbnail_doc.close()
                except Exception:
                    pass
                del self.thumbnail_doc
            self.status_callback(f"{self.page_list.count()} sayfa yüklendi.")
            return

        try:
            # Process a small chunk to keep UI responsive
            for _ in range(3):
                if self.thumbnail_idx >= self.total_pages:
                    break
                    
                page = self.thumbnail_doc[self.thumbnail_idx]
                pix = page.get_pixmap(dpi=60) # Reduced DPI for faster thumbnail generation
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888).copy()
                pixmap = QPixmap.fromImage(img)

                item = QListWidgetItem(QIcon(pixmap), f"Sayfa {self.thumbnail_idx + 1}")
                item.setData(Qt.ItemDataRole.UserRole, {'orig_idx': self.thumbnail_idx, 'rotation': int(page.rotation)})
                self.page_list.addItem(item)
                
                self.thumbnail_idx += 1
                
            QTimer.singleShot(10, lambda: self._load_next_thumbnail(task_id))
        except Exception:
            if hasattr(self, 'thumbnail_doc') and self.thumbnail_doc is not None:
                try:
                    self.thumbnail_doc.close()
                except Exception:
                    pass
                self.thumbnail_doc = None

    def rotate_selected(self, angle):
        items = self.page_list.selectedItems()
        if not items:
            return

        for item in items:
            data = item.data(Qt.ItemDataRole.UserRole)
            data['rotation'] = (data['rotation'] + angle) % 360
            item.setData(Qt.ItemDataRole.UserRole, data)

            doc = fitz.open(self.current_pdf_path)
            page = doc[data['orig_idx']]
            page.set_rotation(data['rotation'])
            pix = page.get_pixmap(dpi=120)
            img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888).copy()
            pixmap = QPixmap.fromImage(img)
            item.setIcon(QIcon(pixmap))
            doc.close()

    def delete_selected_page(self):
        selected = self.page_list.selectedItems()
        if not selected:
            row = self.page_list.currentRow()
            if row >= 0:
                self.page_list.takeItem(row)
        else:
            rows = sorted([self.page_list.row(it) for it in selected], reverse=True)
            for r in rows:
                self.page_list.takeItem(r)
        self.update_page_labels(None, 0, 0, None, 0)

    def save_modified_pdf(self):
        count = self.page_list.count()
        if count == 0:
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Düzenlenmiş PDF'i Kaydet", "Düzenlenmis_Belge.pdf", "PDF Dosyası (*.pdf)"
        )
        if not save_path:
            return
        if self.current_pdf_path and os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return

        try:
            src_doc = fitz.open(self.current_pdf_path)
            out_doc = fitz.open()

            for i in range(count):
                item = self.page_list.item(i)
                data = item.data(Qt.ItemDataRole.UserRole)
                orig_idx = data['orig_idx']
                rotation = data['rotation']

                out_doc.insert_pdf(src_doc, from_page=orig_idx, to_page=orig_idx)
                new_page = out_doc[-1]
                new_page.set_rotation(rotation)

            out_doc.save(save_path)
            out_doc.close()
            src_doc.close()

            QMessageBox.information(self, "Başarılı", f"Yeni PDF kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF kaydedilirken hata oluştu:\n{str(e)}")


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
        (("times", "nimbusrom", "freeserif", "liberationserif", "cmr", "stix", "TeXGyreTermes".lower()), "Times New Roman"),
        (("aptos", "calibri", "carlito"), "Calibri"),
        (("cambria", "caladea"), "Cambria"),
        (("georgia",), "Georgia"),
        (("garamond", "minion"), "Garamond"),
        (("palatino", "pala", "bookantiqua"), "Palatino Linotype"),
        (("segoe", "sanfrancisco", "sfpro", "sfui"), "Segoe UI"),
        (("consola", "menlo", "monaco", "inconsolata", "firacode"), "Consolas"),
        (("cour", "freemono", "liberationmono", "nimbusmono"), "Courier New"),
        (("verdana", "dejavusans"), "Verdana"),
        (("tahoma",), "Tahoma"),
        (("trebuchet",), "Trebuchet MS"),
        (("centurygothic", "avantgarde", "futura"), "Century Gothic"),
        (("helvetica", "arial", "freesans", "liberationsans", "nimbussans"), "Arial"),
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


class SmartPdfTextItem(QGraphicsTextItem):
    """
    MuPDF-rendered WYSIWYG PDF text item: renders live glyphs via PyMuPDF + Lanczos3 + Ink Contrast LUT
    so live canvas text matches the surrounding PDF page 100% identically (zero ClearType fringes!).
    """
    def __init__(self, text, font_family="Arial", pdf_font_size=11.0,
                 bold=False, italic=False, text_color=None, linked_cover=None):
        super().__init__(text)
        self.font_family = font_family
        self.pdf_font_size = float(pdf_font_size)
        self.is_bold = bool(bold)
        self.is_italic = bool(italic)
        self.text_color = QColor(text_color) if text_color else QColor(20, 20, 20)
        self.linked_cover = linked_cover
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
        font_file = resolve_windows_font_file(self.font_family, self.is_bold, self.is_italic)
        ff = _get_cached_fitz_font(font_file)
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

        font_file = resolve_windows_font_file(self.font_family, self.is_bold, self.is_italic)
        ff = _get_cached_fitz_font(font_file)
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

        w_pt = self._rect_pt.width()
        h_pt = self._rect_pt.height()

        try:
            tmp = fitz.open()
            tp = tmp.new_page(width=w_pt, height=h_pt)
            if font_file:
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

    def mouseDoubleClickEvent(self, event):
        views = self.scene().views() if self.scene() else []
        parent_win = views[0].window() if views else None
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

    def _open_replace_dialog(self, target_rect, initial_text="", font_family="Arial",
                             font_size=11.0, bold=False, italic=False, text_color=None,
                             origin_pt=None, show_cover=True, detected_pdf_font=None):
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
                txt_item = SmartPdfTextItem(
                    text=new_text,
                    font_family=vals["font_family"],
                    pdf_font_size=vals["font_size"],
                    bold=vals["bold"],
                    italic=vals["italic"],
                    text_color=vals["text_color"],
                    linked_cover=cover_item,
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
            # If user clicked directly on an already-created SmartPdfTextItem, let them select/edit it
            hit_items = self.scene().items(pos)
            for it in hit_items:
                if isinstance(it, SmartPdfTextItem):
                    super().mousePressEvent(event)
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
                        is_bold = bool(flags & 16) or ("bold" in font_name.lower())
                        is_italic = bool(flags & 2) or ("italic" in font_name.lower()) or ("oblique" in font_name.lower())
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


# --------------------------------------------------------------------------
# TAB 6: PDF DÖNÜŞTÜRÜCÜ
# --------------------------------------------------------------------------
class PdfConverterTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header_card = QFrame()
        header_card.setObjectName("cleanCard")
        h_layout = QHBoxLayout(header_card)
        h_layout.setContentsMargins(14, 12, 14, 12)

        title_box = QVBoxLayout()
        title = QLabel("PDF Belge Dönüştürücü")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        desc = QLabel("PDF dosyalarınızı Word (.docx), Excel (.xlsx), Yüksek Çözünürlüklü Resim (.png) veya Metin (.txt) formatlarına dönüştürün.")
        desc.setStyleSheet("color: #999999; font-size: 12px; margin-top: 2px;")
        title_box.addWidget(title)
        title_box.addWidget(desc)

        h_layout.addLayout(title_box)
        h_layout.addStretch()

        open_btn = QPushButton("PDF Seç")
        open_btn.setObjectName("primaryRedBtn")
        open_btn.clicked.connect(self.open_pdf)
        h_layout.addWidget(open_btn)

        layout.addWidget(header_card)

        opt_card = QFrame()
        opt_card.setObjectName("cleanCard")
        opt_layout = QVBoxLayout(opt_card)
        opt_layout.setContentsMargins(16, 16, 16, 16)
        opt_layout.setSpacing(12)

        file_info_layout = QHBoxLayout()
        f_lbl_title = QLabel("Seçili Belge:")
        f_lbl_title.setStyleSheet("font-weight: bold; color: #CCCCCC;")
        self.file_label = QLabel("Henüz PDF seçilmedi")
        self.file_label.setStyleSheet("color: #D32F2F; font-weight: bold;")
        file_info_layout.addWidget(f_lbl_title)
        file_info_layout.addWidget(self.file_label)
        file_info_layout.addStretch()
        opt_layout.addLayout(file_info_layout)

        fmt_layout = QHBoxLayout()
        fmt_lbl = QLabel("Hedef Format:")
        fmt_lbl.setStyleSheet("font-weight: bold; color: #CCCCCC;")
        self.fmt_combo = QComboBox()
        self.fmt_combo.addItems([
            "Word — Sayfa Düzeni Korumalı (.docx) [Önerilen]",
            "Word — Sadece Temiz Metin & Tablo (.docx)",
            "Microsoft Excel Tablosu (.xlsx)",
            "Resim Dosyaları (.png)",
            "Metin Belgesi (.txt)"
        ])
        self.fmt_combo.setFixedWidth(340)
        fmt_layout.addWidget(fmt_lbl)
        fmt_layout.addWidget(self.fmt_combo)
        fmt_layout.addStretch()
        opt_layout.addLayout(fmt_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setVisible(False)
        opt_layout.addWidget(self.progress_bar)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        convert_btn = QPushButton("Şimdi Dönüştür")
        convert_btn.setObjectName("primaryRedBtn")
        convert_btn.setFixedHeight(34)
        convert_btn.clicked.connect(self.convert_pdf)
        btn_row.addWidget(convert_btn, stretch=1)

        self.word_open_btn = QPushButton("Microsoft Word ile Aç (En Yüksek Kalite)")
        self.word_open_btn.setObjectName("neutralBtn")
        self.word_open_btn.setFixedHeight(34)
        self.word_open_btn.setToolTip("Özel tasarımlı PDF'leri bilgisayarınızdaki Microsoft Word'ün kendi dönüştürücüsüyle açar")
        self.word_open_btn.clicked.connect(self.open_in_ms_word)
        btn_row.addWidget(self.word_open_btn)

        opt_layout.addLayout(btn_row)

        layout.addWidget(opt_card)
        layout.addStretch()

    def open_pdf(self):
        fpath, _ = QFileDialog.getOpenFileName(
            self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if fpath:
            self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if os.path.exists(fpath):
            self.current_pdf_path = fpath
            self.file_label.setText(f"{os.path.basename(fpath)}")
            self.file_label.setStyleSheet("color: #4CAF50; font-weight: bold;")

    def _find_ms_word_exe(self):
        if winreg is not None:
            for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    with winreg.OpenKey(root, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Winword.exe") as k:
                        val, _ = winreg.QueryValueEx(k, "")
                        if val and os.path.exists(val):
                            return val
                except OSError:
                    pass
        for base in (os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", "")):
            if not base:
                continue
            for rel in (
                r"Microsoft Office\root\Office16\WINWORD.EXE",
                r"Microsoft Office\Office16\WINWORD.EXE",
                r"Microsoft Office\Office15\WINWORD.EXE",
            ):
                cand = os.path.join(base, rel)
                if os.path.exists(cand):
                    return cand
        return None

    def open_in_ms_word(self):
        if not self.current_pdf_path or not os.path.exists(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        if sys.platform == "darwin":
            try:
                subprocess.Popen(["open", "-a", "Microsoft Word", os.path.abspath(self.current_pdf_path)])
                self.status_callback("PDF Microsoft Word ile açıldı.")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Microsoft Word başlatılamadı:\n{str(e)}")
            return
        word_exe = self._find_ms_word_exe()
        if not word_exe:
            QMessageBox.information(
                self,
                "Microsoft Word Bulunamadı",
                "Bu bilgisayarda Microsoft Word kurulu görünmüyor.\n"
                "Yukarıdaki 'Şimdi Dönüştür' butonu ile çevrimdışı .docx dönüştürmeyi kullanabilirsiniz."
            )
            return
        try:
            subprocess.Popen([word_exe, os.path.abspath(self.current_pdf_path)])
            self.status_callback("PDF Microsoft Word ile açıldı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Microsoft Word başlatılamadı:\n{str(e)}")

    def _convert_to_clean_docx(self, pdf_path, save_path):
        """High-quality offline PyMuPDF + python-docx converter: clean editable paragraphs, real tables, styles & images."""
        from docx.shared import Pt, RGBColor, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = fitz.open(pdf_path)
        try:
            word_doc = docx.Document()
            # Standard clean A4 margins
            for sec in word_doc.sections:
                sec.top_margin = Inches(0.75)
                sec.bottom_margin = Inches(0.75)
                sec.left_margin = Inches(0.75)
                sec.right_margin = Inches(0.75)

            # Estimate body font size across first 5 pages
            all_sizes = []
            for p_i in range(min(len(doc), 5)):
                for b in doc[p_i].get_text("dict").get("blocks", []):
                    if b.get("type") == 0:
                        for l in b.get("lines", []):
                            for s in l.get("spans", []):
                                if s.get("text", "").strip():
                                    all_sizes.append(round(float(s.get("size", 11.0)), 1))
            body_size = sorted(all_sizes)[len(all_sizes) // 2] if all_sizes else 11.0

            for page_idx, page in enumerate(doc):
                if page_idx > 0:
                    word_doc.add_page_break()

                raw_txt = page.get_text()
                has_pct, has_semi = detect_page_broken_cmap(raw_txt)

                # 1. Detect real tables (must have at least 2 non-empty columns so cover banners aren't misread as tables)
                table_items = []
                table_rects = []
                try:
                    tabs = page.find_tables()
                    for tb in (tabs.tables if tabs else []):
                        rows = tb.extract()
                        if not rows or len(rows) < 2:
                            continue
                        n_cols = max(len(r) for r in rows)
                        non_empty_cols = sum(
                            1 for c_i in range(n_cols)
                            if any(c_i < len(r) and r[c_i] and str(r[c_i]).strip() for r in rows)
                        )
                        if non_empty_cols >= 2:
                            tb_rect = fitz.Rect(tb.bbox)
                            table_rects.append(tb_rect)
                            table_items.append((tb_rect.y0, "table", rows))
                except Exception:
                    pass

                # 2. Collect text blocks (outside tables) and embedded images sorted by Y coordinate
                elements = list(table_items)
                page_dict = page.get_text("dict")
                for b in page_dict.get("blocks", []):
                    btype = b.get("type")
                    brect = fitz.Rect(b["bbox"])
                    if btype == 0:
                        # Skip text blocks that fall inside detected tables
                        if any(brect.intersects(tr) and (brect & tr).get_area() > brect.get_area() * 0.45 for tr in table_rects):
                            continue
                        elements.append((brect.y0, "text", b))
                    elif btype == 1:
                        img_bytes = b.get("image")
                        if img_bytes and brect.width >= 36 and brect.height >= 36:
                            elements.append((brect.y0, "image", (img_bytes, brect.width)))

                elements.sort(key=lambda e: e[0])

                for _, kind, payload in elements:
                    if kind == "table":
                        rows = payload
                        n_cols = max(len(r) for r in rows)
                        if n_cols <= 0:
                            continue
                        wtbl = word_doc.add_table(rows=len(rows), cols=n_cols)
                        wtbl.style = "Table Grid"
                        for r_i, row in enumerate(rows):
                            for c_i in range(n_cols):
                                val = row[c_i] if c_i < len(row) and row[c_i] is not None else ""
                                val = repair_corrupted_pdf_text(str(val).strip(), has_pct, has_semi)
                                cell = wtbl.cell(r_i, c_i)
                                cell.text = val
                                if r_i == 0:
                                    for p in cell.paragraphs:
                                        for run in p.runs:
                                            run.bold = True
                    elif kind == "image":
                        img_bytes, w_pt = payload
                        try:
                            w_in = min(6.2, max(0.8, w_pt / 72.0))
                            word_doc.add_picture(io.BytesIO(img_bytes), width=Inches(w_in))
                        except Exception:
                            pass
                    elif kind == "text":
                        b = payload
                        lines = b.get("lines", [])
                        if not lines:
                            continue
                        # Determine max font size in block to detect headings
                        blk_sizes = [float(s.get("size", body_size)) for l in lines for s in l.get("spans", []) if s.get("text", "").strip()]
                        max_sz = max(blk_sizes) if blk_sizes else body_size
                        para = word_doc.add_paragraph()
                        para.paragraph_format.space_before = Pt(6 if max_sz >= body_size * 1.2 else 2)
                        para.paragraph_format.space_after = Pt(4)

                        for l_idx, l in enumerate(lines):
                            if l_idx > 0:
                                para.add_run(" ")
                            for s in l.get("spans", []):
                                raw_s = s.get("text", "")
                                if not raw_s:
                                    continue
                                txt = repair_corrupted_pdf_text(raw_s, has_pct, has_semi)
                                run = para.add_run(txt)
                                sz = float(s.get("size", body_size))
                                run.font.size = Pt(max(7.0, min(36.0, sz)))
                                flags = int(s.get("flags", 0))
                                fname = str(s.get("font", "")).lower()
                                run.bold = bool(flags & 16) or ("bold" in fname)
                                run.italic = bool(flags & 2) or ("italic" in fname) or ("oblique" in fname)
                                c = int(s.get("color", 0))
                                r_c, g_c, b_c = (c >> 16) & 255, (c >> 8) & 255, c & 255
                                if (r_c, g_c, b_c) != (0, 0, 0) and (r_c + g_c + b_c) < 720:
                                    run.font.color.rgb = RGBColor(r_c, g_c, b_c)

            word_doc.save(save_path)
        finally:
            doc.close()

    def _repair_docx_turkish_text(self, docx_path, pdf_path):
        """Post-process pdf2docx output to repair broken macOS/Turkish CMap glyphs if detected."""
        if not PYTHON_DOCX_AVAILABLE:
            return
        try:
            src = fitz.open(pdf_path)
            sample = "\n".join(src[i].get_text() for i in range(min(len(src), 5)))
            src.close()
            has_pct, has_semi = detect_page_broken_cmap(sample)
            if not has_pct and not has_semi:
                return
            wdoc = docx.Document(docx_path)
            for p in wdoc.paragraphs:
                for run in p.runs:
                    if run.text:
                        run.text = repair_corrupted_pdf_text(run.text, has_pct, has_semi)
            for tbl in wdoc.tables:
                for row in tbl.rows:
                    for cell in row.cells:
                        for p in cell.paragraphs:
                            for run in p.runs:
                                if run.text:
                                    run.text = repair_corrupted_pdf_text(run.text, has_pct, has_semi)
            wdoc.save(docx_path)
        except Exception:
            pass

    def convert_pdf(self):
        if not self.current_pdf_path or not os.path.exists(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen önce dönüştürülecek bir PDF dosyası seçin.")
            return

        fmt_idx = self.fmt_combo.currentIndex()
        fname_no_ext = os.path.splitext(os.path.basename(self.current_pdf_path))[0]

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(20)
        QApplication.processEvents()

        try:
            if fmt_idx == 0:  # Word — Sayfa Düzeni Korumalı (.docx) [Önerilen]
                save_path, _ = QFileDialog.getSaveFileName(
                    self, "Word Belgesi Kaydet", f"{fname_no_ext}.docx", "Microsoft Word (*.docx)"
                )
                if not save_path:
                    self.progress_bar.setVisible(False)
                    return

                self.progress_bar.setValue(50)
                QApplication.processEvents()

                if PDF2DOCX_AVAILABLE:
                    cv = Pdf2DocxConverter(self.current_pdf_path)
                    cv.convert(
                        save_path,
                        parse_lattice_table=True,
                        parse_stream_table=True,
                        delete_end_line_hyphen=True,
                        line_separate_threshold=5,
                    )
                    cv.close()
                    self._repair_docx_turkish_text(save_path, self.current_pdf_path)
                else:
                    self._convert_to_clean_docx(self.current_pdf_path, save_path)

            elif fmt_idx == 1:  # Word — Sadece Temiz Metin & Tablo (.docx)
                save_path, _ = QFileDialog.getSaveFileName(
                    self, "Word Belgesi Kaydet", f"{fname_no_ext}.docx", "Microsoft Word (*.docx)"
                )
                if not save_path:
                    self.progress_bar.setVisible(False)
                    return

                self.progress_bar.setValue(50)
                QApplication.processEvents()
                self._convert_to_clean_docx(self.current_pdf_path, save_path)

            elif fmt_idx == 2:  # Excel (.xlsx) — real tables into columns!
                save_path, _ = QFileDialog.getSaveFileName(
                    self, "Excel Tablosu Kaydet", f"{fname_no_ext}.xlsx", "Microsoft Excel (*.xlsx)"
                )
                if not save_path:
                    self.progress_bar.setVisible(False)
                    return

                self.progress_bar.setValue(50)
                QApplication.processEvents()

                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "PDF Verileri"

                doc = fitz.open(self.current_pdf_path)
                row_idx = 1
                for page_num, page in enumerate(doc):
                    raw_txt = page.get_text()
                    has_pct, has_semi = detect_page_broken_cmap(raw_txt)
                    ws.cell(row=row_idx, column=1, value=f"--- Sayfa {page_num + 1} ---")
                    row_idx += 1
                    extracted_any_table = False
                    try:
                        tabs = page.find_tables()
                        for tb in (tabs.tables if tabs else []):
                            rows = tb.extract()
                            if rows:
                                extracted_any_table = True
                                for r in rows:
                                    for c_i, val in enumerate(r):
                                        if val is not None and str(val).strip():
                                            ws.cell(row=row_idx, column=c_i + 1, value=repair_corrupted_pdf_text(str(val).strip(), has_pct, has_semi))
                                    row_idx += 1
                                row_idx += 1
                    except Exception:
                        pass
                    if not extracted_any_table:
                        for line in raw_txt.splitlines():
                            if line.strip():
                                ws.cell(row=row_idx, column=1, value=repair_corrupted_pdf_text(line.strip(), has_pct, has_semi))
                                row_idx += 1

                wb.save(save_path)
                doc.close()

            elif fmt_idx == 3:  # Resim (.png)
                out_dir = QFileDialog.getExistingDirectory(self, "Resimlerin Kaydedileceği Klasörü Seçin")
                if not out_dir:
                    self.progress_bar.setVisible(False)
                    return

                doc = fitz.open(self.current_pdf_path)
                for page_idx in range(len(doc)):
                    page = doc[page_idx]
                    pix = page.get_pixmap(dpi=200)
                    img_path = os.path.join(out_dir, f"{fname_no_ext}_Sayfa_{page_idx + 1}.png")
                    pix.save(img_path)

                doc.close()
                save_path = out_dir

            elif fmt_idx == 4:  # Metin (.txt)
                save_path, _ = QFileDialog.getSaveFileName(
                    self, "Metin Dosyası Kaydet", f"{fname_no_ext}.txt", "Metin Dosyası (*.txt)"
                )
                if not save_path:
                    self.progress_bar.setVisible(False)
                    return

                doc = fitz.open(self.current_pdf_path)
                with open(save_path, "w", encoding="utf-8") as f:
                    for page_idx, page in enumerate(doc):
                        raw_txt = page.get_text()
                        has_pct, has_semi = detect_page_broken_cmap(raw_txt)
                        f.write(f"--- Sayfa {page_idx + 1} ---\n")
                        f.write(repair_corrupted_pdf_text(raw_txt, has_pct, has_semi) + "\n\n")
                doc.close()

            self.progress_bar.setValue(100)
            QMessageBox.information(
                self, "Başarılı", f"Dönüştürme işlemi başarıyla tamamlandı!\n\nKonum: {save_path}"
            )
            self.status_callback(f"Dönüştürüldü: {save_path}")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dönüştürme sırasında hata oluştu:\n{str(e)}")
        finally:
            self.progress_bar.setVisible(False)


# --------------------------------------------------------------------------
# TAB 5: OCR METİN TANIMA
# --------------------------------------------------------------------------
_WIN_OCR_PS_SCRIPT = r"""
param([string]$ImgPath, [string]$LangTag)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType=WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($WinRtTask, $ResultType) {
    $netTask = $asTaskGeneric.MakeGenericMethod($ResultType).Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    return $netTask.Result
}

$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ImgPath)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])

$engine = $null
if ($LangTag -and $LangTag -ne "auto") {
    $langObj = New-Object Windows.Globalization.Language($LangTag)
    if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($langObj)) {
        $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($langObj)
    }
}
if ($null -eq $engine) {
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
}
if ($null -eq $engine) {
    $avail = [Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages
    if ($avail.Count -gt 0) {
        $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($avail[0])
    }
}
if ($null -eq $engine) {
    Write-Output '{"error":"Windows OCR motoru bulunamadi"}'
    exit 0
}

$res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
$wordsOut = @()
foreach ($line in $res.Lines) {
    foreach ($w in $line.Words) {
        $r = $w.BoundingRect
        $wordsOut += @{ text=$w.Text; x=$r.X; y=$r.Y; w=$r.Width; h=$r.Height }
    }
}
$linesOut = @()
foreach ($line in $res.Lines) { $linesOut += $line.Text }
$obj = @{ text=($linesOut -join "`n"); words=$wordsOut; img_w=$bitmap.PixelWidth; img_h=$bitmap.PixelHeight }
$obj | ConvertTo-Json -Compress -Depth 4
"""


_MAC_OCR_SWIFT_SCRIPT = r'''
import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
if args.count < 2 {
    print("{\"error\":\"Missing image path\"}")
    exit(0)
}
let imgPath = args[1]
let langArg = args.count >= 3 ? args[2] : "tr"

guard let nsImg = NSImage(contentsOfFile: imgPath),
      let tiffData = nsImg.tiffRepresentation,
      let bitmap = NSBitmapImageRep(data: tiffData),
      let cgImg = bitmap.cgImage else {
    print("{\"error\":\"Gorsel okunamadi\"}")
    exit(0)
}

let imgW = Double(cgImg.width)
let imgH = Double(cgImg.height)
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
req.usesLanguageCorrection = true
if langArg == "en-US" {
    req.recognitionLanguages = ["en-US", "tr-TR"]
} else if langArg == "tr" {
    req.recognitionLanguages = ["tr-TR", "en-US"]
} else {
    req.automaticallyDetectsLanguage = true
}

let handler = VNImageRequestHandler(cgImage: cgImg, options: [:])
do {
    try handler.perform([req])
    let obs = req.results ?? []
    var lines: [String] = []
    var wordsOut: [[String: Any]] = []
    for item in obs {
        guard let top = item.topCandidates(1).first else { continue }
        let lineText = top.string
        lines.append(lineText)
        let parts = lineText.split(separator: " ")
        var searchStart = lineText.startIndex
        for part in parts {
            let wordStr = String(part)
            if let r = lineText.range(of: wordStr, range: searchStart..<lineText.endIndex) {
                searchStart = r.upperBound
                if let boxObs = try? top.boundingBox(for: r) {
                    let bb = boxObs.boundingBox
                    let x = bb.origin.x * imgW
                    let y = (1.0 - bb.origin.y - bb.size.height) * imgH
                    let w = bb.size.width * imgW
                    let h = bb.size.height * imgH
                    wordsOut.append(["t": wordStr, "x": x, "y": y, "w": w, "h": h])
                }
            }
        }
    }
    let result: [String: Any] = [
        "text": lines.joined(separator: "\n"),
        "words": wordsOut,
        "img_w": Int(imgW),
        "img_h": Int(imgH)
    ]
    let jsonData = try JSONSerialization.data(withJSONObject: result, options: [])
    if let jsonStr = String(data: jsonData, encoding: .utf8) {
        print(jsonStr)
    }
} catch {
    print("{\"error\":\"Apple Vision OCR hatasi: \\(error.localizedDescription)\"}")
}
'''


class WindowsOcrThread(QThread):
    progress = pyqtSignal(int, str)
    finished_ocr = pyqtSignal(bool, str, list)  # success, full_text_or_err, pages_data

    def __init__(self, pdf_path, lang_tag="tr"):
        super().__init__()
        self.pdf_path = pdf_path
        self.lang_tag = lang_tag
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        if sys.platform not in ("win32", "darwin"):
            self.finished_ocr.emit(
                False,
                "Taranmış görüntü OCR motoru Windows (WinRT OCR) ve macOS (Apple Vision OCR) üzerinde desteklenir. "
                "Dijital PDF metinleri için 'Dijital Metni Çıkar' butonunu kullanabilirsiniz.",
                [],
            )
            return
        script_file = None
        img_file = None
        doc = None
        try:
            tmp_dir = tempfile.gettempdir()
            img_file = os.path.join(tmp_dir, f"pdf_studyo_ocr_page_{os.getpid()}.png")
            if sys.platform == "win32":
                script_file = os.path.join(tmp_dir, f"pdf_studyo_ocr_{os.getpid()}.ps1")
                with open(script_file, "w", encoding="utf-8") as f:
                    f.write(_WIN_OCR_PS_SCRIPT)
                engine_label = "Windows OCR"
            else:
                script_file = os.path.join(tmp_dir, f"pdf_studyo_ocr_{os.getpid()}.swift")
                with open(script_file, "w", encoding="utf-8") as f:
                    f.write(_MAC_OCR_SWIFT_SCRIPT)
                engine_label = "Apple Vision OCR"

            doc = fitz.open(self.pdf_path)
            total = len(doc)
            all_texts = []
            pages_data = []
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

            for i in range(total):
                if self._cancelled:
                    self.finished_ocr.emit(False, "OCR işlemi iptal edildi.", [])
                    return
                self.progress.emit(int((i / max(1, total)) * 100), f"Sayfa {i + 1} / {total} taranıyor ({engine_label})...")
                page = doc[i]
                pix = page.get_pixmap(dpi=200, alpha=False)
                pix.save(img_file)

                if sys.platform == "win32":
                    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script_file, "-ImgPath", img_file, "-LangTag", self.lang_tag]
                else:
                    cmd = ["/usr/bin/swift", script_file, img_file, self.lang_tag]

                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    creationflags=creation_flags,
                    timeout=90,
                )
                raw_out = (proc.stdout or "").strip()
                json_start = raw_out.find("{")
                if json_start >= 0:
                    data = json.loads(raw_out[json_start:])
                else:
                    data = {"text": "", "words": [], "img_w": pix.width, "img_h": pix.height}

                if "error" in data:
                    self.finished_ocr.emit(False, data["error"], [])
                    return

                pg_txt = data.get("text", "")
                all_texts.append(f"--- Sayfa {i + 1} ---\n{pg_txt}")
                pages_data.append({
                    "page_idx": i,
                    "words": data.get("words", []),
                    "img_w": data.get("img_w", pix.width),
                    "img_h": data.get("img_h", pix.height),
                })

            self.progress.emit(100, "OCR tamamlandı!")
            self.finished_ocr.emit(True, "\n\n".join(all_texts), pages_data)
        except Exception as e:
            self.finished_ocr.emit(False, str(e), [])
        finally:
            if doc is not None:
                try:
                    doc.close()
                except Exception:
                    pass
            for tmp_p in (script_file, img_file):
                try:
                    if tmp_p and os.path.exists(tmp_p):
                        os.remove(tmp_p)
                except Exception:
                    pass


class OcrTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.last_ocr_pages = []
        self.ocr_thread = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header_card = QFrame()
        header_card.setObjectName("cleanCard")
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(14, 12, 14, 12)

        title_box = QVBoxLayout()
        title = QLabel("OCR Metin Tanıma & Aranabilir PDF")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        desc = QLabel("Dijital veya taranmış/fotoğraf PDF belgelerindeki metinleri Windows'un yerleşik ücretsiz OCR motoruyla okuyun ve aranabilir PDF'e dönüştürün.")
        desc.setStyleSheet("color: #999999; font-size: 12px;")
        desc.setWordWrap(True)
        title_box.addWidget(title)
        title_box.addWidget(desc)
        header_layout.addLayout(title_box)
        header_layout.addStretch()

        layout.addWidget(header_card)

        ctrl_bar = QFrame()
        ctrl_bar.setObjectName("cleanCard")
        ctrl_vbox = QVBoxLayout(ctrl_bar)
        ctrl_vbox.setContentsMargins(14, 10, 14, 10)
        ctrl_vbox.setSpacing(8)

        ctrl_r1 = QHBoxLayout()
        ctrl_r1.setSpacing(8)
        open_btn = QPushButton("Farklı PDF Seç")
        open_btn.setObjectName("neutralBtn")
        open_btn.clicked.connect(self.open_pdf)
        ctrl_r1.addWidget(open_btn)

        self.file_label = QLabel("Açık PDF otomatik işlenir. Farklı bir PDF seçebilirsiniz.")
        self.file_label.setStyleSheet("font-weight: bold; color: #AAAAAA; margin-left: 6px;")
        ctrl_r1.addWidget(self.file_label, stretch=1)
        ctrl_vbox.addLayout(ctrl_r1)

        ctrl_r2 = QHBoxLayout()
        ctrl_r2.setSpacing(8)
        ctrl_r2.addWidget(QLabel("OCR Dili:"))
        self.ocr_lang_combo = QComboBox()
        self.ocr_lang_combo.addItems(["Türkçe (tr)", "İngilizce (en-US)", "Otomatik"])
        ctrl_r2.addWidget(self.ocr_lang_combo)
        ctrl_r2.addStretch()

        extract_btn = QPushButton("Dijital Metni Çıkar")
        extract_btn.setObjectName("neutralBtn")
        extract_btn.clicked.connect(self.extract_text)
        ctrl_r2.addWidget(extract_btn)

        self.scan_ocr_btn = QPushButton("Taranmış OCR Başlat")
        self.scan_ocr_btn.setObjectName("primaryRedBtn")
        self.scan_ocr_btn.clicked.connect(self.run_scanned_ocr)
        ctrl_r2.addWidget(self.scan_ocr_btn)

        self.cancel_ocr_btn = QPushButton("İptal")
        self.cancel_ocr_btn.setObjectName("neutralBtn")
        self.cancel_ocr_btn.setVisible(False)
        self.cancel_ocr_btn.clicked.connect(self.cancel_ocr)
        ctrl_r2.addWidget(self.cancel_ocr_btn)

        ctrl_vbox.addLayout(ctrl_r2)
        layout.addWidget(ctrl_bar)

        self.ocr_progress = QProgressBar()
        self.ocr_progress.setValue(0)
        self.ocr_progress.setVisible(False)
        layout.addWidget(self.ocr_progress)

        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("PDF metinleri veya taranmış OCR çıktısı burada görüntülenecektir...")
        layout.addWidget(self.text_area)

        bottom_bar = QHBoxLayout()
        copy_btn = QPushButton("Metni Kopyala")
        copy_btn.setObjectName("neutralBtn")
        copy_btn.clicked.connect(self.copy_text)
        bottom_bar.addWidget(copy_btn)

        save_txt_btn = QPushButton("TXT Olarak Kaydet")
        save_txt_btn.setObjectName("neutralBtn")
        save_txt_btn.clicked.connect(self.save_txt)
        bottom_bar.addWidget(save_txt_btn)

        self.save_searchable_btn = QPushButton("Aranabilir PDF Olarak Kaydet")
        self.save_searchable_btn.setObjectName("primaryRedBtn")
        self.save_searchable_btn.setEnabled(False)
        self.save_searchable_btn.clicked.connect(self.save_searchable_pdf)
        bottom_bar.addWidget(self.save_searchable_btn)

        bottom_bar.addStretch()
        layout.addLayout(bottom_bar)

    def open_pdf(self):
        fpath, _ = QFileDialog.getOpenFileName(
            self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if fpath:
            self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if os.path.exists(fpath):
            if self.ocr_thread and self.ocr_thread.isRunning():
                self.ocr_thread.cancel()
                self.ocr_thread.wait(1500)
            self.current_pdf_path = fpath
            self.last_ocr_pages = []
            self.save_searchable_btn.setEnabled(False)
            self.file_label.setText(f"{os.path.basename(fpath)}")

    def extract_text(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası açın.")
            return

        try:
            doc = fitz.open(self.current_pdf_path)
            extracted_text = []

            for page_idx in range(len(doc)):
                page = doc[page_idx]
                text = repair_corrupted_pdf_text(page.get_text())
                extracted_text.append(f"--- Sayfa {page_idx + 1} ---\n" + text)

            doc.close()
            full_text = "\n\n".join(extracted_text)
            self.text_area.setPlainText(full_text)
            self.status_callback("Dijital metin çıkarıldı.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Metin tanıma sırasında hata oluştu:\n{str(e)}")

    def run_scanned_ocr(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        if self.ocr_thread and self.ocr_thread.isRunning():
            return

        lang_map = {0: "tr", 1: "en-US", 2: "auto"}
        lang_tag = lang_map.get(self.ocr_lang_combo.currentIndex(), "tr")
        self.scan_ocr_btn.setEnabled(False)
        self.save_searchable_btn.setEnabled(False)
        self.cancel_ocr_btn.setVisible(True)
        self.ocr_progress.setValue(0)
        self.ocr_progress.setVisible(True)
        self.text_area.setPlainText("Windows yerleşik OCR motoru çalışıyor, lütfen bekleyin...")

        self.ocr_thread = WindowsOcrThread(self.current_pdf_path, lang_tag=lang_tag)
        self.ocr_thread.progress.connect(self._on_ocr_progress)
        self.ocr_thread.finished_ocr.connect(self._on_ocr_finished)
        self.ocr_thread.start()

    def _on_ocr_progress(self, val, msg):
        self.ocr_progress.setValue(val)
        self.status_callback(msg)

    def cancel_ocr(self):
        if self.ocr_thread and self.ocr_thread.isRunning():
            self.ocr_thread.cancel()
            self.cancel_ocr_btn.setEnabled(False)
            self.status_callback("OCR iptal ediliyor...")

    def _on_ocr_finished(self, ok, result_text, pages_data):
        self.scan_ocr_btn.setEnabled(True)
        self.cancel_ocr_btn.setVisible(False)
        self.cancel_ocr_btn.setEnabled(True)
        self.ocr_progress.setVisible(False)
        if ok:
            self.text_area.setPlainText(result_text)
            self.last_ocr_pages = pages_data
            self.save_searchable_btn.setEnabled(bool(pages_data))
            self.status_callback("Taranmış belge OCR işlemi tamamlandı!")
        else:
            self.text_area.setPlainText("")
            QMessageBox.critical(self, "OCR Hatası", f"OCR işlemi sırasında hata oluştu:\n{result_text}")

    def save_searchable_pdf(self):
        if not self.current_pdf_path or not self.last_ocr_pages:
            return
        base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
        save_path, _ = QFileDialog.getSaveFileName(self, "Aranabilir PDF Kaydet", f"{base}_aranabilir.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return
        try:
            doc = fitz.open(self.current_pdf_path)
            font_file = resolve_windows_font_file("Arial")
            for pdata in self.last_ocr_pages:
                p_idx = pdata["page_idx"]
                if p_idx >= len(doc):
                    continue
                page = doc[p_idx]
                if font_file:
                    page.insert_font(fontname="F_ocr", fontfile=font_file)
                    fname = "F_ocr"
                else:
                    fname = "helv"
                sx = page.rect.width / max(1.0, float(pdata["img_w"]))
                sy = page.rect.height / max(1.0, float(pdata["img_h"]))
                for w in pdata["words"]:
                    wtxt = w.get("text", "")
                    if not wtxt:
                        continue
                    x = float(w["x"]) * sx
                    y = float(w["y"]) * sy
                    h = max(4.0, float(w["h"]) * sy)
                    # render_mode=3 = invisible searchable text layer aligned directly over scanned words!
                    page.insert_text(
                        fitz.Point(x, y + h * 0.82),
                        wtxt,
                        fontname=fname,
                        fontsize=max(4.0, h * 0.85),
                        render_mode=3,
                        overlay=True,
                    )
            doc.save(save_path, garbage=4, deflate=True)
            doc.close()
            self.status_callback(f"Aranabilir PDF kaydedildi: {save_path}")
            QMessageBox.information(self, "Başarılı", f"Aranabilir PDF (Ctrl+F & Ctrl+C destekli) kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Aranabilir PDF kaydedilirken hata:\n{str(e)}")

    def copy_text(self):
        text = self.text_area.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.status_callback("Metin panoya kopyalandı!")

    def save_txt(self):
        text = self.text_area.toPlainText()
        if not text:
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Metni Kaydet", "Okunan_Metinler.txt", "Metin Dosyası (*.txt)"
        )
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(text)


# --------------------------------------------------------------------------
# MAIN WINDOW WITH HIGH-DPI DPI RATIO & SMOOTH WINDOW SNAP ASSIST
# --------------------------------------------------------------------------
class PdfCompressorThread(QThread):
    progress = pyqtSignal(int)
    finished_compress = pyqtSignal(bool, str, str)  # success, message, new_file_path
    
    def __init__(self, input_path, output_path, compression_level):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.compression_level = compression_level # 0: Lossless, 1: Lossy
        self.is_cancelled = False
        
    def cancel(self):
        self.is_cancelled = True
        
    def run(self):
        doc = None
        new_doc = None
        try:
            doc = fitz.open(self.input_path)
            if doc.needs_pass:
                self.finished_compress.emit(False, "Bu PDF şifreli. Önce Güvenlik sekmesinden şifresini kaldırın.", "")
                return
            total_pages = len(doc)
            
            if self.compression_level == 0: # Kayıpsız
                self.progress.emit(50)
                if self.is_cancelled:
                    self.finished_compress.emit(False, "İşlem iptal edildi.", "")
                    return
                doc.save(self.output_path, garbage=4, deflate=True, clean=True)
                self.progress.emit(100)
            else: # Kayıplı
                new_doc = fitz.open()
                for i in range(total_pages):
                    if self.is_cancelled:
                        self.finished_compress.emit(False, "İşlem iptal edildi.", "")
                        return
                    page = doc[i]
                    # Render page to low dpi image
                    pix = page.get_pixmap(dpi=150, alpha=False)
                    img_bytes = pix.tobytes("jpeg", 60) # quality 60
                    
                    new_page = new_doc.new_page(width=page.rect.width, height=page.rect.height)
                    new_page.insert_image(new_page.rect, stream=img_bytes)
                    self.progress.emit(int(((i + 1) / total_pages) * 90))
                    
                if self.is_cancelled:
                    self.finished_compress.emit(False, "İşlem iptal edildi.", "")
                    return
                new_doc.save(self.output_path, garbage=4, deflate=True)
                self.progress.emit(100)
                
            self.finished_compress.emit(True, "Sıkıştırma tamamlandı.", self.output_path)
        except Exception as e:
            self.finished_compress.emit(False, f"Hata oluştu: {str(e)}", "")
        finally:
            if new_doc is not None:
                try:
                    new_doc.close()
                except Exception:
                    pass
            if doc is not None:
                try:
                    doc.close()
                except Exception:
                    pass


class PdfCompressorTab(QWidget):
    status_updated = pyqtSignal(str)
    
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.input_file = ""
        self.compress_thread = None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)
        
        title = QLabel("PDF Sıkıştırıcı")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)
        
        desc = QLabel("Büyük boyutlu PDF dosyalarınızı optimize edin ve küçültün.")
        desc.setStyleSheet("color: #999999; font-size: 12px;")
        layout.addWidget(desc)
        
        # File selection area
        file_frame = QFrame()
        file_frame.setObjectName("cleanCard")
        f_layout = QVBoxLayout(file_frame)
        f_layout.setContentsMargins(20, 20, 20, 20)
        
        self.lbl_selected_file = QLabel("Henüz bir dosya seçilmedi")
        self.lbl_selected_file.setStyleSheet("color: #DDDDDD; font-size: 14px;")
        f_layout.addWidget(self.lbl_selected_file)
        
        self.lbl_file_size = QLabel("")
        self.lbl_file_size.setStyleSheet("color: #888888; font-size: 12px;")
        f_layout.addWidget(self.lbl_file_size)
        
        btn_select = QPushButton("PDF Dosyası Seç")
        btn_select.setObjectName("sleekPrimaryBtn")
        btn_select.setFixedWidth(200)
        btn_select.clicked.connect(self.select_file)
        f_layout.addWidget(btn_select)
        
        layout.addWidget(file_frame)
        
        # Options area
        opt_frame = QFrame()
        opt_frame.setObjectName("cleanCard")
        o_layout = QVBoxLayout(opt_frame)
        o_layout.setContentsMargins(20, 20, 20, 20)
        
        opt_title = QLabel("Sıkıştırma Seçenekleri")
        opt_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF; margin-bottom: 10px;")
        o_layout.addWidget(opt_title)
        

        self.opt_group = QButtonGroup(self)
        
        self.rb_lossless = QRadioButton("Standart (Kayıpsız) - Metinler ve kalite bozulmaz, arka plan verileri temizlenir.")
        self.rb_lossless.setStyleSheet("color: #DDDDDD; font-size: 13px;")
        self.rb_lossless.setChecked(True)
        self.opt_group.addButton(self.rb_lossless, 0)
        o_layout.addWidget(self.rb_lossless)
        
        self.rb_lossy = QRadioButton("Yüksek (Kayıplı) - Sayfalar resme dönüştürülür, dosya boyutu inanılmaz düşer (Metin seçilemez olur).")
        self.rb_lossy.setStyleSheet("color: #DDDDDD; font-size: 13px; margin-top: 5px;")
        self.opt_group.addButton(self.rb_lossy, 1)
        o_layout.addWidget(self.rb_lossy)
        
        layout.addWidget(opt_frame)
        
        # Action area
        action_box = QVBoxLayout()
        action_box.setSpacing(8)
        action_row = QHBoxLayout()
        self.btn_compress = QPushButton("Sıkıştır ve Kaydet")
        self.btn_compress.setObjectName("sleekPrimaryBtn")
        self.btn_compress.setFixedWidth(200)
        self.btn_compress.setEnabled(False)
        self.btn_compress.clicked.connect(self.compress_pdf)
        action_row.addWidget(self.btn_compress)
        action_row.addStretch()
        action_box.addLayout(action_row)

        warn = QLabel("Not: E-imzalı belgelerde sıkıştırma işlemi imzanın geçerliliğini bozabilir.")
        warn.setWordWrap(True)
        warn.setStyleSheet("color: #EF5350; font-size: 12px; font-weight: bold;")
        action_box.addWidget(warn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(False)
        action_box.addWidget(self.progress_bar)
        
        layout.addLayout(action_box)
        
        self.lbl_result = QLabel("")
        self.lbl_result.setStyleSheet("color: #4CAF50; font-size: 14px; margin-top: 10px;")
        self.lbl_result.setWordWrap(True)
        layout.addWidget(self.lbl_result)
        
        layout.addStretch()
        
    def open_pdf_by_path(self, fpath):
        if os.path.exists(fpath):
            self.input_file = fpath
            size_mb = os.path.getsize(fpath) / (1024 * 1024)
            self.lbl_selected_file.setText(os.path.basename(fpath))
            self.lbl_file_size.setText(f"Orijinal Boyut: {size_mb:.2f} MB")
            self.btn_compress.setEnabled(True)
            self.lbl_result.setText("")

    def select_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "PDF Seç", "", "PDF Dosyaları (*.pdf)")
        if path:
            self.input_file = path
            self.lbl_selected_file.setText(os.path.basename(path))
            size_mb = os.path.getsize(path) / (1024 * 1024)
            self.lbl_file_size.setText(f"Orijinal Boyut: {size_mb:.2f} MB")
            self.btn_compress.setEnabled(True)
            self.lbl_result.setText("")
            
    def compress_pdf(self):
        if not self.input_file: return
        
        default_out = os.path.splitext(self.input_file)[0] + "_sikistirilmis.pdf"
        output_path, _ = QFileDialog.getSaveFileName(self, "Farklı Kaydet", default_out, "PDF Dosyaları (*.pdf)")
        if not output_path: return
        if os.path.abspath(output_path) == os.path.abspath(self.input_file):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı veya konumu seçin.")
            return
        
        level = self.opt_group.checkedId()
        
        self.btn_compress.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.lbl_result.setText("Sıkıştırma işlemi devam ediyor, lütfen bekleyin...")
        self.status_callback("PDF Sıkıştırılıyor...")
        
        self.compress_thread = PdfCompressorThread(self.input_file, output_path, level)
        self.compress_thread.progress.connect(self.progress_bar.setValue)
        self.compress_thread.finished_compress.connect(self.on_compression_finished)
        self.compress_thread.start()
        
    def on_compression_finished(self, success, msg, output_path):
        self.progress_bar.setVisible(False)
        self.btn_compress.setEnabled(True)
        self.status_callback("Hazır")
        
        if success:
            orig_size = os.path.getsize(self.input_file)
            new_size = os.path.getsize(output_path)
            orig_mb = orig_size / (1024 * 1024)
            new_mb = new_size / (1024 * 1024)
            saved_pct = 0
            if orig_size > 0:
                saved_pct = ((orig_size - new_size) / orig_size) * 100
                
            self.lbl_result.setStyleSheet("color: #4CAF50; font-size: 14px; margin-top: 10px;")
            self.lbl_result.setText(f"İşlem Tamamlandı!\nYeni Boyut: {new_mb:.2f} MB (Tasarruf: %{saved_pct:.1f})")
        else:
            self.lbl_result.setStyleSheet("color: #D32F2F; font-size: 14px; margin-top: 10px;")
            self.lbl_result.setText(msg)



# --------------------------------------------------------------------------
# TAB 8: GÜVENLİK & GİZLİLİK (AES-256 ŞİFRELEME, KALICI SANSÜR, META VERİ)
# --------------------------------------------------------------------------
class PdfSecurityTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header = QLabel("Güvenlik & Gizlilik Merkezi")
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(header)

        sub = QLabel("AES-256 şifreleme, geri getirilemez kalıcı karartma (sansür) ve gizli meta veri temizleme — tamamen çevrimdışı.")
        sub.setStyleSheet("color: #999999; font-size: 12px;")
        layout.addWidget(sub)

        # File selector bar
        file_bar = QFrame()
        file_bar.setObjectName("cleanCard")
        fb_l = QHBoxLayout(file_bar)
        fb_l.setContentsMargins(14, 10, 14, 10)
        self.file_lbl = QLabel("Henüz PDF seçilmedi")
        self.file_lbl.setStyleSheet("font-weight: bold; color: #E2E2E2;")
        fb_l.addWidget(self.file_lbl, stretch=1)
        btn_pick = QPushButton("PDF Dosyası Seç")
        btn_pick.setObjectName("primaryRedBtn")
        btn_pick.clicked.connect(self.select_pdf)
        fb_l.addWidget(btn_pick)
        layout.addWidget(file_bar)

        # Sub-tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            "QTabWidget::pane { background-color: #1A1A1A; border: 1px solid #2C2C2C; border-radius: 6px; padding: 10px; }"
            "QTabBar::tab { background-color: #202020; color: #AAAAAA; padding: 8px 16px; border: none; font-size: 12px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; }"
            "QTabBar::tab:selected { background-color: #2A2A2A; color: #FFFFFF; font-weight: bold; border-bottom: 2px solid #D32F2F; }"
        )

        self._build_encrypt_tab()
        self._build_redact_tab()
        self._build_metadata_tab()
        layout.addWidget(self.tabs, stretch=1)

    def _build_encrypt_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(14)

        # Protect Card
        prot_card = QFrame()
        prot_card.setObjectName("cleanCard")
        p_lay = QVBoxLayout(prot_card)
        p_lay.setContentsMargins(16, 14, 16, 14)
        p_lay.setSpacing(10)

        p_title = QLabel("🔒 PDF Şifrele (AES-256)")
        p_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        p_lay.addWidget(p_title)

        row_pw = QHBoxLayout()
        self.user_pw_edit = QLineEdit()
        self.user_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.user_pw_edit.setPlaceholderText("Açılış şifresi (Belgeyi açmak için istenir)")
        row_pw.addWidget(QLabel("Açılış Şifresi:"))
        row_pw.addWidget(self.user_pw_edit, stretch=1)

        self.owner_pw_edit = QLineEdit()
        self.owner_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.owner_pw_edit.setPlaceholderText("Yetki şifresi (İsteğe bağlı)")
        row_pw.addWidget(QLabel("Yetki Şifresi:"))
        row_pw.addWidget(self.owner_pw_edit, stretch=1)
        p_lay.addLayout(row_pw)

        perm_row = QHBoxLayout()
        self.chk_allow_print = QCheckBox("Yazdırmaya izin ver")
        self.chk_allow_print.setChecked(True)
        self.chk_allow_copy = QCheckBox("Metin kopyalamaya izin ver")
        self.chk_allow_copy.setChecked(False)
        self.chk_allow_mod = QCheckBox("Düzenlemeye izin ver")
        self.chk_allow_mod.setChecked(False)
        perm_row.addWidget(self.chk_allow_print)
        perm_row.addWidget(self.chk_allow_copy)
        perm_row.addWidget(self.chk_allow_mod)
        perm_row.addStretch()
        p_lay.addLayout(perm_row)

        btn_enc = QPushButton("AES-256 ile Şifrele ve Kaydet")
        btn_enc.setObjectName("primaryRedBtn")
        btn_enc.setFixedWidth(220)
        btn_enc.clicked.connect(self.encrypt_pdf)
        p_lay.addWidget(btn_enc)
        lay.addWidget(prot_card)

        # Unlock Card
        un_card = QFrame()
        un_card.setObjectName("cleanCard")
        u_lay = QVBoxLayout(un_card)
        u_lay.setContentsMargins(16, 14, 16, 14)
        u_lay.setSpacing(10)

        u_title = QLabel("🔓 PDF Şifresini Kaldır (Kilidi Aç)")
        u_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        u_lay.addWidget(u_title)

        u_row = QHBoxLayout()
        self.unlock_pw_edit = QLineEdit()
        self.unlock_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.unlock_pw_edit.setPlaceholderText("Mevcut PDF şifresini girin...")
        u_row.addWidget(QLabel("Mevcut Şifre:"))
        u_row.addWidget(self.unlock_pw_edit, stretch=1)
        btn_unlock = QPushButton("Şifreyi Kaldır ve Kaydet")
        btn_unlock.setObjectName("neutralBtn")
        btn_unlock.clicked.connect(self.unlock_pdf)
        u_row.addWidget(btn_unlock)
        u_lay.addLayout(u_row)
        lay.addWidget(un_card)
        lay.addStretch()

        self.tabs.addTab(w, "Şifrele / Kilit Aç")

    def _build_redact_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(10)

        info = QLabel(
            "Sansürlemek istediğiniz kelimeleri, isimleri veya numaraları her satıra bir tane olacak şekilde yazın.\n"
            "Kalıcı karartma işlemi bu bilgileri PDF dosyasının içinden geri getirilemez şekilde siler."
        )
        info.setStyleSheet("color: #BBBBBB; font-size: 12px;")
        lay.addWidget(info)

        self.redact_terms_edit = QTextEdit()
        self.redact_terms_edit.setPlaceholderText("Örnek:\nAhmet Yılmaz\n12345678901\nTR12 0001 ...")
        self.redact_terms_edit.setMaximumHeight(120)
        lay.addWidget(self.redact_terms_edit)

        preset_row = QHBoxLayout()
        preset_lbl = QLabel("Otomatik Desen Sansürü:")
        preset_lbl.setStyleSheet("font-weight: bold; color: #E2E2E2;")
        preset_row.addWidget(preset_lbl)
        self.chk_redact_tc = QCheckBox("T.C. Kimlik (11 Hane)")
        self.chk_redact_iban = QCheckBox("IBAN (TR...)")
        self.chk_redact_email = QCheckBox("E-posta")
        self.chk_redact_phone = QCheckBox("Telefon")
        for c in (self.chk_redact_tc, self.chk_redact_iban, self.chk_redact_email, self.chk_redact_phone):
            preset_row.addWidget(c)
        preset_row.addStretch()
        lay.addLayout(preset_row)

        act_row = QHBoxLayout()
        btn_scan = QPushButton("Eşleşmeleri Tara")
        btn_scan.setObjectName("neutralBtn")
        btn_scan.clicked.connect(self.preview_redactions)
        act_row.addWidget(btn_scan)

        btn_apply = QPushButton("Kalıcı Olarak Karart ve Kaydet")
        btn_apply.setObjectName("primaryRedBtn")
        btn_apply.clicked.connect(self.apply_permanent_redactions)
        act_row.addWidget(btn_apply)
        act_row.addStretch()
        lay.addLayout(act_row)

        self.redact_status_lbl = QLabel("")
        self.redact_status_lbl.setStyleSheet("color: #66BB6A; font-size: 12px;")
        self.redact_status_lbl.setWordWrap(True)
        lay.addWidget(self.redact_status_lbl)
        lay.addStretch()

        self.tabs.addTab(w, "Kalıcı Karartma (Sansür)")

    def _build_metadata_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(10)

        m_info = QLabel("Belgede gömülü olan yazar adı, yazılım/cihaz izi ve tarih bilgileri:")
        m_info.setStyleSheet("color: #BBBBBB; font-size: 12px;")
        lay.addWidget(m_info)

        self.meta_table = QTableWidget(0, 2)
        self.meta_table.setHorizontalHeaderLabels(["Alan", "Değer"])
        self.meta_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.meta_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.meta_table.verticalHeader().setVisible(False)
        self.meta_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        lay.addWidget(self.meta_table, stretch=1)

        btn_scrub = QPushButton("Tüm Gizli Meta Verileri Temizle ve Kaydet")
        btn_scrub.setObjectName("primaryRedBtn")
        btn_scrub.setFixedWidth(290)
        btn_scrub.clicked.connect(self.scrub_metadata)
        lay.addWidget(btn_scrub)

        self.tabs.addTab(w, "Meta Veri Temizleyici")

    def select_pdf(self):
        fpath, _ = QFileDialog.getOpenFileName(self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)")
        if fpath:
            self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if not os.path.exists(fpath):
            return
        self.current_pdf_path = fpath
        self.file_lbl.setText(f"{os.path.basename(fpath)}   ({os.path.dirname(fpath)})")
        self.refresh_metadata_table()

    def refresh_metadata_table(self):
        self.meta_table.setRowCount(0)
        if not self.current_pdf_path or not os.path.exists(self.current_pdf_path):
            return
        try:
            doc = fitz.open(self.current_pdf_path)
            if doc.is_encrypted:
                self.meta_table.setRowCount(1)
                self.meta_table.setItem(0, 0, QTableWidgetItem("Durum"))
                self.meta_table.setItem(0, 1, QTableWidgetItem("Bu PDF şifreli — meta verileri görmek için önce kilidi açın."))
                doc.close()
                return
            meta = doc.metadata or {}
            doc.close()
            labels = {
                "title": "Başlık (Title)",
                "author": "Yazar (Author)",
                "subject": "Konu (Subject)",
                "keywords": "Anahtar Kelimeler",
                "creator": "Oluşturan Program (Creator)",
                "producer": "PDF Üreticisi (Producer)",
                "creationDate": "Oluşturma Tarihi",
                "modDate": "Değiştirme Tarihi",
            }
            rows = [(labels.get(k, k), str(v)) for k, v in meta.items() if v]
            if not rows:
                rows = [("Durum", "Bu belgede gizli meta veri bulunmuyor (Temiz).")]
            self.meta_table.setRowCount(len(rows))
            for r_i, (k, v) in enumerate(rows):
                self.meta_table.setItem(r_i, 0, QTableWidgetItem(k))
                self.meta_table.setItem(r_i, 1, QTableWidgetItem(v))
        except Exception:
            pass

    def encrypt_pdf(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        user_pw = self.user_pw_edit.text()
        owner_pw = self.owner_pw_edit.text() or user_pw
        if not user_pw and not owner_pw:
            QMessageBox.warning(self, "Uyarı", "Lütfen en az bir şifre (Açılış veya Yetki şifresi) girin.")
            return

        base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
        save_path, _ = QFileDialog.getSaveFileName(self, "Şifreli PDF Kaydet", f"{base}_sifreli.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return

        try:
            perms = fitz.PDF_PERM_ACCESSIBILITY
            if self.chk_allow_print.isChecked():
                perms |= fitz.PDF_PERM_PRINT | fitz.PDF_PERM_PRINT_HQ
            if self.chk_allow_copy.isChecked():
                perms |= fitz.PDF_PERM_COPY
            if self.chk_allow_mod.isChecked():
                perms |= fitz.PDF_PERM_MODIFY | fitz.PDF_PERM_ANNOTATE | fitz.PDF_PERM_FORM

            doc = fitz.open(self.current_pdf_path)
            if doc.needs_pass:
                doc.close()
                QMessageBox.warning(self, "Şifreli Belge", "Bu PDF zaten şifreli. Önce 'Kilidi Aç' ile şifresini kaldırın.")
                return
            doc.save(
                save_path,
                encryption=fitz.PDF_ENCRYPT_AES_256,
                user_pw=user_pw,
                owner_pw=owner_pw,
                permissions=perms,
                garbage=4,
                deflate=True,
            )
            doc.close()
            self.status_callback(f"AES-256 şifreli PDF kaydedildi: {save_path}")
            QMessageBox.information(self, "Başarılı", f"PDF dosyası AES-256 ile şifrelendi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Şifreleme başarısız:\n{str(e)}")

    def unlock_pdf(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce şifreli bir PDF dosyası seçin.")
            return
        pw = self.unlock_pw_edit.text()
        try:
            doc = fitz.open(self.current_pdf_path)
            if doc.is_encrypted:
                if not doc.authenticate(pw):
                    doc.close()
                    QMessageBox.warning(self, "Hatalı Şifre", "Girilen şifre bu PDF dosyasını açamadı.")
                    return
            base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
            save_path, _ = QFileDialog.getSaveFileName(self, "Şifresiz PDF Kaydet", f"{base}_kilitsiz.pdf", "PDF Dosyası (*.pdf)")
            if not save_path:
                doc.close()
                return
            if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
                doc.close()
                QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
                return
            doc.save(save_path, encryption=fitz.PDF_ENCRYPT_NONE, garbage=4, deflate=True)
            doc.close()
            self.status_callback(f"PDF kilidi kaldırıldı: {save_path}")
            QMessageBox.information(self, "Başarılı", f"Şifre kaldırıldı ve kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Şifre kaldırılırken hata oluştu:\n{str(e)}")

    def _collect_redaction_matches(self, doc):
        terms = [ln.strip() for ln in self.redact_terms_edit.toPlainText().splitlines() if ln.strip()]
        patterns = []
        if self.chk_redact_tc.isChecked():
            patterns.append(r"\b[1-9][0-9]{10}\b")
        if self.chk_redact_iban.isChecked():
            patterns.append(r"\bTR\d{2}(?:\s?\d{4}){5}\s?\d{2}\b")
        if self.chk_redact_email.isChecked():
            patterns.append(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
        if self.chk_redact_phone.isChecked():
            patterns.append(r"(?<!\d)(?:\+90\s?|0\s?)?\(?5\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b")

        matches_by_page = {}
        for p_idx in range(len(doc)):
            page = doc[p_idx]
            rects = []
            for t in terms:
                rects.extend(page.search_for(t))
            if patterns:
                txt = page.get_text()
                seen_strs = set()
                for pat in patterns:
                    for m in re.finditer(pat, txt):
                        found_str = m.group(0).strip()
                        if found_str and found_str not in seen_strs:
                            seen_strs.add(found_str)
                            rects.extend(page.search_for(found_str))
            if rects:
                matches_by_page[p_idx] = rects
        return matches_by_page

    def preview_redactions(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        try:
            doc = fitz.open(self.current_pdf_path)
            matches = self._collect_redaction_matches(doc)
            doc.close()
            total = sum(len(v) for v in matches.values())
            if total == 0:
                self.redact_status_lbl.setStyleSheet("color: #FFA726; font-size: 12px;")
                self.redact_status_lbl.setText("Girilen kelimeler veya seçili desenler için eşleşme bulunamadı.")
            else:
                pages_str = ", ".join(str(p + 1) for p in sorted(matches.keys()))
                self.redact_status_lbl.setStyleSheet("color: #66BB6A; font-size: 12px;")
                self.redact_status_lbl.setText(f"✓ Toplam {total} eşleşme bulundu (Sayfalar: {pages_str}). 'Kalıcı Olarak Karart ve Kaydet' ile silebilirsiniz.")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Tarama hatası:\n{str(e)}")

    def apply_permanent_redactions(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        try:
            doc = fitz.open(self.current_pdf_path)
            matches = self._collect_redaction_matches(doc)
            total = sum(len(v) for v in matches.values())
            if total == 0:
                doc.close()
                QMessageBox.information(self, "Bilgi", "Karartılacak herhangi bir eşleşme bulunamadı.")
                return

            base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
            save_path, _ = QFileDialog.getSaveFileName(self, "Sansürlenmiş PDF Kaydet", f"{base}_sansurlu.pdf", "PDF Dosyası (*.pdf)")
            if not save_path:
                doc.close()
                return
            if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
                doc.close()
                QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
                return

            for p_idx, rects in matches.items():
                page = doc[p_idx]
                for r in rects:
                    page.add_redact_annot(r, fill=(0, 0, 0))
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)

            doc.save(save_path, garbage=4, deflate=True, clean=True)
            doc.close()
            self.status_callback(f"Kalıcı karartma tamamlandı ({total} alan): {save_path}")
            QMessageBox.information(self, "Başarılı", f"Toplam {total} hassas alan PDF verisinden kalıcı olarak silindi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Karartma hatası:\n{str(e)}")

    def scrub_metadata(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
        save_path, _ = QFileDialog.getSaveFileName(self, "Temizlenmiş PDF Kaydet", f"{base}_temiz_meta.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return
        try:
            doc = fitz.open(self.current_pdf_path)
            doc.set_metadata({})
            try:
                doc.del_xml_metadata()
            except Exception:
                pass
            doc.save(save_path, garbage=4, deflate=True, clean=True)
            doc.close()
            self.status_callback(f"Meta veriler temizlendi: {save_path}")
            QMessageBox.information(self, "Başarılı", f"Tüm gizli meta veriler ve yazılım izleri temizlendi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Meta veri temizleme hatası:\n{str(e)}")



# --------------------------------------------------------------------------
# TAB 9: BELGE ARAÇLARI (FİLİGRAN, SAYFA NUMARASI, PDF BÖLME, RESİMDEN PDF)
# --------------------------------------------------------------------------
class PdfProToolsTab(QWidget):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback
        self.current_pdf_path = None
        self.image_paths = []
        self.wm_color = QColor("#888888")
        self.cmp_path_1 = None
        self.cmp_path_2 = None
        self.last_added_lines_by_page = {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header = QLabel("Belge Araçları")
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(header)

        sub = QLabel("Filigran & sayfa numarası ekleme, akıllı PDF bölme, resimlerden PDF, iki PDF karşılaştırma ve gömülü görsel ayıklama.")
        sub.setWordWrap(True)
        sub.setStyleSheet("color: #999999; font-size: 12px;")
        layout.addWidget(sub)

        self.file_bar = QFrame()
        self.file_bar.setObjectName("cleanCard")
        fb_l = QHBoxLayout(self.file_bar)
        fb_l.setContentsMargins(14, 10, 14, 10)
        self.file_lbl = QLabel("Henüz PDF seçilmedi (Filigran, Bölme ve Görsel Ayıkla için)")
        self.file_lbl.setStyleSheet("font-weight: bold; color: #E2E2E2;")
        fb_l.addWidget(self.file_lbl, stretch=1)
        btn_pick = QPushButton("PDF Dosyası Seç")
        btn_pick.setObjectName("primaryRedBtn")
        btn_pick.clicked.connect(self.select_pdf)
        fb_l.addWidget(btn_pick)
        layout.addWidget(self.file_bar)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            "QTabWidget::pane { background-color: #1A1A1A; border: 1px solid #2C2C2C; border-radius: 6px; padding: 10px; }"
            "QTabBar::tab { background-color: #202020; color: #AAAAAA; padding: 8px 16px; border: none; font-size: 12px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; }"
            "QTabBar::tab:selected { background-color: #2A2A2A; color: #FFFFFF; font-weight: bold; border-bottom: 2px solid #D32F2F; }"
        )

        self._build_watermark_tab()
        self._build_split_tab()
        self._build_img2pdf_tab()
        self._build_compare_tab()
        self._build_extract_images_tab()
        self.tabs.currentChanged.connect(lambda idx: self.file_bar.setVisible(idx not in (2, 3)))
        layout.addWidget(self.tabs, stretch=1)

    def _build_watermark_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(12)

        # Watermark card
        wm_card = QFrame()
        wm_card.setObjectName("cleanCard")
        wl = QVBoxLayout(wm_card)
        wl.setContentsMargins(14, 12, 14, 12)
        wl.setSpacing(8)

        self.chk_wm = QCheckBox("Filigran (Watermark) Ekle")
        self.chk_wm.setChecked(True)
        self.chk_wm.setStyleSheet("font-size: 13px; font-weight: bold; color: #FFFFFF;")
        wl.addWidget(self.chk_wm)

        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Filigran Metni:"))
        self.wm_text_edit = QLineEdit("TASLAK")
        r1.addWidget(self.wm_text_edit, stretch=1)
        r1.addWidget(QLabel("Boyut:"))
        self.wm_size_spin = QSpinBox()
        self.wm_size_spin.setRange(16, 120)
        self.wm_size_spin.setValue(54)
        r1.addWidget(self.wm_size_spin)
        r1.addWidget(QLabel("Saydamlık (%):"))
        self.wm_opacity_spin = QSpinBox()
        self.wm_opacity_spin.setRange(10, 90)
        self.wm_opacity_spin.setValue(25)
        r1.addWidget(self.wm_opacity_spin)
        btn_col = QPushButton("Renk")
        btn_col.setObjectName("neutralBtn")
        btn_col.clicked.connect(self._pick_wm_color)
        r1.addWidget(btn_col)
        wl.addLayout(r1)
        lay.addWidget(wm_card)

        # Page Numbers card
        pn_card = QFrame()
        pn_card.setObjectName("cleanCard")
        pl = QVBoxLayout(pn_card)
        pl.setContentsMargins(14, 12, 14, 12)
        pl.setSpacing(8)

        self.chk_pgnum = QCheckBox("Otomatik Sayfa Numarası Ekle")
        self.chk_pgnum.setChecked(True)
        self.chk_pgnum.setStyleSheet("font-size: 13px; font-weight: bold; color: #FFFFFF;")
        pl.addWidget(self.chk_pgnum)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Biçim:"))
        self.pn_fmt_combo = QComboBox()
        self.pn_fmt_combo.addItems(["Sayfa {n} / {total}", "{n} / {total}", "- {n} -", "{n}"])
        r2.addWidget(self.pn_fmt_combo)
        r2.addWidget(QLabel("Konum:"))
        self.pn_pos_combo = QComboBox()
        self.pn_pos_combo.addItems(["Alt Orta", "Alt Sağ", "Alt Sol", "Üst Sağ"])
        r2.addWidget(self.pn_pos_combo)
        r2.addWidget(QLabel("Punto:"))
        self.pn_size_spin = QSpinBox()
        self.pn_size_spin.setRange(7, 20)
        self.pn_size_spin.setValue(10)
        r2.addWidget(self.pn_size_spin)
        r2.addStretch()
        pl.addLayout(r2)
        lay.addWidget(pn_card)

        btn_apply = QPushButton("Uygula ve Kaydet")
        btn_apply.setObjectName("primaryRedBtn")
        btn_apply.setFixedWidth(200)
        btn_apply.clicked.connect(self.apply_watermark_and_numbers)
        lay.addWidget(btn_apply)
        lay.addStretch()

        self.tabs.addTab(w, "Filigran & Sayfa No")

    def _build_split_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(12)

        card = QFrame()
        card.setObjectName("cleanCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 14, 16, 14)
        cl.setSpacing(10)

        self.split_mode_ranges = QRadioButton("Belirli Sayfa Aralıklarına Göre Böl (Örn: 1-3, 4-6, 7-10)")
        self.split_mode_ranges.setChecked(True)
        self.split_mode_ranges.setStyleSheet("color: #E2E2E2;")
        cl.addWidget(self.split_mode_ranges)

        self.split_ranges_edit = QLineEdit()
        self.split_ranges_edit.setPlaceholderText("Örnek: 1-3, 4-8, 9-12")
        cl.addWidget(self.split_ranges_edit)

        r_every = QHBoxLayout()
        self.split_mode_every = QRadioButton("Her N Sayfada Bir Böl:")
        self.split_mode_every.setStyleSheet("color: #E2E2E2;")
        r_every.addWidget(self.split_mode_every)
        self.split_every_spin = QSpinBox()
        self.split_every_spin.setRange(1, 500)
        self.split_every_spin.setValue(1)
        r_every.addWidget(self.split_every_spin)
        r_every.addWidget(QLabel("sayfada bir ayrı PDF oluştur (1 = her sayfa ayrı PDF)"))
        r_every.addStretch()
        cl.addLayout(r_every)

        btn_split = QPushButton("Klasör Seç ve Böl")
        btn_split.setObjectName("primaryRedBtn")
        btn_split.setFixedWidth(200)
        btn_split.clicked.connect(self.split_pdf)
        cl.addWidget(btn_split)

        lay.addWidget(card)
        lay.addStretch()
        self.tabs.addTab(w, "Akıllı PDF Bölme")

    def _build_img2pdf_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(10)

        top_r = QHBoxLayout()
        btn_add = QPushButton("Resim Ekle (JPG / PNG)")
        btn_add.setObjectName("primaryRedBtn")
        btn_add.clicked.connect(self.add_images)
        top_r.addWidget(btn_add)

        btn_up = QPushButton("▲ Yukarı")
        btn_up.setObjectName("neutralBtn")
        btn_up.clicked.connect(lambda: self._move_img(-1))
        top_r.addWidget(btn_up)

        btn_dn = QPushButton("▼ Aşağı")
        btn_dn.setObjectName("neutralBtn")
        btn_dn.clicked.connect(lambda: self._move_img(1))
        top_r.addWidget(btn_dn)

        btn_rm = QPushButton("Seçileni Çıkar")
        btn_rm.setObjectName("neutralBtn")
        btn_rm.clicked.connect(self._remove_selected_img)
        top_r.addWidget(btn_rm)

        btn_clr = QPushButton("Listeyi Temizle")
        btn_clr.setObjectName("neutralBtn")
        btn_clr.clicked.connect(self.clear_images)
        top_r.addWidget(btn_clr)

        top_r.addStretch()
        top_r.addWidget(QLabel("Sayfa Düzeni:"))
        self.img_fit_combo = QComboBox()
        self.img_fit_combo.addItems(["A4'e Sığdır (Önerilen)", "Orijinal Resim Boyutu"])
        top_r.addWidget(self.img_fit_combo)
        lay.addLayout(top_r)

        self.img_list = QListWidget()
        self.img_list.setStyleSheet("QListWidget { background-color: #161616; color: #E2E2E2; border: 1px solid #2C2C2C; border-radius: 4px; padding: 4px; }")
        lay.addWidget(self.img_list, stretch=1)

        btn_create = QPushButton("Resimlerden PDF Oluştur")
        btn_create.setObjectName("primaryRedBtn")
        btn_create.setFixedWidth(220)
        btn_create.clicked.connect(self.create_pdf_from_images)
        lay.addWidget(btn_create)

        self.tabs.addTab(w, "Resimden PDF Oluştur")

    def _build_compare_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(10)

        pick_card = QFrame()
        pick_card.setObjectName("cleanCard")
        pl = QVBoxLayout(pick_card)
        pl.setContentsMargins(14, 12, 14, 12)
        pl.setSpacing(8)

        r1 = QHBoxLayout()
        self.cmp_lbl_1 = QLabel("PDF 1 (Eski Sürüm): Seçilmedi")
        self.cmp_lbl_1.setStyleSheet("color: #E2E2E2;")
        r1.addWidget(self.cmp_lbl_1, stretch=1)
        b1 = QPushButton("Eski PDF Seç")
        b1.setObjectName("neutralBtn")
        b1.clicked.connect(lambda: self._pick_compare_pdf(1))
        r1.addWidget(b1)
        pl.addLayout(r1)

        r2 = QHBoxLayout()
        self.cmp_lbl_2 = QLabel("PDF 2 (Yeni Sürüm): Seçilmedi")
        self.cmp_lbl_2.setStyleSheet("color: #E2E2E2;")
        r2.addWidget(self.cmp_lbl_2, stretch=1)
        b2 = QPushButton("Yeni PDF Seç")
        b2.setObjectName("neutralBtn")
        b2.clicked.connect(lambda: self._pick_compare_pdf(2))
        r2.addWidget(b2)
        pl.addLayout(r2)

        act_r = QHBoxLayout()
        btn_cmp = QPushButton("İki PDF'i Karşılaştır")
        btn_cmp.setObjectName("primaryRedBtn")
        btn_cmp.clicked.connect(self.run_pdf_comparison)
        act_r.addWidget(btn_cmp)

        self.btn_save_diff_pdf = QPushButton("Farkları İşaretli PDF Olarak Kaydet")
        self.btn_save_diff_pdf.setObjectName("neutralBtn")
        self.btn_save_diff_pdf.setEnabled(False)
        self.btn_save_diff_pdf.clicked.connect(self.save_highlighted_diff_pdf)
        act_r.addWidget(self.btn_save_diff_pdf)
        act_r.addStretch()
        pl.addLayout(act_r)
        lay.addWidget(pick_card)

        self.cmp_output = QTextEdit()
        self.cmp_output.setReadOnly(True)
        self.cmp_output.setPlaceholderText("İki PDF arasındaki eklenen (+) ve silinen (-) satırlar burada renkli olarak listelenecektir...")
        lay.addWidget(self.cmp_output, stretch=1)

        self.tabs.addTab(w, "İki PDF Karşılaştır")

    def _pick_compare_pdf(self, slot):
        fp, _ = QFileDialog.getOpenFileName(self, f"PDF {slot} Seçin", "", "PDF Dosyaları (*.pdf)")
        if not fp:
            return
        if slot == 1:
            self.cmp_path_1 = fp
            self.cmp_lbl_1.setText(f"PDF 1 (Eski): {os.path.basename(fp)}")
        else:
            self.cmp_path_2 = fp
            self.cmp_lbl_2.setText(f"PDF 2 (Yeni): {os.path.basename(fp)}")

    def run_pdf_comparison(self):
        if not self.cmp_path_1 or not self.cmp_path_2:
            QMessageBox.warning(self, "Uyarı", "Lütfen karşılaştırmak için hem Eski hem de Yeni PDF dosyasını seçin.")
            return
        try:
            d1 = fitz.open(self.cmp_path_1)
            d2 = fitz.open(self.cmp_path_2)
            max_p = max(len(d1), len(d2))
            html_parts = []
            changed_pages = 0
            self.last_added_lines_by_page = {}

            for i in range(max_p):
                t1 = repair_corrupted_pdf_text(d1[i].get_text()) if i < len(d1) else ""
                t2 = repair_corrupted_pdf_text(d2[i].get_text()) if i < len(d2) else ""
                l1 = [ln.strip() for ln in t1.splitlines() if ln.strip()]
                l2 = [ln.strip() for ln in t2.splitlines() if ln.strip()]
                diff = list(difflib.unified_diff(l1, l2, lineterm="", n=0))
                if diff:
                    changed_pages += 1
                    added_this_page = []
                    html_parts.append(f"<h4 style='color:#FFFFFF; margin-top:10px;'>Sayfa {i + 1} Değişiklikleri:</h4>")
                    for line in diff:
                        if line.startswith("---") or line.startswith("+++") or line.startswith("@@"):
                            continue
                        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                        if line.startswith("+"):
                            added_this_page.append(line[1:].strip())
                            html_parts.append(f"<div style='color:#81C784; font-family:Consolas,monospace;'>{safe}</div>")
                        elif line.startswith("-"):
                            html_parts.append(f"<div style='color:#E57373; font-family:Consolas,monospace;'>{safe}</div>")
                    if added_this_page:
                        self.last_added_lines_by_page[i] = added_this_page

            d1.close()
            d2.close()

            if changed_pages == 0:
                self.cmp_output.setHtml("<p style='color:#66BB6A; font-weight:bold;'>✓ İki PDF belgesinin metin içeriği birebir aynı (fark bulunamadı).</p>")
                self.btn_save_diff_pdf.setEnabled(False)
            else:
                summary = f"<p style='color:#FFB74D; font-weight:bold;'>Toplam {changed_pages} sayfada farklılık tespit edildi:</p>"
                self.cmp_output.setHtml(summary + "".join(html_parts))
                self.btn_save_diff_pdf.setEnabled(bool(self.last_added_lines_by_page))
            self.status_callback(f"PDF karşılaştırma tamamlandı ({changed_pages} sayfada fark).")
        except Exception as e:
            QMessageBox.critical(self, "Karşılaştırma Hatası", f"Karşılaştırma sırasında hata oluştu:\n{str(e)}")

    def save_highlighted_diff_pdf(self):
        if not self.cmp_path_2 or not self.last_added_lines_by_page:
            return
        base = os.path.splitext(os.path.basename(self.cmp_path_2))[0]
        save_path, _ = QFileDialog.getSaveFileName(self, "Farkları İşaretli PDF Kaydet", f"{base}_farklar.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(self.cmp_path_2):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return
        try:
            doc = fitz.open(self.cmp_path_2)
            for p_idx, lines in self.last_added_lines_by_page.items():
                if p_idx >= len(doc):
                    continue
                page = doc[p_idx]
                for ln in lines:
                    if len(ln) < 2:
                        continue
                    rects = page.search_for(ln[:80])
                    for r in rects:
                        annot = page.add_highlight_annot(r)
                        annot.set_colors(stroke=(0.3, 0.85, 0.45))
                        annot.update()
            doc.save(save_path, garbage=4, deflate=True)
            doc.close()
            self.status_callback(f"Farklar işaretlenip kaydedildi: {save_path}")
            QMessageBox.information(self, "Başarılı", f"Değişen/eklenen yerler yeşil ile vurgulanarak kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Farklılık PDF'i kaydedilirken hata:\n{str(e)}")

    def _pick_wm_color(self):
        c = QColorDialog.getColor(self.wm_color, self, "Filigran Rengi Seçin")
        if c.isValid():
            self.wm_color = c

    def select_pdf(self):
        fpath, _ = QFileDialog.getOpenFileName(self, "PDF Dosyası Seçin", "", "PDF Dosyaları (*.pdf)")
        if fpath:
            self.open_pdf_by_path(fpath)

    def open_pdf_by_path(self, fpath):
        if os.path.exists(fpath):
            self.current_pdf_path = fpath
            self.file_lbl.setText(f"{os.path.basename(fpath)}   ({os.path.dirname(fpath)})")

    def apply_watermark_and_numbers(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir PDF dosyası seçin.")
            return
        wm_active = self.chk_wm.isChecked() and bool(self.wm_text_edit.text().strip())
        if not wm_active and not self.chk_pgnum.isChecked():
            QMessageBox.warning(self, "Uyarı", "Lütfen geçerli bir Filigran metni girin veya Sayfa Numarası seçeneğini işaretleyin.")
            return

        base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
        save_path, _ = QFileDialog.getSaveFileName(self, "PDF Kaydet", f"{base}_filigranli.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        if os.path.abspath(save_path) == os.path.abspath(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen orijinal dosyadan farklı bir dosya adı seçin.")
            return

        try:
            doc = fitz.open(self.current_pdf_path)
            total = len(doc)
            font_file = resolve_windows_font_file("Arial", bold=True)
            font_reg = resolve_windows_font_file("Arial", bold=False)
            ff_bold = _get_cached_fitz_font(font_file)
            ff_reg = _get_cached_fitz_font(font_reg)

            wm_txt = self.wm_text_edit.text().strip()
            wm_size = self.wm_size_spin.value()
            wm_alpha = self.wm_opacity_spin.value() / 100.0
            wm_rgb = (self.wm_color.redF(), self.wm_color.greenF(), self.wm_color.blueF())

            pn_fmt = self.pn_fmt_combo.currentText()
            pn_pos = self.pn_pos_combo.currentText()
            pn_size = self.pn_size_spin.value()

            for i in range(total):
                page = doc[i]
                pw, ph = page.rect.width, page.rect.height

                if self.chk_wm.isChecked() and wm_txt:
                    eff_wm_size = float(wm_size)
                    text_w = ff_bold.text_length(wm_txt, fontsize=eff_wm_size)
                    max_diag = (pw ** 2 + ph ** 2) ** 0.5 * 0.78
                    if text_w > max_diag and text_w > 0:
                        eff_wm_size = max(10.0, eff_wm_size * (max_diag / text_w))
                        text_w = ff_bold.text_length(wm_txt, fontsize=eff_wm_size)
                    big_rect = fitz.Rect(-pw, -ph, pw * 2, ph * 2)
                    tw = fitz.TextWriter(big_rect)
                    center_pt = fitz.Point(pw / 2.0, ph / 2.0)
                    start_pt = fitz.Point(center_pt.x - text_w / 2.0, center_pt.y + eff_wm_size * 0.35)
                    tw.append(start_pt, wm_txt, font=ff_bold, fontsize=eff_wm_size)
                    tw.write_text(page, color=wm_rgb, opacity=wm_alpha, morph=(center_pt, fitz.Matrix(45)), overlay=True)

                if self.chk_pgnum.isChecked():
                    label = pn_fmt.replace("{n}", str(i + 1)).replace("{total}", str(total))
                    lw = ff_reg.text_length(label, fontsize=pn_size)
                    if pn_pos == "Alt Orta":
                        pt = fitz.Point((pw - lw) / 2.0, ph - 18)
                    elif pn_pos == "Alt Sağ":
                        pt = fitz.Point(pw - lw - 24, ph - 18)
                    elif pn_pos == "Alt Sol":
                        pt = fitz.Point(24, ph - 18)
                    else:  # Üst Sağ
                        pt = fitz.Point(pw - lw - 24, 24)
                    tw2 = fitz.TextWriter(page.rect)
                    tw2.append(pt, label, font=ff_reg, fontsize=pn_size)
                    tw2.write_text(page, color=(0.25, 0.25, 0.25), overlay=True)

            doc.save(save_path, garbage=4, deflate=True)
            doc.close()
            self.status_callback(f"Filigran/Sayfa numarası eklendi: {save_path}")
            QMessageBox.information(self, "Başarılı", f"İşlem tamamlandı ve kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"İşlem sırasında hata oluştu:\n{str(e)}")

    def split_pdf(self):
        if not self.current_pdf_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bölünecek PDF dosyasını seçin.")
            return
        out_dir = QFileDialog.getExistingDirectory(self, "Bölünen PDF'lerin Kaydedileceği Klasörü Seçin")
        if not out_dir:
            return
        doc = None
        try:
            doc = fitz.open(self.current_pdf_path)
            if doc.needs_pass:
                QMessageBox.warning(self, "Şifreli Belge", "Bu PDF şifreli. Önce Güvenlik & Gizlilik sekmesinden şifresini kaldırın.")
                return
            total = len(doc)
            base = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
            ranges = []
            if self.split_mode_ranges.isChecked():
                raw = self.split_ranges_edit.text().strip()
                if not raw:
                    QMessageBox.warning(self, "Uyarı", "Lütfen sayfa aralıklarını girin (örn: 1-3, 4-6).")
                    return
                for part in raw.split(","):
                    part = part.strip()
                    if not part:
                        continue
                    if "-" in part:
                        a, b = part.split("-", 1)
                        if not a.strip().isdigit() or not b.strip().isdigit():
                            QMessageBox.warning(self, "Geçersiz Aralık", f"Geçersiz sayfa aralığı: '{part}'\nÖrnek biçim: 1-3, 4-6")
                            return
                        s_num, e_num = int(a.strip()), int(b.strip())
                        if s_num < 1 or e_num > total or s_num > e_num:
                            QMessageBox.warning(self, "Geçersiz Aralık", f"'{part}' aralığı belge sınırları (1-{total}) dışında veya ters girilmiş.")
                            return
                        ranges.append((s_num - 1, e_num - 1))
                    elif part.isdigit():
                        num = int(part)
                        if num < 1 or num > total:
                            QMessageBox.warning(self, "Geçersiz Sayfa", f"Sayfa {num} belge sınırları (1-{total}) dışında.")
                            return
                        ranges.append((num - 1, num - 1))
                    else:
                        QMessageBox.warning(self, "Geçersiz Aralık", f"Geçersiz ifade: '{part}'\nÖrnek biçim: 1-3, 4-6")
                        return
                if not ranges:
                    QMessageBox.warning(self, "Uyarı", "Bölünecek geçerli bir sayfa aralığı bulunamadı.")
                    return
            else:
                step = self.split_every_spin.value()
                for s_i in range(0, total, step):
                    ranges.append((s_i, min(total - 1, s_i + step - 1)))

            for part_idx, (s_i, e_i) in enumerate(ranges, 1):
                part_doc = fitz.open()
                part_doc.insert_pdf(doc, from_page=s_i, to_page=e_i)
                out_name = f"{base}_bolum_{part_idx}_s{s_i + 1}-{e_i + 1}.pdf"
                part_doc.save(os.path.join(out_dir, out_name), garbage=4, deflate=True)
                part_doc.close()

            self.status_callback(f"PDF {len(ranges)} parçaya bölündü: {out_dir}")
            QMessageBox.information(self, "Başarılı", f"PDF toplam {len(ranges)} ayrı dosyaya bölündü:\n{out_dir}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Bölme sırasında hata oluştu:\n{str(e)}")
        finally:
            if doc is not None:
                try:
                    doc.close()
                except Exception:
                    pass

    def add_images(self):
        fpaths, _ = QFileDialog.getOpenFileNames(
            self, "Resimleri Seçin", "", "Resim Dosyaları (*.jpg *.jpeg *.png *.bmp *.webp)"
        )
        for fp in fpaths:
            self.image_paths.append(fp)
            self.img_list.addItem(f"{os.path.basename(fp)}   ({os.path.dirname(fp)})")

    def _move_img(self, delta):
        row = self.img_list.currentRow()
        if row < 0:
            return
        new_row = row + delta
        if 0 <= new_row < len(self.image_paths):
            self.image_paths[row], self.image_paths[new_row] = self.image_paths[new_row], self.image_paths[row]
            item = self.img_list.takeItem(row)
            self.img_list.insertItem(new_row, item)
            self.img_list.setCurrentRow(new_row)

    def clear_images(self):
        self.image_paths.clear()
        self.img_list.clear()

    def _remove_selected_img(self):
        row = self.img_list.currentRow()
        if 0 <= row < len(self.image_paths):
            self.image_paths.pop(row)
            self.img_list.takeItem(row)

    def create_pdf_from_images(self):
        if not self.image_paths:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce en az bir resim ekleyin.")
            return
        save_path, _ = QFileDialog.getSaveFileName(self, "PDF Kaydet", "Resimlerden_PDF.pdf", "PDF Dosyası (*.pdf)")
        if not save_path:
            return
        try:
            out_doc = fitz.open()
            fit_a4 = self.img_fit_combo.currentIndex() == 0
            for fp in self.image_paths:
                with PilImage.open(fp) as raw_im:
                    raw_im = ImageOps.exif_transpose(raw_im)
                    if raw_im.mode in ("RGBA", "LA") or (raw_im.mode == "P" and "transparency" in raw_im.info):
                        rgba_im = raw_im.convert("RGBA")
                        white_bg = PilImage.new("RGB", rgba_im.size, (255, 255, 255))
                        white_bg.paste(rgba_im, mask=rgba_im.split()[3])
                        pil_im = white_bg
                    else:
                        pil_im = raw_im.convert("RGB")
                    iw, ih = pil_im.size
                    buf = io.BytesIO()
                    pil_im.save(buf, format="JPEG", quality=92)
                    img_bytes = buf.getvalue()
                if fit_a4:
                    # Portrait or Landscape A4 depending on image orientation
                    a4_w, a4_h = (595.28, 841.89) if ih >= iw else (841.89, 595.28)
                    page = out_doc.new_page(width=a4_w, height=a4_h)
                    margin = 18
                    scale = min((a4_w - 2 * margin) / iw, (a4_h - 2 * margin) / ih)
                    dw, dh = iw * scale, ih * scale
                    rect = fitz.Rect((a4_w - dw) / 2, (a4_h - dh) / 2, (a4_w + dw) / 2, (a4_h + dh) / 2)
                    page.insert_image(rect, stream=img_bytes)
                else:
                    pw, ph = iw * 0.75, ih * 0.75
                    page = out_doc.new_page(width=pw, height=ph)
                    page.insert_image(fitz.Rect(0, 0, pw, ph), stream=img_bytes)

            out_doc.save(save_path, garbage=4, deflate=True)
            out_doc.close()
            self.status_callback(f"Resimlerden PDF oluşturuldu ({len(self.image_paths)} sayfa): {save_path}")
            QMessageBox.information(self, "Başarılı", f"{len(self.image_paths)} resim tek PDF olarak kaydedildi:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"PDF oluşturulurken hata oluştu:\n{str(e)}")

    def _build_extract_images_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(12)

        card = QFrame()
        card.setObjectName("cleanCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 14, 16, 14)
        cl.setSpacing(10)

        t = QLabel("PDF İçindeki Orijinal Görselleri Ayıkla")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        cl.addWidget(t)

        d = QLabel(
            "Sayfaları resme çevirmek yerine, PDF dosyasının içine gömülü orijinal fotoğrafları "
            "(PNG, JPEG vb.) kayıpsız ve tekilleştirilmiş olarak seçtiğiniz klasöre çıkarır."
        )
        d.setWordWrap(True)
        d.setStyleSheet("color: #AAAAAA; font-size: 12px;")
        cl.addWidget(d)

        self.chk_skip_tiny_imgs = QCheckBox("Çok küçük ikon ve çizgi parçalarını atla (48×48 pikselden küçük)")
        self.chk_skip_tiny_imgs.setChecked(True)
        self.chk_skip_tiny_imgs.setStyleSheet("color: #DDDDDD; font-size: 12px;")
        cl.addWidget(self.chk_skip_tiny_imgs)

        btn_extract = QPushButton("Görselleri Klasöre Çıkar...")
        btn_extract.setObjectName("primaryRedBtn")
        btn_extract.setFixedWidth(220)
        btn_extract.clicked.connect(lambda: self.extract_embedded_images())
        cl.addWidget(btn_extract)

        self.extract_img_status = QLabel("")
        self.extract_img_status.setWordWrap(True)
        self.extract_img_status.setStyleSheet("color: #81C784; font-size: 12px;")
        cl.addWidget(self.extract_img_status)

        lay.addWidget(card)
        lay.addStretch()
        self.tabs.addTab(w, "Görsel Ayıkla")

    def extract_embedded_images(self, out_dir=None):
        if not self.current_pdf_path or not os.path.exists(self.current_pdf_path):
            QMessageBox.warning(self, "Uyarı", "Lütfen önce yukarıdan bir PDF dosyası seçin.")
            return 0
        if not isinstance(out_dir, str) or not out_dir:
            out_dir = QFileDialog.getExistingDirectory(self, "Görsellerin Kaydedileceği Klasörü Seçin")
            if not out_dir:
                return 0
        skip_tiny = self.chk_skip_tiny_imgs.isChecked()
        base_name = os.path.splitext(os.path.basename(self.current_pdf_path))[0]
        doc = None
        saved_count = 0
        total_bytes = 0
        try:
            doc = fitz.open(self.current_pdf_path)
            if doc.needs_pass:
                QMessageBox.warning(self, "Şifreli PDF", "Bu PDF şifreli. Önce Güvenlik sekmesinden şifresini kaldırın.")
                return 0
            seen_xrefs = set()
            for p_idx in range(len(doc)):
                page = doc[p_idx]
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    smask = img_info[1] if len(img_info) > 1 else 0
                    if xref in seen_xrefs:
                        continue
                    seen_xrefs.add(xref)
                    try:
                        base_img = doc.extract_image(xref)
                    except Exception:
                        continue
                    if not base_img or not base_img.get("image"):
                        continue
                    w_px = int(base_img.get("width", 0))
                    h_px = int(base_img.get("height", 0))
                    if skip_tiny and (w_px < 48 or h_px < 48):
                        continue
                    ext = str(base_img.get("ext", "png")).lower()
                    cs_name = str(base_img.get("colorspace", "")).lower()
                    img_bytes = base_img["image"]
                    # Handle alpha mask (SMask) or CMYK / exotic formats safely as PNG
                    if smask > 0 or ext not in ("png", "jpg", "jpeg") or "cmyk" in cs_name or base_img.get("cs-name", "").upper().endswith("CMYK"):
                        try:
                            pix = fitz.Pixmap(doc, xref)
                            if smask > 0:
                                mask_pix = fitz.Pixmap(doc, smask)
                                if pix.n - pix.alpha > 3:
                                    pix = fitz.Pixmap(fitz.csRGB, pix)
                                pix = fitz.Pixmap(pix, mask_pix)
                            elif pix.n - pix.alpha > 3:
                                pix = fitz.Pixmap(fitz.csRGB, pix)
                            img_bytes = pix.tobytes("png")
                            ext = "png"
                        except Exception:
                            pass
                    saved_count += 1
                    out_path = os.path.join(out_dir, f"{base_name}_S{p_idx + 1}_Gorsel{saved_count}.{ext}")
                    with open(out_path, "wb") as f_out:
                        f_out.write(img_bytes)
                    total_bytes += len(img_bytes)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Görseller ayıklanırken hata oluştu:\n{str(e)}")
            return 0
        finally:
            if doc is not None:
                doc.close()

        if saved_count == 0:
            self.extract_img_status.setText("Bu PDF içinde kriterlere uygun gömülü görsel bulunamadı.")
            self.status_callback("Gömülü görsel bulunamadı.")
        else:
            mb_str = f"{total_bytes / (1024 * 1024):.2f} MB" if total_bytes >= 1024 * 1024 else f"{total_bytes / 1024:.1f} KB"
            self.extract_img_status.setText(f"{saved_count} benzersiz orijinal görsel kaydedildi ({mb_str}): {out_dir}")
            self.status_callback(f"{saved_count} görsel ayıklandı.")
        return saved_count


class AppSettingsStore:
    SETTINGS_PATH = os.path.join(os.path.expanduser("~"), ".pdf_studyo_settings.json")

    @classmethod
    def load(cls):
        try:
            if os.path.exists(cls.SETTINGS_PATH):
                with open(cls.SETTINGS_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
        except Exception:
            pass
        return {}

    @classmethod
    def save(cls, data):
        try:
            with open(cls.SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Stüdyosu")
        self.resize(1100, 720)
        self.setMinimumSize(450, 380)
        self.setAcceptDrops(True)
        self.setStyleSheet(FLAT_DARK_STYLE)

        # Apply Windows Native Immersive Dark Title Bar
        apply_dark_title_bar(self)

        app_icon = QIcon(APP_ICON_PATH)
        if app_icon.isNull() and os.path.exists(APP_LOGO_PATH):
            app_icon = QIcon(APP_LOGO_PATH)
        self.setWindowIcon(app_icon)
        set_windows_taskbar_icon(int(self.winId()))

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.create_menu_bar()


        # Body Layout
        body_layout = QHBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(188)
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(10, 12, 10, 12)
        sb_layout.setSpacing(4)

        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Belgede ara... (Ctrl+F)")
        self.search_edit.textChanged.connect(self.on_search_text_changed)
        self.search_edit.returnPressed.connect(self.on_search_next)
        self.search_edit.installEventFilter(self)
        sb_layout.addWidget(self.search_edit)

        search_nav_row = QHBoxLayout()
        search_nav_row.setContentsMargins(2, 0, 2, 0)
        search_nav_row.setSpacing(4)

        self.search_count_lbl = QLabel("0/0")
        self.search_count_lbl.setStyleSheet("color: #888888; font-size: 11px;")
        search_nav_row.addWidget(self.search_count_lbl)
        search_nav_row.addStretch()

        self.search_prev_btn = QPushButton("▲")
        self.search_prev_btn.setFixedSize(22, 20)
        self.search_prev_btn.setObjectName("framelessIconBtn")
        self.search_prev_btn.setToolTip("Önceki Eşleşme (Shift+F3)")
        self.search_prev_btn.clicked.connect(self.on_search_prev)
        search_nav_row.addWidget(self.search_prev_btn)

        self.search_next_btn = QPushButton("▼")
        self.search_next_btn.setFixedSize(22, 20)
        self.search_next_btn.setObjectName("framelessIconBtn")
        self.search_next_btn.setToolTip("Sonraki Eşleşme (F3)")
        self.search_next_btn.clicked.connect(self.on_search_next)
        search_nav_row.addWidget(self.search_next_btn)

        sb_layout.addLayout(search_nav_row)
        sb_layout.addSpacing(6)

        # Ctrl+F Shortcut
        search_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        search_shortcut.activated.connect(self.focus_search)

        def _add_sb_btn(label, icon_name, tab_id, checked=False):
            b = QPushButton(f"  {label}")
            b.setObjectName("sidebarNavBtn")
            b.setIcon(make_svg_icon(icon_name, "#8E8E8E", "#EF5350", size=15))
            b.setIconSize(QSize(15, 15))
            b.setCheckable(True)
            if checked:
                b.setChecked(True)
            b.clicked.connect(lambda _, idx=tab_id: self.switch_tab(idx))
            self.btn_group.addButton(b, tab_id)
            sb_layout.addWidget(b)
            return b

        header1 = QLabel("DOSYALAR")
        header1.setObjectName("sidebarHeader")
        sb_layout.addWidget(header1)

        _add_sb_btn("Ana Sayfa", "home", 0, checked=True)
        _add_sb_btn("Belge Görünümü", "file-text", 1)

        header2 = QLabel("ARAÇLAR")
        header2.setObjectName("sidebarHeader")
        sb_layout.addWidget(header2)

        _add_sb_btn("PDF Birleştir", "layers", 2)
        _add_sb_btn("Sayfa Düzenle && Ayır", "grid", 3)
        _add_sb_btn("Doldur && İmzala", "pen", 4)
        _add_sb_btn("OCR Metin", "scan", 5)
        _add_sb_btn("PDF Dönüştürücü", "repeat", 6)
        _add_sb_btn("PDF Sıkıştırıcı", "minimize", 7)
        _add_sb_btn("Güvenlik && Gizlilik", "shield", 8)
        _add_sb_btn("Belge Araçları", "wrench", 9)

        sb_layout.addStretch()

        body_layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Hazır")

        self.home_dash = HomeDashboardWidget()
        self.home_dash.tool_selected.connect(self.switch_tab)
        self.home_dash.file_open_requested.connect(self.open_file_from_cmd)

        self.doc_viewer_tab = PdfDocumentViewerTab(self.show_status)
        self.doc_viewer_tab.action_triggered.connect(self.handle_viewer_action)
        self.doc_viewer_tab.toggle_sidebar_signal.connect(self.toggle_sidebar)
        self.doc_viewer_tab.search_updated.connect(self.update_search_count)
        self.doc_viewer_tab.recent_files_changed.connect(self.home_dash.refresh_recent_files)

        self.merger_tab = PdfMergerTab(self.show_status)
        self.page_mgr_tab = PageManagerTab(self.show_status)
        self.editor_tab = PdfEditorTab(self.show_status)
        self.ocr_tab = OcrTab(self.show_status)
        self.converter_tab = PdfConverterTab(self.show_status)
        self.compressor_tab = PdfCompressorTab(self.show_status)
        self.security_tab = PdfSecurityTab(self.show_status)
        self.pro_tools_tab = PdfProToolsTab(self.show_status)

        self.stack.addWidget(self.home_dash)         # 0
        self.stack.addWidget(self.doc_viewer_tab)    # 1
        self.stack.addWidget(self.merger_tab)        # 2
        self.stack.addWidget(self.page_mgr_tab)      # 3
        self.stack.addWidget(self.editor_tab)        # 4
        self.stack.addWidget(self.ocr_tab)           # 5
        self.stack.addWidget(self.converter_tab)     # 6
        self.stack.addWidget(self.compressor_tab)    # 7
        self.stack.addWidget(self.security_tab)      # 8
        self.stack.addWidget(self.pro_tools_tab)     # 9

        body_layout.addWidget(self.stack, stretch=1)
        main_layout.addLayout(body_layout)
        self.setup_shortcuts()
        self._restore_user_settings()
        self._update_thread = None
        if GITHUB_REPO.strip():
            QTimer.singleShot(3000, lambda: self.check_for_updates(manual=False))

    def _restore_user_settings(self):
        cfg = AppSettingsStore.load()
        try:
            w = int(cfg.get("window_width", 1100))
            h = int(cfg.get("window_height", 720))
            if 450 <= w <= 5000 and 380 <= h <= 3000:
                self.resize(w, h)
            if cfg.get("window_maximized"):
                self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
            theme = cfg.get("reading_theme", "normal")
            if theme in ("normal", "dark", "sepia") and hasattr(self, "doc_viewer_tab"):
                self.doc_viewer_tab.set_reading_theme(theme)
        except Exception:
            pass

    def toggle_sidebar(self):
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def focus_search(self):
        if not self.sidebar.isVisible():
            self.sidebar.setVisible(True)
        self.search_edit.setFocus()

    def update_search_count(self, current, total):
        self.search_count_lbl.setText(f"{current}/{total}")

    def on_search_text_changed(self, text):
        if hasattr(self, 'stack') and self.stack.currentIndex() == 1:
            if not text:
                self.search_count_lbl.setText("0/0")
            self.doc_viewer_tab.set_search_term(text)

    def on_search_next(self):
        if hasattr(self, 'stack') and self.stack.currentIndex() == 1:
            self.doc_viewer_tab.find_next()

    def on_search_prev(self):
        if hasattr(self, 'stack') and self.stack.currentIndex() == 1:
            self.doc_viewer_tab.find_prev()

    def eventFilter(self, obj, event):
        if hasattr(self, 'search_edit') and obj == self.search_edit and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Up:
                self.on_search_prev()
                return True
            elif event.key() == Qt.Key.Key_Down:
                self.on_search_next()
                return True
        return super().eventFilter(obj, event)

    def create_menu_bar(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("Dosya")
        open_action = QAction("Aç...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file_dialog)
        file_menu.addAction(open_action)

        print_action = QAction("Yazdır...\tCtrl+P", self)
        print_action.triggered.connect(self.trigger_print)
        file_menu.addAction(print_action)

        props_action = QAction("Belge Özellikleri...\tCtrl+D", self)
        props_action.triggered.connect(self.show_document_properties)
        file_menu.addAction(props_action)

        if sys.platform == "win32":
            reg_openwith_action = QAction("Windows 'Birlikte Aç' Menüsüne Ekle...", self)
            reg_openwith_action.triggered.connect(self.register_windows_open_with)
            file_menu.addAction(reg_openwith_action)

        file_menu.addSeparator()
        exit_action = QAction("Çıkış", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menubar.addMenu("Yardım")

        guide_action = QAction("Kullanım Rehberi (Neler Yapılabilir?)", self)
        guide_action.triggered.connect(self.show_user_guide_dialog)
        help_menu.addAction(guide_action)

        shortcuts_action = QAction("Klavye Kısayolları\tF1", self)
        shortcuts_action.triggered.connect(self.show_shortcuts_dialog)
        help_menu.addAction(shortcuts_action)

        help_menu.addSeparator()
        update_action = QAction("Güncellemeleri Kontrol Et...", self)
        update_action.triggered.connect(lambda: self.check_for_updates(manual=True))
        help_menu.addAction(update_action)

        about_action = QAction("PDF Stüdyosu Hakkında", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def open_file_dialog(self):
        fpaths, _ = QFileDialog.getOpenFileNames(
            self, "PDF Dosyalarını Seçin", "", "PDF Dosyaları (*.pdf)"
        )
        if fpaths:
            for fpath in fpaths:
                self.open_file_from_cmd(fpath)

    def open_file_from_cmd(self, fpath):
        if os.path.exists(fpath):
            self.setWindowTitle(f"{os.path.basename(fpath)} - PDF Stüdyosu")
            self.doc_viewer_tab.open_pdf_by_path(fpath)
            self.editor_tab.open_pdf_by_path(fpath)
            self.page_mgr_tab.open_pdf_by_path(fpath)
            self.ocr_tab.open_pdf_by_path(fpath)
            self.converter_tab.open_pdf_by_path(fpath)
            self.compressor_tab.open_pdf_by_path(fpath)
            self.security_tab.open_pdf_by_path(fpath)
            self.pro_tools_tab.open_pdf_by_path(fpath)
            self.switch_tab(1)

    def handle_viewer_action(self, action_type, fpath):
        if action_type == "edit":
            self.editor_tab.open_pdf_by_path(fpath)
            self.switch_tab(4)
        elif action_type == "manage":
            self.page_mgr_tab.open_pdf_by_path(fpath)
            self.switch_tab(3)
        elif action_type == "convert":
            self.converter_tab.open_pdf_by_path(fpath)
            self.switch_tab(6)
        elif action_type == "ocr":
            self.ocr_tab.open_pdf_by_path(fpath)
            self.switch_tab(5)

    def switch_tab(self, index):
        if self.stack.currentIndex() == 4 and index != 4:
            if not self.editor_tab.prompt_save_if_modified():
                return

        self.stack.setCurrentIndex(index)
        btn = self.btn_group.button(index)
        if btn:
            btn.setChecked(True)
        # Auto-sync active page when switching to Doldur & İmzala for the same open document
        if index == 4 and hasattr(self, "doc_viewer_tab") and hasattr(self, "editor_tab"):
            curr = self.doc_viewer_tab.get_current_doc()
            if (curr and self.editor_tab.doc and self.editor_tab.current_pdf_path
                    and os.path.abspath(curr.fpath) == os.path.abspath(self.editor_tab.current_pdf_path)
                    and not self.editor_tab.is_modified
                    and curr.current_page_idx != self.editor_tab.current_page_idx):
                self.editor_tab.go_to_page(curr.current_page_idx)

    def show_status(self, message):
        self.status_bar.showMessage(message, 5000)

    def showEvent(self, event):
        super().showEvent(event)
        set_windows_taskbar_icon(int(self.winId()))

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def register_windows_open_with(self):
        try:
            import register_pdf_app
            exe_p = register_pdf_app.register_pdf_association()
            QMessageBox.information(
                self,
                "Birlikte Aç Kaydı Tamamlandı",
                f"PDF Stüdyosu Windows 'Birlikte Aç' ve 'Varsayılan Uygulamalar' listesine eklendi!\n\n"
                f"Kayıtlı Uygulama: {exe_p}\n\n"
                f"Herhangi bir PDF dosyasına sağ tıklayıp 'Birlikte Aç' veya 'PDF Stüdyosu ile Aç' diyebilirsiniz."
            )
            self.show_status("Windows 'Birlikte Aç' kaydı güncellendi.")
        except Exception as e:
            QMessageBox.critical(self, "Kayıt Hatası", f"Birlikte Aç kaydı yapılamadı:\n{str(e)}")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile() and url.toLocalFile().lower().endswith(".pdf"):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            pdfs = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile() and u.toLocalFile().lower().endswith(".pdf")]
            if pdfs:
                for p in pdfs:
                    self.open_file_from_cmd(p)
                event.acceptProposedAction()
                return
        event.ignore()

    def closeEvent(self, event):
        if hasattr(self, "ocr_tab") and self.ocr_tab.ocr_thread and self.ocr_tab.ocr_thread.isRunning():
            self.ocr_tab.ocr_thread.cancel()
            self.ocr_tab.ocr_thread.wait(2000)
        if hasattr(self, "compressor_tab") and self.compressor_tab.compress_thread and self.compressor_tab.compress_thread.isRunning():
            self.compressor_tab.compress_thread.cancel()
            self.compressor_tab.compress_thread.wait(2000)
        if hasattr(self, "doc_viewer_tab"):
            for d in self.doc_viewer_tab.documents:
                RecentFilesStore.update_page(d.fpath, d.current_page_idx, len(d.doc))
            AppSettingsStore.save({
                "window_width": self.normalGeometry().width() if self.isMaximized() else self.width(),
                "window_height": self.normalGeometry().height() if self.isMaximized() else self.height(),
                "window_maximized": bool(self.isMaximized()),
                "reading_theme": getattr(self.doc_viewer_tab, "reading_theme", "normal"),
            })
        super().closeEvent(event)

    def trigger_print(self):
        if hasattr(self, "doc_viewer_tab"):
            self.doc_viewer_tab.print_document()

    def _is_typing_in_input(self):
        fw = QApplication.focusWidget()
        return isinstance(fw, (QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox))

    def on_copy_shortcut(self):
        if self._is_typing_in_input():
            fw = QApplication.focusWidget()
            if hasattr(fw, "copy"):
                fw.copy()
            return
        if hasattr(self, "stack") and self.stack.currentIndex() == 1:
            self.doc_viewer_tab.copy_selected_text()

    def on_select_all_shortcut(self):
        if self._is_typing_in_input():
            fw = QApplication.focusWidget()
            if hasattr(fw, "selectAll"):
                fw.selectAll()
            return
        if hasattr(self, "stack") and self.stack.currentIndex() == 1:
            self.doc_viewer_tab.select_all_current_page_text()

    def on_space_scroll(self, reverse=False):
        if self._is_typing_in_input():
            return
        if hasattr(self, "stack") and self.stack.currentIndex() == 1:
            if reverse:
                self.doc_viewer_tab.page_up_action()
            else:
                self.doc_viewer_tab.page_down_action()

    def on_escape_pressed(self):
        if self.isFullScreen():
            self.showNormal()
        elif hasattr(self, "doc_viewer_tab"):
            self.doc_viewer_tab.clear_all_selections()
        if hasattr(self, 'search_edit') and self.search_edit.text():
            self.search_edit.clear()
            self.setFocus()

    def show_user_guide_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Kullanım Rehberi (Neler Yapılabilir?) — PDF Stüdyosu")
        dlg.resize(720, 580)
        dlg.setStyleSheet(FLAT_DARK_STYLE)
        apply_dark_title_bar(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(10)

        title = QLabel("PDF Stüdyosu — Neler Yapılabilir ve Nereden Yapılır?")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        lay.addWidget(title)

        sub = QLabel("Tüm özellikler %100 çevrimdışı ve ücretsiz çalışır. Aradığınız özelliği aşağıdan filtreleyebilirsiniz:")
        sub.setStyleSheet("color: #9A9A9A; font-size: 12px;")
        lay.addWidget(sub)

        filter_edit = QLineEdit()
        filter_edit.setPlaceholderText("Özellik ara... (örn: yapışkan not, kitap, imza, ocr, şifre, görsel, link, sıkıştır)")
        lay.addWidget(filter_edit)

        guide_items = [
            ("Okuma & Görünüm", "Yan Yana İki Sayfa (Kitap) Görünümü", "Belge Görünümü → Görünüm ▾ → Yan Yana İki Sayfa (Kitap)"),
            ("Okuma & Görünüm", "Gece Modu & Sepya (Göz Koruma)", "Görünüm ▾ → Okuma Teması veya Ctrl+Shift+D / Ctrl+Shift+E"),
            ("Okuma & Görünüm", "İçindekiler & Sayfa Önizleme Paneli", "Üst çubuktaki Panel butonu veya F4"),
            ("Okuma & Görünüm", "Orta Tuş Otomatik Kaydırma (Auto-Scroll)", "PDF üzerinde fare orta tuşuna basıp fareyi yukarı/aşağı oynatın"),
            ("Okuma & Görünüm", "El Aracı ile Sayfayı Tutup Kaydırma", "Üst çubuktaki El butonunu açıp sol tıkla sürükleyin"),
            ("Okuma & Görünüm", "Belgede Arama & Sayfa İçi Vurgulama", "Sol üstteki arama kutusu veya Ctrl+F (F3 / Shift+F3 ile gezinin)"),
            ("Okuma & Görünüm", "Sürükle-Bırak & Çoklu Sekme", "PDF dosyalarını pencereye sürükleyip bırakın; yeni PDF'ler sekmede açılır"),
            ("Okuma & Görünüm", "Belge Özellikleri (Boyut, A4/mm, Fontlar)", "Dosya → Belge Özellikleri... veya Ctrl+D"),
            ("Notlar & Linkler", "Yapışkan Not (Sticky Note) Ekle / Düzenle", "Sayfada herhangi bir yere sağ tık → Buraya Yapışkan Not Ekle... (Ctrl+S ile kaydedin)"),
            ("Notlar & Linkler", "Mevcut PDF Notlarını Okuma / Silme", "Sayfadaki sarı not rozetine tıklayın veya üzerine gelip önizleyin"),
            ("Notlar & Linkler", "Tıklanabilir Web & Belge İçi Bağlantılar", "PDF içindeki linklere doğrudan tıklayın (sağ tıkla adresi kopyalayabilirsiniz)"),
            ("Düzenleme & İmza", "Mevcut PDF Metnini Değiştirme", "Sol Menü → Doldur & İmzala → Metni Değiştir (yazıya tıklayıp değiştirin)"),
            ("Düzenleme & İmza", "El İmzası Çizme & Kayıtlı İmzalar", "Doldur & İmzala → İmza ▾ → İmza Çiz / Kayıtlı İmzalarım"),
            ("Düzenleme & İmza", "Etkileşimli PDF Formu Doldurma (AcroForm)", "Doldur & İmzala → Form Doldur butonu"),
            ("Düzenleme & İmza", "Geri Al / İleri Al / Öğe Silme", "Doldur & İmzala üst çubuğundaki Geri Al / İleri Al veya Ctrl+Z / Ctrl+Y / Delete"),
            ("Güvenlik & Gizlilik", "AES-256 Şifreleme & Şifre Kaldırma", "Sol Menü → Güvenlik & Gizlilik → Şifrele / Şifre Kaldır sekmesi"),
            ("Güvenlik & Gizlilik", "Kalıcı Sansür / Redaksiyon (TC, IBAN, Tel)", "Sol Menü → Güvenlik & Gizlilik → Kalıcı Redaksiyon sekmesi"),
            ("Güvenlik & Gizlilik", "Gizli Meta Veri Temizleme", "Sol Menü → Güvenlik & Gizlilik → Meta Veri Temizleyici sekmesi"),
            ("OCR & Dönüştürme", "Taranmış PDF'ten Metin Okuma & Aranabilir PDF", "Sol Menü → OCR Metin → Taranmış OCR Başlat → Aranabilir PDF Kaydet"),
            ("OCR & Dönüştürme", "PDF → Word (.docx), Excel (.xlsx), PNG, Metin", "Sol Menü → PDF Dönüştürücü → Hedef formatı seçip dönüştürün"),
            ("Belge Araçları", "PDF Birleştirme", "Sol Menü → PDF Birleştir → Dosya Ekle → Birleştir"),
            ("Belge Araçları", "Sayfa Sıralama, Döndürme ve Silme", "Sol Menü → Sayfa Düzenle & Ayır (sayfaları sürükleyip sıralayın)"),
            ("Belge Araçları", "PDF Boyutu Küçültme (Kayıpsız / Kayıplı)", "Sol Menü → PDF Sıkıştırıcı"),
            ("Belge Araçları", "Filigran & Otomatik Sayfa Numarası", "Sol Menü → Belge Araçları → Filigran & Sayfa No sekmesi"),
            ("Belge Araçları", "Akıllı PDF Bölme (Aralık veya Her N Sayfa)", "Sol Menü → Belge Araçları → Akıllı PDF Bölme sekmesi"),
            ("Belge Araçları", "Fotoğraflardan PDF Oluşturma", "Sol Menü → Belge Araçları → Resimden PDF Oluştur sekmesi"),
            ("Belge Araçları", "İki PDF Belgesini Karşılaştırma", "Sol Menü → Belge Araçları → İki PDF Karşılaştır sekmesi"),
            ("Belge Araçları", "PDF İçindeki Orijinal Görselleri Ayıklama", "Sol Menü → Belge Araçları → Görsel Ayıkla sekmesi"),
            ("Windows", "Sağ Tık 'Birlikte Aç' Menüsüne Ekleme", "Dosya → Windows 'Birlikte Aç' Menüsüne Ekle..."),
        ]

        tbl = QTableWidget(len(guide_items), 3)
        tbl.setHorizontalHeaderLabels(["Kategori", "Özellik / Ne Yapılır?", "Nereden Yapılır?"])
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        tbl.setColumnWidth(1, 240)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tbl.setWordWrap(True)

        def _populate(query=""):
            q = query.strip().lower()
            filtered = [
                row for row in guide_items
                if not q or q in row[0].lower() or q in row[1].lower() or q in row[2].lower()
            ]
            tbl.setRowCount(len(filtered))
            for r_i, (cat, feat, where) in enumerate(filtered):
                c_it = QTableWidgetItem(cat)
                c_it.setForeground(QColor("#EF5350"))
                f_it = QTableWidgetItem(feat)
                f_it.setForeground(QColor("#FFFFFF"))
                w_it = QTableWidgetItem(where)
                w_it.setForeground(QColor("#CCCCCC"))
                tbl.setItem(r_i, 0, c_it)
                tbl.setItem(r_i, 1, f_it)
                tbl.setItem(r_i, 2, w_it)
            tbl.resizeRowsToContents()

        _populate("")
        filter_edit.textChanged.connect(_populate)
        lay.addWidget(tbl, stretch=1)

        btn_row = QHBoxLayout()
        btn_shortcuts = QPushButton("Klavye Kısayolları (F1)")
        btn_shortcuts.setObjectName("neutralBtn")
        btn_shortcuts.clicked.connect(lambda: (dlg.accept(), self.show_shortcuts_dialog()))
        btn_row.addWidget(btn_shortcuts)
        btn_row.addStretch()
        btn_close = QPushButton("Kapat")
        btn_close.setObjectName("primaryRedBtn")
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(dlg.accept)
        btn_row.addWidget(btn_close)
        lay.addLayout(btn_row)
        dlg.exec()

    def show_shortcuts_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Klavye Kısayolları - PDF Stüdyosu")
        dlg.setMinimumSize(540, 560)
        dlg.setStyleSheet(FLAT_DARK_STYLE)
        apply_dark_title_bar(dlg)
        lay = QVBoxLayout(dlg)
        title = QLabel("Klavye Kısayolları Rehberi")
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #FFFFFF; margin-bottom: 6px;")
        lay.addWidget(title)

        shortcuts_data = [
            ("Ctrl + O", "PDF Belgesi Aç"),
            ("Ctrl + S", "Farklı Kaydet (Editörde: Değişiklikleri Kaydet)"),
            ("Ctrl + P", "Belgeyi Yazdır"),
            ("Ctrl + D", "Belge Özellikleri (Boyut, Sayfa Ölçüsü, Fontlar)"),
            ("Ctrl + W / Ctrl + F4", "Aktif Belge Sekmesini Kapat"),
            ("Ctrl + Tab / Ctrl + Shift + Tab", "Açık PDF Sekmeleri Arasında Geçiş"),
            ("Ctrl + C / Ctrl + A", "Seçili Metni Kopyala / Sayfadaki Tüm Metni Seç"),
            ("Ctrl + F / F3 / Shift + F3", "Belgede Ara & Vurgula / Sonraki / Önceki Sonuç"),
            ("Ctrl + Fare Tekerleği", "İmleç Odaklı Yakınlaştır / Uzaklaştır"),
            ("Orta Fare Tuşu / El Aracı", "Yakınlaştırılmış Sayfayı Sürükleyerek Kaydır (Pan)"),
            ("Sürükle - Bırak", "PDF Dosyasını Pencereye Bırakarak Doğrudan Aç"),
            ("Tıklanabilir Bağlantılar", "PDF İçi Sayfa ve Web Bağlantılarını Tıklayarak Aç"),
            ("Ctrl + + / Ctrl + -", "Yakınlaştır / Uzaklaştır"),
            ("Ctrl + 0 / Ctrl + 1 / Ctrl + 2", "Sayfayı Sığdır / %100 Gerçek Boyut / Genişliğe Sığdır"),
            ("Space / Shift + Space", "Bir Ekran Aşağı / Yukarı Kaydır"),
            ("Page Down / Page Up / Sol / Sağ", "Sonraki / Önceki Sayfa"),
            ("Home / End / Ctrl + G", "İlk Sayfa / Son Sayfa / Sayfaya Git"),
            ("Ctrl + R / Ctrl + Shift + R", "Sayfayı 90° Sağa / Sola Döndür"),
            ("Ctrl + Z / Ctrl + Y / Ctrl + Shift + Z", "Doldur & İmzala: Geri Al / İleri Al"),
            ("Delete / Backspace", "Doldur & İmzala: Seçili Öğeyi Sil"),
            ("F4 / Ctrl + Shift + B", "İçindekiler & Sayfa Önizleme Panelini Aç / Kapat"),
            ("Ctrl + Shift + D", "Gece Okuma Modu (Karanlık) Aç / Kapat"),
            ("Ctrl + Shift + E", "Sepya Okuma Modu (Göz Koruma) Aç / Kapat"),
            ("Ctrl + B", "Sol Uygulama Kenar Çubuğunu Gizle / Göster"),
            ("F11 / Escape", "Tam Ekran Aç / Kapat / Seçimi ve Aramayı Temizle"),
            ("Alt + 1 ... Alt + 9 / Alt + 0", "Uygulama Araçları Arasında Hızlı Geçiş"),
            ("F1", "Bu Kısayol Rehberini Aç"),
        ]

        tbl = QTableWidget(len(shortcuts_data), 2)
        tbl.setHorizontalHeaderLabels(["Kısayol", "İşlev"])
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        for row_i, (k, desc) in enumerate(shortcuts_data):
            k_item = QTableWidgetItem(k)
            k_item.setForeground(QColor("#EF5350"))
            tbl.setItem(row_i, 0, k_item)
            tbl.setItem(row_i, 1, QTableWidgetItem(desc))
        lay.addWidget(tbl)

        close_btn = QPushButton("Kapat")
        close_btn.setObjectName("primaryRedBtn")
        close_btn.clicked.connect(dlg.accept)
        lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _if_viewer(self, fn):
        def _wrapped():
            if hasattr(self, "stack") and self.stack.currentIndex() == 1 and not self._is_typing_in_input():
                fn()
        return _wrapped

    def on_save_shortcut(self):
        if hasattr(self, "stack") and self.stack.currentIndex() == 4:
            self.editor_tab.save_edited_pdf()
        elif hasattr(self, "stack") and self.stack.currentIndex() == 1:
            self.doc_viewer_tab.save_as()

    def setup_shortcuts(self):
        # Zoom Shortcuts (Viewer tab)
        QShortcut(QKeySequence("Ctrl+="), self, activated=self._if_viewer(self.doc_viewer_tab.zoom_in))
        QShortcut(QKeySequence("Ctrl++"), self, activated=self._if_viewer(self.doc_viewer_tab.zoom_in))
        QShortcut(QKeySequence("Ctrl+-"), self, activated=self._if_viewer(self.doc_viewer_tab.zoom_out))
        QShortcut(QKeySequence("Ctrl+_"), self, activated=self._if_viewer(self.doc_viewer_tab.zoom_out))
        QShortcut(QKeySequence("Ctrl+0"), self, activated=self._if_viewer(self.doc_viewer_tab.reset_to_fit_page))
        QShortcut(QKeySequence("Ctrl+1"), self, activated=self._if_viewer(self.doc_viewer_tab.reset_to_actual_size))
        QShortcut(QKeySequence("Ctrl+2"), self, activated=self._if_viewer(self.doc_viewer_tab.reset_to_fit_width))

        # Page Navigation Shortcuts (Viewer tab)
        QShortcut(QKeySequence("Page Down"), self, activated=self._if_viewer(self.doc_viewer_tab.page_down_action))
        QShortcut(QKeySequence("Page Up"), self, activated=self._if_viewer(self.doc_viewer_tab.page_up_action))
        QShortcut(QKeySequence("Space"), self, activated=lambda: self.on_space_scroll(False))
        QShortcut(QKeySequence("Shift+Space"), self, activated=lambda: self.on_space_scroll(True))
        QShortcut(QKeySequence("Home"), self, activated=self._if_viewer(self.doc_viewer_tab.first_page))
        QShortcut(QKeySequence("End"), self, activated=self._if_viewer(self.doc_viewer_tab.last_page))
        QShortcut(QKeySequence("Ctrl+Home"), self, activated=self._if_viewer(self.doc_viewer_tab.first_page))
        QShortcut(QKeySequence("Ctrl+End"), self, activated=self._if_viewer(self.doc_viewer_tab.last_page))
        QShortcut(QKeySequence("Left"), self, activated=self._if_viewer(self.doc_viewer_tab.prev_page))
        QShortcut(QKeySequence("Right"), self, activated=self._if_viewer(self.doc_viewer_tab.next_page))
        QShortcut(QKeySequence("Ctrl+G"), self, activated=self._if_viewer(self.doc_viewer_tab.prompt_go_to_page))

        # Document, Print & Tab Shortcuts (Ctrl+O already bound via File->Open QAction!)
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self.on_save_shortcut)
        QShortcut(QKeySequence("Ctrl+P"), self, activated=self.trigger_print)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self.show_document_properties)
        QShortcut(QKeySequence("Ctrl+W"), self, activated=self._if_viewer(self.doc_viewer_tab.close_current_tab))
        QShortcut(QKeySequence("Ctrl+F4"), self, activated=self._if_viewer(self.doc_viewer_tab.close_current_tab))
        QShortcut(QKeySequence("Ctrl+Tab"), self, activated=self._if_viewer(self.doc_viewer_tab.next_tab))
        QShortcut(QKeySequence("Ctrl+Shift+Tab"), self, activated=self._if_viewer(self.doc_viewer_tab.prev_tab))

        # Text Selection & Copy Shortcuts
        QShortcut(QKeySequence("Ctrl+C"), self, activated=self.on_copy_shortcut)
        QShortcut(QKeySequence("Ctrl+A"), self, activated=self.on_select_all_shortcut)

        # View, Reading Themes & Panels Shortcuts
        QShortcut(QKeySequence("F11"), self, activated=self.toggle_fullscreen)
        QShortcut(QKeySequence("Ctrl+B"), self, activated=self.toggle_sidebar)
        QShortcut(QKeySequence("F4"), self, activated=self._if_viewer(self.doc_viewer_tab.toggle_nav_drawer))
        QShortcut(QKeySequence("Ctrl+Shift+B"), self, activated=self._if_viewer(self.doc_viewer_tab.toggle_nav_drawer))
        QShortcut(QKeySequence("Ctrl+Shift+D"), self, activated=self._if_viewer(self.doc_viewer_tab.toggle_night_mode))
        QShortcut(QKeySequence("Ctrl+Shift+E"), self, activated=self._if_viewer(self.doc_viewer_tab.toggle_sepia_mode))
        QShortcut(QKeySequence("Ctrl+R"), self, activated=self._if_viewer(self.doc_viewer_tab.rotate_clockwise))
        QShortcut(QKeySequence("Ctrl+Shift+R"), self, activated=self._if_viewer(self.doc_viewer_tab.rotate_counter_clockwise))

        # Quick App Tool Switch (Alt+1 .. Alt+9, Alt+0 for Belge Araçları)
        for tab_i in range(9):
            QShortcut(QKeySequence(f"Alt+{tab_i + 1}"), self, activated=lambda idx=tab_i: self.switch_tab(idx))
        QShortcut(QKeySequence("Alt+0"), self, activated=lambda: self.switch_tab(9))

        # Search & Help Shortcuts
        QShortcut(QKeySequence("F3"), self, activated=self.on_search_next)
        QShortcut(QKeySequence("Shift+F3"), self, activated=self.on_search_prev)
        QShortcut(QKeySequence("F1"), self, activated=self.show_shortcuts_dialog)
        QShortcut(QKeySequence("Escape"), self, activated=self.on_escape_pressed)

    def show_document_properties(self):
        curr = self.doc_viewer_tab.get_current_doc() if hasattr(self, "doc_viewer_tab") else None
        if not curr or not curr.doc:
            QMessageBox.information(self, "Belge Özellikleri", "Özelliklerini görüntülemek için önce bir PDF belgesi açın.")
            return
        doc = curr.doc
        fpath = curr.fpath
        meta = doc.metadata or {}
        size_bytes = os.path.getsize(fpath) if os.path.exists(fpath) else 0
        size_str = f"{size_bytes / (1024 * 1024):.2f} MB ({size_bytes:,} bayt)" if size_bytes >= 1024 * 1024 else f"{size_bytes / 1024:.1f} KB ({size_bytes:,} bayt)"

        # Page dimensions of first page in mm
        pg_dim_str = "-"
        if len(doc) > 0:
            r = doc[0].rect
            w_mm = r.width * 25.4 / 72.0
            h_mm = r.height * 25.4 / 72.0
            paper = ""
            sw, sh = sorted((w_mm, h_mm))
            if abs(sw - 210) < 4 and abs(sh - 297) < 4:
                paper = " (A4)"
            elif abs(sw - 215.9) < 4 and abs(sh - 279.4) < 4:
                paper = " (Letter)"
            elif abs(sw - 297) < 4 and abs(sh - 420) < 4:
                paper = " (A3)"
            elif abs(sw - 148) < 4 and abs(sh - 210) < 4:
                paper = " (A5)"
            pg_dim_str = f"{w_mm:.1f} × {h_mm:.1f} mm{paper}"

        # Collect unique font names (up to first 20 pages for speed)
        fonts = set()
        for pi in range(min(len(doc), 20)):
            try:
                for f_info in doc[pi].get_fonts():
                    fname = str(f_info[3] or "").split("+")[-1].strip()
                    if fname:
                        fonts.add(fname)
            except Exception:
                pass
        font_list_str = ", ".join(sorted(fonts)) if fonts else "Bulunamadı"

        dlg = QDialog(self)
        dlg.setWindowTitle(f"Belge Özellikleri — {curr.filename}")
        dlg.resize(520, 460)
        dlg.setStyleSheet(FLAT_DARK_STYLE)
        apply_dark_title_bar(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(10)

        rows = [
            ("Dosya Adı", curr.filename),
            ("Konum", fpath),
            ("Dosya Boyutu", size_str),
            ("Sayfa Sayısı", str(len(doc))),
            ("Sayfa Boyutu", pg_dim_str),
            ("PDF Sürümü", meta.get("format") or "PDF"),
            ("Şifreleme", "Şifreli (Parola Korumalı)" if doc.is_encrypted else "Şifresiz"),
            ("Başlık", meta.get("title") or "-"),
            ("Yazar", meta.get("author") or "-"),
            ("Konu", meta.get("subject") or "-"),
            ("Oluşturucu", meta.get("creator") or "-"),
            ("Üretici", meta.get("producer") or "-"),
        ]
        tbl = QTableWidget(len(rows), 2)
        tbl.setHorizontalHeaderLabels(["Özellik", "Değer"])
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tbl.setStyleSheet("QTableWidget { background-color: #161616; color: #E2E2E2; border: 1px solid #2E2E2E; gridline-color: #262626; }")
        for idx_r, (k, v) in enumerate(rows):
            k_it = QTableWidgetItem(k)
            k_it.setForeground(QColor("#AAAAAA"))
            tbl.setItem(idx_r, 0, k_it)
            tbl.setItem(idx_r, 1, QTableWidgetItem(str(v)))
        lay.addWidget(tbl, stretch=1)

        flbl = QLabel(f"Gömülü Yazı Tipleri ({len(fonts)}):")
        flbl.setStyleSheet("color: #CCCCCC; font-weight: bold; font-size: 12px;")
        lay.addWidget(flbl)

        fbox = QTextEdit()
        fbox.setReadOnly(True)
        fbox.setPlainText(font_list_str)
        fbox.setMaximumHeight(68)
        fbox.setStyleSheet("background-color: #161616; color: #CCCCCC; border: 1px solid #2E2E2E; border-radius: 4px; font-size: 11px;")
        lay.addWidget(fbox)

        btn_close = QPushButton("Kapat")
        btn_close.setObjectName("primaryRedBtn")
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(dlg.accept)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(btn_close)
        lay.addLayout(btn_row)
        dlg.exec()

    def check_for_updates(self, manual=False):
        if not GITHUB_REPO.strip():
            if manual:
                QMessageBox.information(
                    self,
                    "Güncelleme Kontrolü",
                    f"Mevcut Sürüm: v{APP_VERSION}\n\n"
                    "Uzaktan güncelleme deposu (GITHUB_REPO) henüz bağlanmamış.\n"
                    "GitHub depo adı eklendiğinde yeni sürümler buradan otomatik bildirilir."
                )
            return
        if self._update_thread and self._update_thread.isRunning():
            return
        self._update_manual = manual
        if manual:
            self.show_status("Güncellemeler kontrol ediliyor...")
        self._update_thread = UpdateCheckThread(GITHUB_REPO.strip(), APP_VERSION, self)
        self._update_thread.result_ready.connect(self._on_update_check_done)
        self._update_thread.start()

    def _on_update_check_done(self, ok, has_update, info):
        manual = getattr(self, "_update_manual", False)
        if not ok:
            if manual:
                QMessageBox.warning(self, "Güncelleme Kontrolü", f"Güncelleme sunucusuna ulaşılamadı:\n{info.get('error', 'Bilinmeyen hata')}")
            return
        if not has_update:
            if manual:
                QMessageBox.information(self, "Güncelsiniz", f"PDF Stüdyosu'nun en güncel sürümünü kullanıyorsunuz (v{APP_VERSION}).")
            return
        latest_ver = info.get("version", "")
        if not manual:
            skipped = AppSettingsStore.load().get("skipped_version", "")
            if skipped == latest_ver:
                return
        dlg = UpdateDialog(APP_VERSION, info, parent=self)
        dlg.exec()

    def show_about(self):
        QMessageBox.about(
            self,
            "PDF Stüdyosu Hakkında",
            f"PDF Stüdyosu Masaüstü Yazılımı\n\nSürüm: v{APP_VERSION}\nPlatform: {sys.platform}"
        )


def _parse_semver(ver_str):
    nums = [int(x) for x in re.findall(r"\d+", str(ver_str or "0"))]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


class UpdateCheckThread(QThread):
    result_ready = pyqtSignal(bool, bool, dict)  # ok, has_update, info

    def __init__(self, repo, current_version, parent=None):
        super().__init__(parent)
        self.repo = repo
        self.current_version = current_version

    def run(self):
        url = f"https://api.github.com/repos/{self.repo}/releases/latest"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"PDFStudyo/{self.current_version}"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            tag = str(data.get("tag_name") or "").strip()
            latest = tag.lstrip("vV")
            has_upd = _parse_semver(latest) > _parse_semver(self.current_version)
            assets = data.get("assets") or []
            dl_url = ""
            dl_name = ""
            want_keys = ("portable.zip", ".zip") if sys.platform == "win32" else ("macos", ".dmg", ".zip")
            for k in want_keys:
                for a in assets:
                    aname = str(a.get("name", "")).lower()
                    if k in aname and a.get("browser_download_url"):
                        dl_url = a["browser_download_url"]
                        dl_name = a.get("name", "")
                        break
                if dl_url:
                    break
            info = {
                "version": latest,
                "tag": tag,
                "notes": str(data.get("body") or "Yeni sürüm iyileştirmeleri ve hata düzeltmeleri içerir.").strip(),
                "html_url": str(data.get("html_url") or f"https://github.com/{self.repo}/releases"),
                "download_url": dl_url,
                "download_name": dl_name,
            }
            self.result_ready.emit(True, has_upd, info)
        except Exception as e:
            self.result_ready.emit(False, False, {"error": str(e)})


class UpdateDownloadThread(QThread):
    progress = pyqtSignal(int)
    finished_dl = pyqtSignal(bool, str)

    def __init__(self, url, dest_path, parent=None):
        super().__init__(parent)
        self.url = url
        self.dest_path = dest_path

    def run(self):
        try:
            req = urllib.request.Request(self.url, headers={"User-Agent": f"PDFStudyo/{APP_VERSION}"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                downloaded = 0
                with open(self.dest_path, "wb") as f_out:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        f_out.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            self.progress.emit(min(99, int(downloaded * 100 / total)))
            self.progress.emit(100)
            self.finished_dl.emit(True, self.dest_path)
        except Exception as e:
            self.finished_dl.emit(False, str(e))


class UpdateDialog(QDialog):
    """Non-intrusive optional update dialog: Update Now, Later, or Skip This Version."""
    def __init__(self, current_ver, info, parent=None):
        super().__init__(parent)
        self.info = info
        self.dl_thread = None
        self.setWindowTitle(f"Yeni Sürüm Mevcut — v{info.get('version', '')}")
        self.setMinimumSize(460, 320)
        self.setStyleSheet(FLAT_DARK_STYLE)
        apply_dark_title_bar(self)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(10)

        hdr = QLabel(f"PDF Stüdyosu v{info.get('version', '')} Yayınlandı!")
        hdr.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        lay.addWidget(hdr)

        sub = QLabel(f"Mevcut sürümünüz: v{current_ver}  →  Yeni sürüm: v{info.get('version', '')}")
        sub.setStyleSheet("color: #AAAAAA; font-size: 12px;")
        lay.addWidget(sub)

        notes = QTextEdit()
        notes.setReadOnly(True)
        notes.setPlainText(info.get("notes", ""))
        lay.addWidget(notes, stretch=1)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        lay.addWidget(self.progress)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #81C784; font-size: 11px;")
        lay.addWidget(self.status_lbl)

        btn_row = QHBoxLayout()
        self.btn_skip = QPushButton("Bu Sürümü Atla")
        self.btn_skip.setObjectName("neutralBtn")
        self.btn_skip.clicked.connect(self._skip_version)
        btn_row.addWidget(self.btn_skip)

        btn_row.addStretch()

        self.btn_later = QPushButton("Daha Sonra")
        self.btn_later.setObjectName("neutralBtn")
        self.btn_later.clicked.connect(self.reject)
        btn_row.addWidget(self.btn_later)

        self.btn_update = QPushButton("Şimdi Güncelle")
        self.btn_update.setObjectName("primaryRedBtn")
        self.btn_update.clicked.connect(self._start_update)
        btn_row.addWidget(self.btn_update)
        lay.addLayout(btn_row)

    def _skip_version(self):
        cfg = AppSettingsStore.load()
        cfg["skipped_version"] = self.info.get("version", "")
        AppSettingsStore.save(cfg)
        self.reject()

    def _start_update(self):
        dl_url = self.info.get("download_url", "")
        if not dl_url:
            QDesktopServices.openUrl(QUrl(self.info.get("html_url", "")))
            self.accept()
            return
        fname = self.info.get("download_name") or "PDF_Studyo_Update.zip"
        dest = os.path.join(tempfile.gettempdir(), fname)
        self.btn_update.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self.status_lbl.setText("Güncelleme indiriliyor...")
        self.dl_thread = UpdateDownloadThread(dl_url, dest, self)
        self.dl_thread.progress.connect(self.progress.setValue)
        self.dl_thread.finished_dl.connect(self._on_downloaded)
        self.dl_thread.start()

    def _on_downloaded(self, ok, path_or_err):
        if not ok:
            self.btn_update.setEnabled(True)
            self.btn_skip.setEnabled(True)
            self.status_lbl.setText("")
            QMessageBox.critical(self, "İndirme Hatası", f"Güncelleme indirilemedi:\n{path_or_err}")
            return
        if sys.platform == "win32" and getattr(sys, "frozen", False) and path_or_err.lower().endswith(".zip"):
            try:
                app_dir = os.path.dirname(os.path.abspath(sys.executable))
                exe_path = os.path.abspath(sys.executable)
                extract_tmp = os.path.join(tempfile.gettempdir(), "pdf_studyo_upd_extract")
                bat_path = os.path.join(tempfile.gettempdir(), "pdf_studyo_apply_update.bat")
                bat_content = (
                    "@echo off\r\n"
                    "timeout /t 2 /nobreak >nul\r\n"
                    f'if exist "{extract_tmp}" rmdir /s /q "{extract_tmp}"\r\n'
                    f'powershell -NoProfile -Command "Expand-Archive -Path \'{path_or_err}\' -DestinationPath \'{extract_tmp}\' -Force"\r\n'
                    f'if exist "{extract_tmp}\\PDF_Studyo\\PDF_Studyo.exe" (\r\n'
                    f'    xcopy /e /y /i "{extract_tmp}\\PDF_Studyo\\*" "{app_dir}\\" >nul\r\n'
                    ") else (\r\n"
                    f'    xcopy /e /y /i "{extract_tmp}\\*" "{app_dir}\\" >nul\r\n'
                    ")\r\n"
                    f'start "" "{exe_path}"\r\n'
                    f'rmdir /s /q "{extract_tmp}"\r\n'
                    "exit\r\n"
                )
                with open(bat_path, "w", encoding="utf-8") as bf:
                    bf.write(bat_content)
                subprocess.Popen(["cmd", "/c", bat_path], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                QApplication.instance().quit()
                return
            except Exception as e:
                QMessageBox.warning(self, "Uyarı", f"Otomatik kurulum başlatılamadı, indirilen dosya açılıyor:\n{e}")
        elif sys.platform == "darwin" and getattr(sys, "frozen", False) and path_or_err.lower().endswith(".zip"):
            try:
                exe_abs = os.path.abspath(sys.executable)
                app_bundle = exe_abs
                while app_bundle and not app_bundle.endswith(".app"):
                    parent = os.path.dirname(app_bundle)
                    if parent == app_bundle:
                        app_bundle = ""
                        break
                    app_bundle = parent
                if app_bundle and os.path.isdir(app_bundle):
                    extract_tmp = os.path.join(tempfile.gettempdir(), "pdf_studyo_upd_extract")
                    sh_path = os.path.join(tempfile.gettempdir(), "pdf_studyo_apply_update.sh")
                    sh_content = (
                        "#!/bin/sh\n"
                        "sleep 2\n"
                        f'rm -rf "{extract_tmp}"\n'
                        f'mkdir -p "{extract_tmp}"\n'
                        f'ditto -x -k "{path_or_err}" "{extract_tmp}"\n'
                        f'NEW_APP=$(find "{extract_tmp}" -maxdepth 2 -name "*.app" | head -n 1)\n'
                        'if [ -n "$NEW_APP" ]; then\n'
                        f'  rm -rf "{app_bundle}"\n'
                        f'  mv "$NEW_APP" "{app_bundle}"\n'
                        f'  open "{app_bundle}"\n'
                        "fi\n"
                        f'rm -rf "{extract_tmp}"\n'
                    )
                    with open(sh_path, "w", encoding="utf-8") as sf:
                        sf.write(sh_content)
                    os.chmod(sh_path, 0o755)
                    subprocess.Popen(["/bin/sh", sh_path])
                    QApplication.instance().quit()
                    return
            except Exception as e:
                QMessageBox.warning(self, "Uyarı", f"macOS otomatik güncelleme başlatılamadı, indirilen klasör açılıyor:\n{e}")
        QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path_or_err)))
        QMessageBox.information(self, "İndirme Tamamlandı", f"Yeni sürüm indirildi:\n{path_or_err}")
        self.accept()


class PdfStudyoApplication(QApplication):
    """Handles macOS Finder QFileOpenEvent so double-clicking PDFs opens them directly."""
    file_open_requested = pyqtSignal(str)

    def event(self, ev):
        if ev.type() == QEvent.Type.FileOpen:
            fpath = ev.file()
            if fpath and os.path.exists(fpath) and fpath.lower().endswith(".pdf"):
                self.file_open_requested.emit(fpath)
                return True
        return super().event(ev)


def main():
    app = PdfStudyoApplication(sys.argv)
    app.setApplicationName("PDF Stüdyosu")
    app_icon = QIcon(APP_ICON_PATH)
    if app_icon.isNull() and os.path.exists(APP_LOGO_PATH):
        app_icon = QIcon(APP_LOGO_PATH)
    app.setWindowIcon(app_icon)

    pdf_args = []
    if len(sys.argv) > 1:
        for raw_arg in sys.argv[1:]:
            arg = os.path.abspath(raw_arg.strip().strip('"'))
            if os.path.exists(arg) and arg.lower().endswith(".pdf"):
                pdf_args.append(arg)

    # Single-Instance check: forward PDFs to running window as new tabs
    server_name = "PDF_Studyo_SingleInstance_v1"
    if QT_NETWORK_AVAILABLE:
        probe = QLocalSocket()
        probe.connectToServer(server_name)
        if probe.waitForConnected(150):
            payload = json.dumps(pdf_args if pdf_args else ["__RAISE__"]).encode("utf-8")
            probe.write(payload)
            probe.flush()
            probe.waitForBytesWritten(300)
            probe.disconnectFromServer()
            sys.exit(0)

    window = MainWindow()
    window.setWindowIcon(app_icon)
    set_windows_taskbar_icon(int(window.winId()))
    app.file_open_requested.connect(window.open_file_from_cmd)

    local_server = None
    if QT_NETWORK_AVAILABLE:
        QLocalServer.removeServer(server_name)
        local_server = QLocalServer(app)
        if local_server.listen(server_name):
            def _on_new_instance_msg():
                incoming = []
                while local_server.hasPendingConnections():
                    sock = local_server.nextPendingConnection()
                    if sock.bytesAvailable() > 0 or sock.waitForReadyRead(300):
                        raw = bytes(sock.readAll()).decode("utf-8", errors="ignore")
                        try:
                            items = json.loads(raw)
                            if isinstance(items, list):
                                incoming.extend(items)
                        except Exception:
                            pass
                    sock.disconnectFromServer()
                    sock.deleteLater()
                if incoming:
                    def _handle_incoming():
                        if window.isMinimized():
                            window.showNormal()
                        window.raise_()
                        window.activateWindow()
                        for p in incoming:
                            if p != "__RAISE__" and os.path.exists(p) and p.lower().endswith(".pdf"):
                                window.open_file_from_cmd(p)
                    QTimer.singleShot(0, _handle_incoming)
            local_server.newConnection.connect(_on_new_instance_msg)

    window.show()

    if pdf_args:
        def _open_startup_pdfs():
            for p in pdf_args:
                window.open_file_from_cmd(p)
        QTimer.singleShot(50, _open_startup_pdfs)

    exit_code = app.exec()
    if local_server:
        local_server.close()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
