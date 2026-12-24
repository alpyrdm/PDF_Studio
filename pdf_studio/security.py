from pdf_studio.core import *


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


