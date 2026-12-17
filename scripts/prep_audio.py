import asyncio
import os
import sys
import edge_tts
from subtitulos import generar_subtitulos

VOZ = "es-MX-JorgeNeural"


async def generar_voz(texto: str, salida: str):
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    comunicacion = edge_tts.Communicate(texto, VOZ, rate="+15%")
    await comunicacion.save(salida)
    print(f"Audio generado en: {salida}")


def main():
    if len(sys.argv) < 2:
        raise ValueError('Uso: python scripts/prep_audio.py "TEXTO_DEL_GUION" [voz_out] [subs_json]')

    texto = sys.argv[1]
    voz_out = sys.argv[2] if len(sys.argv) > 2 else "output/voz.mp3"
    subs_json = sys.argv[3] if len(sys.argv) > 3 else "output/subs.json"

    asyncio.run(generar_voz(texto, voz_out))
    generar_subtitulos(voz_out, subs_json)


if __name__ == "__main__":
    main()
