from pdf_studio.core import *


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


