from pdf_studio.core import *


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

