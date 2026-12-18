import os
import sys
import winreg
import ctypes


def register_pdf_association(exe_path=None, ico_path=None):
    """
    Cleanly registers PDF Stüdyosu in Windows 10/11 'Birlikte Aç' (Open With) and 'Varsayılan Uygulamalar'
    under HKEY_CURRENT_USER (no admin rights required, does NOT overwrite Adobe/Edge/Chrome or pythonw.exe!).
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if exe_path is None:
        if getattr(sys, "frozen", False):
            exe_path = sys.executable
        else:
            cand = os.path.join(base_dir, "dist", "PDF_Studyo", "PDF_Studyo.exe")
            exe_path = cand if os.path.exists(cand) else sys.executable

    if ico_path is None:
        for cand_ico in (
            os.path.join(os.path.dirname(exe_path), "app_icon.ico"),
            os.path.join(os.path.dirname(exe_path), "_internal", "app_icon.ico"),
            os.path.join(base_dir, "app_icon.ico"),
        ):
            if os.path.exists(cand_ico):
                ico_path = cand_ico
                break
        else:
            ico_path = exe_path

    exe_name = os.path.basename(exe_path)
    cmd_str = f'"{exe_path}" "%1"'

    # 1. ProgID: HKCU\Software\Classes\PDFStudyo.Document
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, "PDF Stüdyosu Belgesi")
        winreg.SetValueEx(k, "FriendlyTypeName", 0, winreg.REG_SZ, "PDF Belgesi (PDF Stüdyosu)")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\DefaultIcon") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, f'"{ico_path}",0')
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\shell\open") as k:
        winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document\shell\open\command") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)

    # 2. Applications registration (ONLY for PDF_Studyo.exe, never hijack pythonw.exe!)
    if exe_name.lower() == "pdf_studyo.exe":
        app_key_path = f"Software\\Classes\\Applications\\{exe_name}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_key_path) as k:
            winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\DefaultIcon") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, f'"{ico_path}",0')
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\shell\\open") as k:
            winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\shell\\open\\command") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{app_key_path}\\SupportedTypes") as k:
            winreg.SetValueEx(k, ".pdf", 0, winreg.REG_SZ, "")

        # App Paths entry
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Microsoft\\Windows\\CurrentVersion\\App Paths\\{exe_name}") as k:
            winreg.SetValue(k, "", winreg.REG_SZ, exe_path)
            winreg.SetValueEx(k, "Path", 0, winreg.REG_SZ, os.path.dirname(exe_path))

    # 3. Official Windows 10/11 RegisteredApplications & Capabilities (makes it appear in Open With & Default Apps!)
    cap_path = r"Software\PDFStudyo\Capabilities"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, cap_path) as k:
        winreg.SetValueEx(k, "ApplicationName", 0, winreg.REG_SZ, "PDF Stüdyosu")
        winreg.SetValueEx(k, "ApplicationDescription", 0, winreg.REG_SZ, "PDF Stüdyosu Masaüstü PDF Okuyucu ve Düzenleyici")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{cap_path}\\FileAssociations") as k:
        winreg.SetValueEx(k, ".pdf", 0, winreg.REG_SZ, "PDFStudyo.Document")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\RegisteredApplications") as k:
        winreg.SetValueEx(k, "PDF Stüdyosu", 0, winreg.REG_SZ, cap_path)

    # 4. Register in HKCU\Software\Classes\.pdf\OpenWithProgids (non-destructive, keeps Edge/Adobe/Chrome!)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\.pdf\OpenWithProgids") as k:
        winreg.SetValueEx(k, "PDFStudyo.Document", 0, winreg.REG_NONE, b"")

    # 5. Direct Right-Click Context Menu: "PDF Stüdyosu ile Aç"
    ctx_path = r"Software\Classes\SystemFileAssociations\.pdf\Shell\PDF Stüdyosu ile Aç"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, ctx_path) as k:
        winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, f'"{ico_path}"')
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{ctx_path}\\command") as k:
        winreg.SetValue(k, "", winreg.REG_SZ, cmd_str)

    # 6. Clean up any legacy pythonw.exe hijacking from older register_pdf_app.py runs
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\Applications\pythonw.exe\SupportedTypes")
    except Exception:
        pass

    # 7. Notify Windows Shell to refresh Open With menu immediately
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
    except Exception:
        pass

    return exe_path


if __name__ == "__main__":
    p = register_pdf_association()
    print(f"PDF Stüdyosu Windows 'Birlikte Aç' ve 'Varsayılan Uygulamalar' listesine kaydedildi: {p}")
