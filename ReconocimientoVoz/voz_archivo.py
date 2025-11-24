import sounddevice as sd
from scipy.io.wavfile import write
import speech_recognition as sr
import tempfile, os

SRATE = 16000     # tasa de muestreo
DUR = 5           # segundos
CHUNK_DUR = 2     # duración de cada fragmento en segundos

print("Grabando... habla ahora!")
audio = sd.rec(int(DUR*SRATE), samplerate=SRATE, channels=1, dtype='int16')
sd.wait()
print("Listo, procesando...")

# guarda a WAV temporal
tmp_wav = tempfile.mktemp(suffix=".wav")
write(tmp_wav, SRATE, audio)

# reconoce por fragmentos y guarda en .txt
r = sr.Recognizer()
transcripcion = ""
txt_file = "transcripcion.txt"

with sr.AudioFile(tmp_wav) as source:
    total_frames = int(DUR / CHUNK_DUR)
    for i in range(total_frames):
        try:
            data = r.record(source, duration=CHUNK_DUR)
            texto = r.recognize_google(data, language="es-ES")
            print(f"Fragmento {i+1}: {texto}")
            with open(txt_file, "a", encoding="utf-8") as f:
                f.write(texto + "\n")
            transcripcion += texto + " "
        except sr.UnknownValueError:
            print(f"Fragmento {i+1}: No se entendió el audio.")
        except sr.RequestError as e:
            print("Error:", e)
            break

print("Transcripción completa guardada en", txt_file)

# Procesa comandos como antes (opcional)
cmd = transcripcion.lower()
if "hola" in cmd:
    print("¡Hola, bienvenido al curso!")
elif "abrir google" in cmd:
    import webbrowser
    webbrowser.open("https://www.google.com")
elif "hora" in cmd:
    from datetime import datetime
    print("Hora actual:", datetime.now().strftime("%H:%M"))
elif "traducir" in cmd:
    try:
        from googletrans import Translator
        traductor = Translator()
        frase = cmd.replace("traducir", "").strip()
        if frase:
            resultado = traductor.translate(frase, dest='en')
            print("Traducción al inglés:", resultado.text)
        else:
            print("No se detectó texto para traducir.")
    except Exception as e:
        print("Error al traducir:", e)
else:
    print("Comando no reconocido.")

if os.path.exists(tmp_wav):
    os.remove(tmp_wav)