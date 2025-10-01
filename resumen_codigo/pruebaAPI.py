import os
from dotenv import load_dotenv
from openai import OpenAI
import pygame

# 1. Cargar la API Key desde .env
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def resumir_codigo(ruta_archivo, modelo="gpt-5-mini"):
    """Lee un archivo Python y pide a la API un resumen en lenguaje natural."""
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            codigo = f.read()
    except FileNotFoundError:
        print(f"❌ No se encontró el archivo: {ruta_archivo}")
        return None

    print("✅ Archivo cargado, enviando a la API...\n")

    response = client.chat.completions.create(
        model=modelo,
        messages=[
            {
                "role": "system",
                "content": (
                    "Eres un asistente de accesibilidad que explica bloques de programación estructurada para personas ciegas. "
                    "Debes generar un resumen detallado que incluya: "
                    "1. Qué tipo de bloque es (declaración, impresión, condicional, bucle o operación). "
                    "2. Qué hace el bloque en lenguaje sencillo, paso a paso. "
                    "3. Ejemplo de valores concretos y su resultado. "
                    "4. Posibles limitaciones o casos especiales. "
                    "Evita lenguaje técnico excesivo y no uses diagramas. "
                    "La explicación debe ser clara para alguien que no puede ver el código."
                )
            },
            {
                "role": "user",
                "content": f"Explica el siguiente bloque de código Python:\n\n{codigo}"
            }
        ]
    )

    resumen = response.choices[0].message.content
    print("📘 Resumen generado:\n")
    print(resumen)
    return resumen

def reproducir_audio(texto):
    """Convierte texto a voz y lo reproduce en MP3 con pygame."""
    ruta_mp3 = "resumen.mp3"

    # Generar el audio con el modelo TTS
    with client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=texto
    ) as response:
        response.stream_to_file(ruta_mp3)

    print("🔊 Reproduciendo resumen en voz...")
    pygame.mixer.init()
    pygame.mixer.music.load(ruta_mp3)
    pygame.mixer.music.play()

    # Mantener activo hasta que termine de reproducirse
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

if __name__ == "__main__":
    ruta = "ejemplo.py"  # archivo Python a resumir
    resumen = resumir_codigo(ruta, modelo="gpt-5-mini")  # puedes cambiar a gpt-4o-mini
    if resumen:
        reproducir_audio(resumen)
