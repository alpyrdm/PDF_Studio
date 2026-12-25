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
APP_VERSION = "1.1.1"
GITHUB_REPO = "alpyrdm/PDF_Studio"

# Application Base Directories and Asset Paths
if getattr(sys, 'frozen', False):
    APP_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
