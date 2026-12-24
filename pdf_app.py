"""PDF Stüdyosu — Main Entrypoint & Window Orchestrator."""
from pdf_studio.core import *
from pdf_studio.core import _SVG_PATHS
from pdf_studio.viewer import *
from pdf_studio.editor import *
from pdf_studio.tools import *
from pdf_studio.security import *
from pdf_studio.updater import *
from pdf_studio.updater import _parse_semver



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
