import sys
import json
import subprocess
import numpy as np
from faster_whisper import WhisperModel

def load_audio_16k(path: str) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0", "-i", path,
        "-f", "s16le", "-ac", "1", "-acodec", "pcm_s16le", "-ar", "16000", "-"
    ]
    raw = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

audio_path = sys.argv[1]
output_json = sys.argv[2]

model = WhisperModel("small", device="cpu", compute_type="int8")
audio_data = load_audio_16k(audio_path)
segments, _ = model.transcribe(audio_data, language="es", word_timestamps=True)

palabras = []
for segment in segments:
    for word in segment.words:
        palabras.append({
            "word": word.word.strip(),
            "start": round(word.start, 2),
            "end": round(word.end, 2)
        })

with open(output_json, "w", encoding="utf-8") as f:
    json.dump(palabras, f, ensure_ascii=False, indent=2)

print(f"Subtítulos sincronizados guardados en: {output_json}")
