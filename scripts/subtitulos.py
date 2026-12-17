import json
import os
import re
import subprocess
import sys
import numpy as np
from faster_whisper import WhisperModel


def load_audio_16k(path: str) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0", "-i", path,
        "-f", "s16le", "-ac", "1", "-acodec", "pcm_s16le", "-ar", "16000", "-"
    ]
    raw = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def generar_subtitulos(audio_path: str, output_json: str):
    model = WhisperModel("small", device="cpu", compute_type="int8")
    audio_data = load_audio_16k(audio_path)
    segments, _ = model.transcribe(audio_data, language="es", word_timestamps=True)

    palabras = []
    for segment in segments:
        for word in segment.words:
            palabras.append({
                "word": word.word.strip(),
                "start": round(word.start, 2),
                "end": round(word.end, 2),
            })

    os.makedirs(os.path.dirname(os.path.abspath(output_json)), exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(palabras, f, ensure_ascii=False, separators=(",", ":"))

    total_duration = round(palabras[-1]["end"] + 0.35, 2) if palabras else 0.0
    js_path = os.path.splitext(output_json)[0] + ".js"
    with open(js_path, "w", encoding="utf-8") as f:
        f.write(f"window.TOTAL_DURATION = {total_duration};\n")
        f.write("window.WORDS = ")
        json.dump(palabras, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"Subtitulos guardados en: {output_json} y {js_path}")
    print(f"TOTAL_DURATION: {total_duration:.2f}s | PALABRAS: {len(palabras)}")
    print("--- TIMESTAMPS POR FRASE ---")
    buf = []
    for i, w in enumerate(palabras):
        buf.append(w)
        termina = bool(re.search(r"[.?!,:]$", w["word"]))
        if (termina and len(buf) >= 2) or len(buf) >= 8 or i == len(palabras) - 1:
            texto = " ".join(x["word"] for x in buf)
            print(f"[{buf[0]['start']:05.2f}s - {buf[-1]['end']:05.2f}s] {texto}")
            buf = []


if __name__ == "__main__":
    generar_subtitulos(sys.argv[1], sys.argv[2])
