import os
import sys
import subprocess
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
logo_png_path = os.path.join(BASE_DIR, "logo_transparent.png")
if not os.path.exists(logo_png_path):
    logo_png_path = os.path.join(BASE_DIR, "logo_raw.png")

ico_path = os.path.join(BASE_DIR, "app_icon.ico")
if os.path.exists(logo_png_path) and not os.path.exists(ico_path):
    img = Image.open(logo_png_path)
    img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])

exe_path = os.path.join(BASE_DIR, "dist", "PDF_Studyo", "PDF_Studyo.exe")
target_path = exe_path if os.path.exists(exe_path) else sys.executable
args = "" if os.path.exists(exe_path) else f'"{os.path.join(BASE_DIR, "pdf_app.py")}"'

desktop = os.path.join(os.path.expanduser("~"), "Desktop")
shortcut_path = os.path.join(desktop, "PDF Stüdyosu.lnk")

ps_script = f"""
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "{target_path}"
$Shortcut.Arguments = '{args}'
$Shortcut.WorkingDirectory = "{os.path.dirname(target_path)}"
$Shortcut.IconLocation = "{ico_path},0"
$Shortcut.Description = "PDF Stüdyosu Masaüstü Uygulaması"
$Shortcut.Save()
"""
subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
print("Masaüstü kısayolu oluşturuldu:", shortcut_path)
