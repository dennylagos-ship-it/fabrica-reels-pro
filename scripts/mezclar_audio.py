import os
import random
import subprocess
import sys

video_in = sys.argv[1]
voz_in = sys.argv[2]
video_out = sys.argv[3]

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
music_dir = os.path.join(base_dir, "assets", "music")
portada_path = os.path.join(base_dir, "output", "portada.png")
historial_path = os.path.join(music_dir, ".ultima_pista.txt")

extensiones = (".mp3", ".wav", ".m4a", ".ogg", ".aac", ".flac")
sin_musica = "--sin-musica" in sys.argv
pistas = [] if sin_musica else ([
    os.path.join(music_dir, f)
    for f in os.listdir(music_dir)
    if f.lower().endswith(extensiones)
] if os.path.exists(music_dir) else [])

print(f"Pistas detectadas en assets/music ({len(pistas)}): {[os.path.basename(p) for p in pistas]}")

tiene_portada = os.path.exists(portada_path)
if tiene_portada:
    print("Portada detectada: se incrustará en los primeros 0.25s (15 fotogramas) para TikTok/YouTube.")

cmd = ["ffmpeg", "-y", "-i", video_in, "-i", voz_in]

# Construir filtro de video (si existe portada.png, la superpone de t=0 a t=0.25)
if tiene_portada:
    cmd.extend(["-i", portada_path])
    video_filter = "[2:v]scale=1080:1920[p];[0:v][p]overlay=0:0:enable='between(t,0,0.25)'[vout];"
    video_map = "[vout]"
    video_codec = ["-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p"]
    audio_idx = 3
else:
    video_filter = ""
    video_map = "0:v:0"
    video_codec = ["-c:v", "copy"]
    audio_idx = 2

# Construir filtro de audio (mezcla estéreo a 44.1 kHz con rotación de música)
if pistas:
    ultima = ""
    if os.path.exists(historial_path):
        with open(historial_path, "r", encoding="utf-8") as f:
            ultima = f.read().strip()

    candidatas = [p for p in pistas if os.path.basename(p) != ultima] or pistas
    musica = random.choice(candidatas)

    with open(historial_path, "w", encoding="utf-8") as f:
        f.write(os.path.basename(musica))

    print(f"Música seleccionada: {os.path.basename(musica)}")
    cmd.extend(["-stream_loop", "-1", "-i", musica])
    audio_filter = f"[{audio_idx}:a]volume=0.15,aresample=44100[bg];[1:a]aresample=44100,aformat=channel_layouts=stereo[v];[v][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    audio_map = "[aout]"
else:
    print("Sin pistas en assets/music/. Mezclando solo voz...")
    audio_filter = "[1:a]aresample=44100,aformat=channel_layouts=stereo[aout]"
    audio_map = "[aout]"

cmd.extend([
    "-filter_complex", f"{video_filter}{audio_filter}",
    "-map", video_map,
    "-map", audio_map,
    *video_codec,
    "-c:a", "aac", "-b:a", "192k",
    "-shortest",
    video_out
])

subprocess.run(cmd, check=True)
print(f"Video final listo con portada integrada en: {video_out}")
