import os
import sys
import winreg
import ctypes


def _delete_tree(root, subkey):
    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try:
                    child = winreg.EnumKey(k, 0)
                    _delete_tree(root, f"{subkey}\\{child}")
                except OSError:
                    break
        winreg.DeleteKey(root, subkey)
    except OSError:
        pass


def register_pdf_association(exe_path=None, ico_path=None):
    """
    Cleanly registers PDF Stüdyosu in Windows 10/11 'Birlikte Aç' (Open With),
    'Varsayılan Uygulamalar' and Right-Click Context Menu under HKEY_CURRENT_USER
    (no admin rights required, keeps Adobe/Edge/Chrome intact).
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if exe_path is None:
        if getattr(sys, "frozen", False):
            exe_path = sys.executable
        else:
            cand = os.path.join(base_dir, "dist", "PDF_Studyo", "PDF_Studyo.exe")
            exe_path = cand if os.path.exists(cand) else sys.executable

    exe_path = os.path.abspath(exe_path)

    if ico_path is None:
        for cand_ico in (
            os.path.join(os.path.dirname(exe_path), "app_icon.ico"),
            os.path.join(os.path.dirname(exe_path), "_internal", "app_icon.ico"),
            os.path.join(base_dir, "app_icon.ico"),
        ):
            if os.path.exists(cand_ico):
                ico_path = os.path.abspath(cand_ico)
                break
        else:
            ico_path = exe_path

    exe_name = os.path.basename(exe_path)
    cmd_str = f'"{exe_path}" "%1"'

    # 1. ProgID: HKCU\Software\Classes\PDFStudyo.Document (matching ChromePDF/MSEdgePDF structure)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, "PDF Stüdyosu Belgesi")
        winreg.SetValueEx(k, "FriendlyTypeName", 0, winreg.REG_SZ, "PDF Belgesi (PDF Stüdyosu)")
        winreg.SetValueEx(k, "AppUserModelId", 0, winreg.REG_SZ, "PDFStudyo.DesktopApp.Unique.v1")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\Application") as k:
        winreg.SetValueEx(k, "AppUserModelId", 0, winreg.REG_SZ, "PDFStudyo.DesktopApp.Unique.v1")
        winreg.SetValueEx(k, "ApplicationName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        winreg.SetValueEx(k, "ApplicationDescription", 0, winreg.REG_SZ, "PDF Stüdyosu Masaüstü PDF Okuyucu ve Düzenleyici")
        winreg.SetValueEx(k, "ApplicationCompany", 0, winreg.REG_SZ, "PDF Stüdyosu")
        winreg.SetValueEx(k, "ApplicationIcon", 0, winreg.REG_SZ, f"{ico_path},0")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\DefaultIcon") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, f"{ico_path},0")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\shell\open") as k:
        winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, f"{ico_path},0")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\shell\open\command") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)

    # 2. Applications registration (ONLY for PDF_Studyo.exe, never hijack pythonw.exe!)
    if exe_name.lower() == "pdf_studyo.exe":
        app_key_path = f"Software\\Classes\\Applications\\{exe_name}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_key_path) as k:
            winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\DefaultIcon") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, f"{ico_path},0")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\shell\\open") as k:
            winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
            winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, f"{ico_path},0")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\shell\\open\\command") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\SupportedTypes") as k:
            winreg.SetValueEx(k, ".pdf", 0, winreg.REG_SZ, "")

        # App Paths entry
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Microsoft\\Windows\\CurrentVersion\\App Paths\\{exe_name}") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, exe_path)
            winreg.SetValueEx(k, "Path", 0, winreg.REG_SZ, os.path.dirname(exe_path))

        # OpenWithList under HKCU\Software\Classes\.pdf\OpenWithList\PDF_Studyo.exe
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\.pdf\\OpenWithList\\{exe_name}") as k:
            pass

        # Put PDF_Studyo.exe at top of Explorer FileExts\.pdf\OpenWithList (without wiping Adobe/Chrome!)
        try:
            owl_path = r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.pdf\OpenWithList"
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, owl_path) as k:
                existing = {}
                mru = ""
                idx = 0
                while True:
                    try:
                        name, val, _ = winreg.EnumValue(k, idx)
                        if name == "MRUList":
                            mru = str(val)
                        elif len(name) == 1:
                            existing[name] = str(val)
                        idx += 1
                    except OSError:
                        break

                # Find or assign a letter for PDF_Studyo.exe
                pdf_letter = None
                for ltr, val in existing.items():
                    if val.lower() == exe_name.lower():
                        pdf_letter = ltr
                        break
                if pdf_letter is None:
                    for ch in "abcdefghijklmnopqrstuvwxyz":
                        if ch not in existing:
                            pdf_letter = ch
                            winreg.SetValueEx(k, pdf_letter, 0, winreg.REG_SZ, exe_name)
                            existing[pdf_letter] = exe_name
                            break

                # Rebuild MRUList with PDF_Studyo.exe first and stale pythonw.exe removed
                new_mru = pdf_letter
                for ch in mru:
                    if ch != pdf_letter and ch in existing and existing[ch].lower() != "pythonw.exe":
                        new_mru += ch
                winreg.SetValueEx(k, "MRUList", 0, winreg.REG_SZ, new_mru)
        except Exception:
            pass

    # 3. Official Windows 10/11 RegisteredApplications & Capabilities
    cap_path = r"Software\PDFStudyo\Capabilities"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, cap_path) as k:
        winreg.SetValueEx(k, "ApplicationName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        winreg.SetValueEx(k, "ApplicationDescription", 0, winreg.REG_SZ, "PDF Stüdyosu Masaüstü PDF Okuyucu ve Düzenleyici")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{cap_path}\\FileAssociations") as k:
        winreg.SetValueEx(k, ".pdf", 0, winreg.REG_SZ, "PDFStudyo.Document")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\RegisteredApplications") as k:
        winreg.SetValueEx(k, "PDF Stüdyosu", 0, winreg.REG_SZ, cap_path)

    # 4. Register in OpenWithProgids (REG_SZ "" like ChromePDF/MSEdgePDF)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\.pdf\OpenWithProgids") as k:
        winreg.SetValueEx(k, "PDFStudyo.Document", 0, winreg.REG_SZ, "")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.pdf\OpenWithProgids") as k:
        winreg.SetValueEx(k, "PDFStudyo.Document", 0, winreg.REG_NONE, b"")

    # 5. Direct Right-Click Context Menu: "PDF Stüdyosu ile Aç" (ASCII key + MUIVerb)
    _delete_tree(winreg.HKEY_CURRENT_USER, r"Software\Classes\SystemFileAssociations\.pdf\Shell\PDF Stüdyosu ile Aç")
    ctx_path = r"Software\Classes\SystemFileAssociations\.pdf\shell\PDFStudyoOpen"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, ctx_path) as k:
        winreg.SetValue(k, "", winreg.REG_SZ, "PDF Stüdyosu ile Aç")
        winreg.SetValueEx(k, "MUIVerb", 0, winreg.REG_SZ, "PDF Stüdyosu ile Aç")
        winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, ico_path)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{ctx_path}\\command") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)

    # 6. Clean up legacy pythonw.exe hijacking
    _delete_tree(winreg.HKEY_CURRENT_USER, r"Software\Classes\Applications\pythonw.exe\SupportedTypes")

    # 7. Notify Windows Shell to refresh Open With & Context Menu immediately
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
    except Exception:
        pass

    return exe_path


if __name__ == "__main__":
    p = register_pdf_association()
    print(f"PDF Stüdyosu Windows 'Birlikte Aç' ve 'Varsayılan Uygulamalar' listesine kaydedildi: {p}")
