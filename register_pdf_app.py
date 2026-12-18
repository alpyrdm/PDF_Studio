import os
import sys
import winreg

def register_pdf_association():
    pythonw_path = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    script_path = r"c:\Users\Okul\Desktop\PDF denemesi\pdf_app.py"
    cmd_str = f'"{pythonw_path}" "{script_path}" "%1"'
    exe_path = r"c:\Users\Okul\Desktop\PDF denemesi\dist\PDF_Studyo\PDF_Studyo.exe"
    exe_cmd_str = f'"{exe_path}" "%1"'
    ico_path = r"c:\Users\Okul\Desktop\PDF denemesi\app_icon.ico"

    try:
        # 1. Register ProgID PDFStudyo.Document
        key_prog = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\PDFStudyo.Document")
        winreg.SetValue(key_prog, "", winreg.REG_SZ, "PDF Stüdyosu Belgesi")

        key_icon = winreg.CreateKey(key_prog, "DefaultIcon")
        winreg.SetValue(key_icon, "", winreg.REG_SZ, f'"{ico_path}"')

        key_cmd = winreg.CreateKey(key_prog, r"shell\open\command")
        winreg.SetValue(key_cmd, "", winreg.REG_SZ, cmd_str)

        # 2. Add to Applications registration for Windows Open With list
        for app_name, command_line in [("PDF_Studyo.exe", exe_cmd_str), ("pythonw.exe", cmd_str)]:
            key_app = winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\Applications\\{app_name}")
            winreg.SetValueEx(key_app, "FriendlyAppName", 0, winreg.REG_SZ, "PDF Stüdyosu")
            
            key_app_icon = winreg.CreateKey(key_app, "DefaultIcon")
            winreg.SetValue(key_app_icon, "", winreg.REG_SZ, f'"{ico_path}"')

            key_app_cmd = winreg.CreateKey(key_app, r"shell\open\command")
            winreg.SetValue(key_app_cmd, "", winreg.REG_SZ, command_line)

            key_supp = winreg.CreateKey(key_app, "SupportedTypes")
            winreg.SetValueEx(key_supp, ".pdf", 0, winreg.REG_SZ, "")

        # 3. Add to Windows Explorer FileExts .pdf OpenWithList & OpenWithProgids
        key_openwith = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.pdf\OpenWithList")
        winreg.SetValueEx(key_openwith, "a", 0, winreg.REG_SZ, "PDF_Studyo.exe")
        winreg.SetValueEx(key_openwith, "b", 0, winreg.REG_SZ, "pythonw.exe")
        winreg.SetValueEx(key_openwith, "MRUList", 0, winreg.REG_SZ, "ab")

        key_openprog = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.pdf\OpenWithProgids")
        winreg.SetValueEx(key_openprog, "PDFStudyo.Document", 0, winreg.REG_NONE, b"")

        # 4. Right-Click Context Menu "PDF Stüdyosu ile Aç"
        key_ctx = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\SystemFileAssociations\.pdf\Shell\PDF Stüdyosu ile Aç")
        winreg.SetValueEx(key_ctx, "Icon", 0, winreg.REG_SZ, f'"{ico_path}"')
        
        key_ctx_cmd = winreg.CreateKey(key_ctx, "command")
        winreg.SetValue(key_ctx_cmd, "", winreg.REG_SZ, cmd_str)

        # 5. Notify Windows Shell
        try:
            import ctypes
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        except Exception:
            pass

        print("Windows Registry kayıtları genişletilmiş Birlikte Aç desteği ile güncellendi!")
    except Exception as e:
        print(f"Kayıt defteri güncellenirken hata oluştu: {str(e)}")

if __name__ == "__main__":
    register_pdf_association()
