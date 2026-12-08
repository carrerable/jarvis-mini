"""Oído de jarvis-mini: graba del micrófono y transcribe con Whisper (faster-whisper, local)."""
import queue
import threading

import numpy as np

FRECUENCIA = 16000


def grabar(segundos_max: int) -> np.ndarray:
    """Graba mono a 16 kHz (float32) hasta que pulses Enter o pasen segundos_max."""
    import sounddevice  # solo al grabar: transcribir archivos no necesita PortAudio

    cola = queue.Queue()

    def callback(indata, frames, tiempo, estado):
        cola.put(indata.copy())

    parar = threading.Event()

    def esperar_enter():
        try:
            input()
        except EOFError:
            pass
        parar.set()

    with sounddevice.InputStream(samplerate=FRECUENCIA, channels=1, dtype="float32", callback=callback):
        print("Grabando... pulsa Enter para parar")
        hilo = threading.Thread(target=esperar_enter, daemon=True)
        hilo.start()
        parar.wait(timeout=segundos_max)

    bloques = []
    while not cola.empty():
        bloques.append(cola.get())
    if not bloques:
        return np.zeros(0, dtype="float32")
    return np.concatenate(bloques, axis=0).reshape(-1).astype("float32")


class Oido:
    def __init__(self, cfg):
        from faster_whisper import WhisperModel

        self.cfg = cfg
        print("Descargando el modelo del oído (solo la primera vez)...")
        oido = cfg["oido"]
        self.modelo = WhisperModel(oido["modelo"], device=oido["dispositivo"], compute_type=oido["tipo_calculo"])

    def transcribir(self, audio, idioma=None) -> str:
        """audio: arreglo float32 a 16 kHz o ruta (str) de un archivo de audio."""
        segmentos, _ = self.modelo.transcribe(
            audio, language=idioma or self.cfg["idioma"], vad_filter=True, beam_size=1
        )
        return " ".join(s.text.strip() for s in segmentos).strip()
