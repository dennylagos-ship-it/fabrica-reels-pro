import subprocess
import sys
import os
import shutil

html_path = os.path.abspath(sys.argv[1])
png_out = os.path.abspath(sys.argv[2])

# Buscar Chrome o Edge instalado en Windows
navegadores = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

browser = next((b for b in navegadores if os.path.exists(b)), shutil.which("chrome") or shutil.which("msedge"))

if not browser:
    raise FileNotFoundError("No se encontró Chrome ni Edge para renderizar la portada.")

cmd = [
    browser,
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1080,1920",
    "--force-device-scale-factor=1",
    f"--screenshot={png_out}",
    f"file:///{html_path.replace(os.sep, '/')}"
]

subprocess.run(cmd, check=True)
print(f"Portada generada exitosamente en: {png_out}")
