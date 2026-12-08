"""Voz de jarvis-mini: dos motores intercambiables (local con Kokoro, o ElevenLabs con tu voz clonada)."""
import os

import numpy as np

from config import ruta

AVISO_CONSENTIMIENTO = (
    "AVISO: usa solo tu propia voz o la de alguien que te lo autorizó por escrito. "
    "Clonar la voz de otra persona sin permiso está prohibido por ElevenLabs y puede ser ilegal."
)
_aviso_mostrado = False


class Voz:
    """Interfaz: sintetizar(texto) devuelve (audio float32 mono, frecuencia); hablar(texto) lo reproduce."""

    def sintetizar(self, texto):
        raise NotImplementedError

    def hablar(self, texto):
        import sounddevice  # solo al reproducir: sin audio (p. ej. en CI) no hace falta PortAudio

        muestras, sr = self.sintetizar(texto)
        sounddevice.play(muestras, sr)
        sounddevice.wait()


class VozLocal(Voz):
    def __init__(self, cfg):
        from kokoro_onnx import Kokoro

        local = cfg["voz"]["local"]
        modelo = ruta(local["modelo"])
        voces = ruta(local["voces"])
        if not modelo.exists() or not voces.exists():
            raise SystemExit("Faltan los modelos de voz. Ejecuta: python descargar_modelos.py")
        self.kokoro = Kokoro(str(modelo), str(voces))
        self.voz = local["voz"]
        self.velocidad = float(local.get("velocidad", 1.0))
        self.idioma = local["idioma"]

    def sintetizar(self, texto):
        audio, sample_rate = self.kokoro.create(
            texto, voice=self.voz, speed=self.velocidad, lang=self.idioma
        )
        return audio, sample_rate


class VozElevenLabs(Voz):
    def __init__(self, cfg):
        from elevenlabs.client import ElevenLabs

        clave = os.environ.get("ELEVENLABS_API_KEY", "").strip()
        if not clave:
            raise RuntimeError("Falta ELEVENLABS_API_KEY. Ponla en el archivo .env (copia .env.example).")
        eleven = cfg["voz"]["elevenlabs"]
        self.voice_id = str(eleven.get("voice_id") or "").strip()
        if not self.voice_id:
            raise RuntimeError("Falta voice_id. Pégalo en config.yaml, en voz.elevenlabs.voice_id.")
        self.modelo = eleven.get("modelo", "eleven_flash_v2_5")
        self.client = ElevenLabs(api_key=clave)

    def sintetizar(self, texto):
        trozos = self.client.text_to_speech.convert(
            text=texto,
            voice_id=self.voice_id,
            model_id=self.modelo,
            output_format="pcm_24000",
        )
        datos = b"".join(trozos)
        audio = np.frombuffer(datos, dtype="<i2").astype(np.float32) / 32768.0
        return audio, 24000


class VozConRespaldo(Voz):
    """Usa ElevenLabs y, si falla dentro de sintetizar, cae a la voz local (si la config lo permite)."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.principal = VozElevenLabs(cfg)  # los errores de configuración se ven aquí, sin respaldo
        self.local = None
        self.usar_local = bool(cfg["voz"]["elevenlabs"].get("si_falla_usar_local", True))

    def sintetizar(self, texto):
        try:
            return self.principal.sintetizar(texto)
        except Exception as e:
            if not self.usar_local:
                raise
            print(f"ElevenLabs falló: {e}. Usando voz local.")
            if self.local is None:
                self.local = VozLocal(self.cfg)
            return self.local.sintetizar(texto)


def crear_voz(cfg):
    global _aviso_mostrado
    motor = cfg["voz"]["motor"]
    if motor == "local":
        return VozLocal(cfg)
    if motor == "elevenlabs":
        if not _aviso_mostrado:
            print(AVISO_CONSENTIMIENTO)
            _aviso_mostrado = True
        return VozConRespaldo(cfg)
    raise SystemExit("config.yaml: voz.motor debe ser local o elevenlabs")
