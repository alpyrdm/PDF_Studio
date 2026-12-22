import os
import sys
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ico_path = os.path.join(BASE_DIR, "app_icon.ico")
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
$Shortcut.Save()
"""
subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
print("Masaüstü kısayolu güncellendi:", shortcut_path)
