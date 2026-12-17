import os
import shutil
import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        raise ValueError('Uso: python scripts/compilar_reel.py "NOMBRE_DEL_TEMA"')

    tema = sys.argv[1]
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base_dir)

    npx_cmd = shutil.which("npx") or shutil.which("npx.cmd") or "npx"
    py = sys.executable

    pasos = [
        ("1/4 Renderizando video base con HyperFrames...", [npx_cmd, "hyperframes", "render", "-c", "src/index.html", "-f", "60", "-o", "output/video_base.mp4"]),
        ("2/4 Generando portada...", [py, "scripts/generar_portada.py", "src/portada.html", "output/portada.png"]),
        ("3/4 Mezclando audio y portada...", [py, "scripts/mezclar_audio.py", "output/video_base.mp4", "output/voz.mp3", "output/reel_final.mp4"]),
        ("4/4 Exportando paquete final...", [py, "scripts/exportar_reel.py", tema]),
    ]

    for titulo, cmd in pasos:
        print(f"\n=== {titulo} ===")
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
