import os
import re
import shutil
import sys
import unicodedata
import winreg
from datetime import datetime

if len(sys.argv) < 2:
    raise ValueError("Debes indicar el nombre del tema. Ejemplo: python scripts/exportar_reel.py \"Escala de Glasgow\"")

tema_raw = sys.argv[1].strip()

# Limpiar acentos y caracteres inválidos para nombre de carpeta en Windows
tema_norm = unicodedata.normalize("NFKD", tema_raw).encode("ASCII", "ignore").decode("ASCII")
tema_limpio = re.sub(r"[^a-zA-Z0-9\s_-]", "", tema_norm)
tema_limpio = re.sub(r"\s+", "_", tema_limpio).strip("_")[:60] or "Reel_Sin_Titulo"

# Obtener la ruta real de "My Video" desde el registro de Windows (soporta C: o unidad externa G:)
try:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
        videos_dir, _ = winreg.QueryValueEx(key, "My Video")
        videos_dir = os.path.expandvars(videos_dir)
except Exception:
    videos_dir = os.path.join(os.path.expanduser("~"), "Videos")

fecha = datetime.now().strftime("%Y-%m-%d")
nombre_carpeta = f"{fecha}_{tema_limpio}"
destino = os.path.join(videos_dir, "Reels_Producidos", nombre_carpeta)
os.makedirs(destino, exist_ok=True)

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
output_dir = os.path.join(base_dir, "output")

archivos = [
    ("reel_final.mp4", f"{tema_limpio}.mp4"),
    ("portada.png", f"{tema_limpio}_portada.png"),
    ("post.txt", f"{tema_limpio}_post.txt"),
]

copiados = []
for origen_nombre, destino_nombre in archivos:
    src = os.path.join(output_dir, origen_nombre)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(destino, destino_nombre))
        copiados.append(destino_nombre)

print(f"Paquete exportado correctamente a: {destino}")
print(f"Archivos guardados: {copiados}")
