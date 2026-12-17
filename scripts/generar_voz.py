import asyncio
import sys
import edge_tts

VOZ = "es-MX-JorgeNeural"

async def main():
    texto = sys.argv[1]
    salida = sys.argv[2] if len(sys.argv) > 2 else "output/voz.mp3"
    comunicacion = edge_tts.Communicate(texto, VOZ, rate="+15%")
    await comunicacion.save(salida)
    print(f"Audio generado en: {salida}")

if __name__ == "__main__":
    asyncio.run(main())
