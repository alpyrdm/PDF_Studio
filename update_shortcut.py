import os
import sys
import subprocess

ico_path = r"c:\Users\Okul\Desktop\PDF denemesi\app_icon.ico"
script_path = r"c:\Users\Okul\Desktop\PDF denemesi\pdf_app.py"
pythonw_path = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")

desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop")
shortcut_path = os.path.join(desktop_dir, "PDF Stüdyosu.lnk")

ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "{pythonw_path}"
$Shortcut.Arguments = '"{script_path}"'
$Shortcut.WorkingDirectory = "{r"c:\Users\Okul\Desktop\PDF denemesi"}"
$Shortcut.IconLocation = "{ico_path}"
$Shortcut.Description = "PDF Stüdyosu Masaüstü Uygulaması"
$Shortcut.Save()
"""

ps_cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script]
res = subprocess.run(ps_cmd, capture_output=True, text=True)

if res.returncode == 0:
    print(f"Masaüstü kısayolu güvenli pythonw ile güncellendi: {shortcut_path}")
else:
    print(f"Hata: {res.stderr}")
