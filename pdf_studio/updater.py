from pdf_studio.core import *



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

