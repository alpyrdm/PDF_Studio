import os
import subprocess
from PIL import Image

# 1. Convert logo_transparent.png to Windows app_icon.ico
logo_png_path = r"c:\Users\Okul\Desktop\PDF denemesi\logo_transparent.png"
if not os.path.exists(logo_png_path):
    logo_png_path = r"c:\Users\Okul\Desktop\PDF denemesi\logo_raw.png"

ico_path = r"c:\Users\Okul\Desktop\PDF denemesi\app_icon.ico"

img = Image.open(logo_png_path)
icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save(ico_path, format="ICO", sizes=icon_sizes)
print(f"ICO icon file created: {ico_path}")

# 2. Create Desktop Shortcut using PowerShell WScript.Shell
desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop")
shortcut_path = os.path.join(desktop_dir, "PDF Stüdyosu.lnk")
target_script = r"c:\Users\Okul\Desktop\PDF denemesi\pdf_app.py"
work_dir = r"c:\Users\Okul\Desktop\PDF denemesi"

ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "pythonw.exe"
$Shortcut.Arguments = '"{target_script}"'
$Shortcut.WorkingDirectory = "{work_dir}"
$Shortcut.IconLocation = "{ico_path}"
$Shortcut.Description = "PDF Stüdyosu Masaüstü Uygulaması"
$Shortcut.Save()
"""

ps_cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script]
res = subprocess.run(ps_cmd, capture_output=True, text=True)

if res.returncode == 0:
    print(f"Masaüstü kısayolu başarıyla oluşturuldu: {shortcut_path}")
else:
    print(f"Hata: {res.stderr}")
