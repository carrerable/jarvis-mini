"""Pruebas de jarvis-mini, una pieza a la vez.

Uso: python probar.py <modulo> [opciones]
Módulos: microfono, oido, cerebro, voz, comandos, muestras, voces, config, todo
Cada módulo termina con una línea: OK <modulo>  o  FALLÓ <modulo>: <motivo>.
"""
import argparse
import os
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

import comandos
from config import RAIZ, cargar_config

FRASE_SINTETICA = "hola mundo esto es una prueba"
FRASE_MUESTRAS = "Hola, soy tu asistente. Hoy es un gran día para aprender a programar."


def guardar_wav(ruta, muestras, sr):
    """Guarda audio float32 en un .wav de 16 bits, mono."""
    pcm = (np.clip(np.asarray(muestras, dtype=np.float32), -1, 1) * 32767).astype("<i2")
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(sr))
        w.writeframes(pcm.tobytes())


def sintetizar_local(cfg, texto, voz, idioma):
    from voz import VozLocal

    v = VozLocal(cfg)
    v.voz = voz
    v.idioma = idioma
    return v.sintetizar(texto)


# ---------------------------------------------------------------- módulos (cada uno devuelve (ok, motivo))

def prueba_microfono(args, cfg):
    import sounddevice

    print("  dispositivos de entrada:")
    for i, d in enumerate(sounddevice.query_devices()):
        if d["max_input_channels"] > 0:
            print(f"    {i}: {d['name']}")
    print("  grabando 2 s...")
    audio = sounddevice.rec(32000, samplerate=16000, channels=1, dtype="float32")
    sounddevice.wait()
    if len(audio) != 32000:
        return False, f"la grabación mide {len(audio)} muestras y se esperaban 32000"
    pico = float(np.max(np.abs(audio)))
    print(f"  pico: {pico:.4f}")
    if pico < 0.001:
        print("  aviso: parece silencio")
    return True, ""


def prueba_oido(args, cfg):
    from oido import Oido

    if args.sintetico:
        audio, sr = sintetizar_local(cfg, FRASE_SINTETICA, "ef_dora", "es")
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sintetico.wav"
            guardar_wav(ruta, audio, sr)
            texto = Oido(cfg).transcribir(str(ruta), idioma="es")
        print(f"  transcripción: {texto!r}")
        if "hola" not in comandos.normalizar(texto):
            return False, f"el texto transcrito no contiene «hola»: {texto!r}"
        return True, ""
    if args.archivo:
        texto = Oido(cfg).transcribir(args.archivo)
        print(f"  transcripción: {texto!r}")
        return True, ""
    import sounddevice

    print("  Habla ahora (4 s)...")
    audio = sounddevice.rec(4 * 16000, samplerate=16000, channels=1, dtype="float32")
    sounddevice.wait()
    texto = Oido(cfg).transcribir(audio.reshape(-1))
    print(f"  transcripción: {texto!r}")
    if not texto:
        print("  aviso: no se escuchó nada")
    return True, ""


def prueba_cerebro(args, cfg):
    from cerebro import Cerebro

    modelo = cfg["cerebro"]["modelo"]
    try:
        respuesta = Cerebro(cfg).responder("Responde solo con la palabra: listo")
    except SystemExit as e:
        return False, f"{e}. Prueba: ollama pull {modelo}"
    print(f"  modelo: {modelo}")
    print(f"  respuesta: {respuesta!r}")
    if not respuesta.strip():
        return False, f"la respuesta llegó vacía. Prueba: ollama pull {modelo}"
    return True, ""


def prueba_voz(args, cfg):
    from voz import crear_voz

    if cfg["voz"]["motor"] == "elevenlabs":
        # Una prueba de ElevenLabs no puede terminar OK con audio local disfrazado.
        cfg["voz"]["elevenlabs"]["si_falla_usar_local"] = False
    try:
        v = crear_voz(cfg)
        audio, sr = v.sintetizar(args.texto)
    except (SystemExit, RuntimeError) as e:
        return False, f"{e}. Prueba: python descargar_modelos.py"
    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    guardar_wav(salida, audio, sr)
    duracion = len(audio) / sr
    print(f"  duración: {duracion:.1f} s, frecuencia: {sr} Hz")
    print(f"  guardado: {salida}")
    if duracion < 0.8:
        return False, f"el audio dura {duracion:.2f} s y se esperaban 0.8 s o más"
    if not args.sin_audio:
        import sounddevice

        sounddevice.play(audio, sr)
        sounddevice.wait()
    return True, ""


def prueba_comandos(args, cfg):
    respuesta = comandos.buscar_comando("¿QUÉ HORA ES?")
    if not (respuesta and respuesta.startswith("Son las")):
        return False, f"«¿QUÉ HORA ES?» devolvió {respuesta!r}"
    if comandos.buscar_comando("cuéntame un cuento") is not None:
        return False, "«cuéntame un cuento» no debería activar ningún comando"
    respuesta = comandos.buscar_comando("QUE HORA ES?")
    if not (respuesta and respuesta.startswith("Son las")):
        return False, f"«QUE HORA ES?» devolvió {respuesta!r}"
    print("  3 comprobaciones cumplidas")
    return True, ""


def prueba_muestras(args, cfg):
    carpeta = RAIZ / "muestras"
    carpeta.mkdir(exist_ok=True)
    pedidas = [("ef_dora", "es"), ("em_alex", "es"), ("em_santa", "es"), ("ef_dora", "es-419")]
    for voz, idioma in pedidas:
        try:
            audio, sr = sintetizar_local(cfg, FRASE_MUESTRAS, voz, idioma)
        except SystemExit:
            raise
        except Exception as e:
            if (voz, idioma) == ("ef_dora", "es-419"):
                print(f"  omitida {voz} {idioma}: {e}")
                continue
            raise
        destino = carpeta / f"{voz}_{idioma}.wav"
        guardar_wav(destino, audio, sr)
        print(f"  guardado: muestras/{destino.name}")
    n = len(list(carpeta.glob("*.wav")))
    if n < 3:
        return False, f"solo hay {n} archivos .wav en muestras/ y se esperaban 3 o más"
    return True, ""


def prueba_voces(args, cfg):
    clave = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not clave:
        return False, "falta ELEVENLABS_API_KEY en .env"
    from elevenlabs.client import ElevenLabs

    client = ElevenLabs(api_key=clave)
    if hasattr(client.voices, "search"):
        respuesta = client.voices.search()
    else:
        respuesta = client.voices.get_all()
    for voz in respuesta.voices:
        print(f"  {voz.voice_id}  {voz.name}")
    return True, ""


def prueba_config(args, cfg_ignorada):
    variable = "JARVIS_CEREBRO_MODELO"
    previo = os.environ.pop(variable, None)
    try:
        por_defecto = cargar_config()["cerebro"]["modelo"]
        print(f"  por defecto: {por_defecto}")
        os.environ[variable] = "modelo-de-prueba:1b"
        con_variable = cargar_config()["cerebro"]["modelo"]
        print(f"  con {variable}: {con_variable}")
        if con_variable != "modelo-de-prueba:1b":
            return False, f"{variable} no sobrescribió el modelo (salió {con_variable!r})"
        del os.environ[variable]
        vuelve = cargar_config()["cerebro"]["modelo"]
        if vuelve != por_defecto:
            return False, f"sin la variable debía volver {por_defecto!r} y salió {vuelve!r}"
        return True, ""
    finally:
        os.environ.pop(variable, None)
        if previo is not None:
            os.environ[variable] = previo


MODULOS = {
    "microfono": prueba_microfono,
    "oido": prueba_oido,
    "cerebro": prueba_cerebro,
    "voz": prueba_voz,
    "comandos": prueba_comandos,
    "muestras": prueba_muestras,
    "voces": prueba_voces,
    "config": prueba_config,
}


def ejecutar(nombre, args):
    """Corre un módulo y devuelve (ok, motivo). Cualquier excepción se vuelve un FALLÓ."""
    try:
        cfg = cargar_config()
        return MODULOS[nombre](args, cfg)
    except SystemExit as e:
        return False, str(e.code) if e.code not in (None, 0) else "salida inesperada"
    except Exception as e:  # noqa: BLE001
        import traceback

        for linea in traceback.format_exc().splitlines():
            print(f"  {linea}")
        return False, f"{type(e).__name__}: {e}"


def linea_final(nombre, ok, motivo):
    return f"OK {nombre}" if ok else f"FALLÓ {nombre}: {motivo}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Pruebas de jarvis-mini")
    parser.add_argument("modulo", choices=list(MODULOS) + ["todo"])
    parser.add_argument("--sintetico", action="store_true", help="oido: usa una frase sintetizada")
    parser.add_argument("--archivo", help="oido: transcribe este archivo de audio")
    parser.add_argument("--sin-audio", action="store_true", help="voz: no reproduce")
    parser.add_argument("--texto", default="Hola, soy tu asistente", help="voz: frase a decir")
    parser.add_argument("--salida", default="prueba_voz.wav", help="voz: ruta del .wav de salida")
    args = parser.parse_args()

    if args.modulo != "todo":
        ok, motivo = ejecutar(args.modulo, args)
        print(linea_final(args.modulo, ok, motivo))
        return 0 if ok else 1

    resultados = []
    for nombre in ("comandos", "cerebro", "voz", "oido"):
        args.sin_audio = nombre == "voz" or args.sin_audio
        args.sintetico = nombre == "oido" or args.sintetico
        print(f"--- {nombre} ---")
        resultados.append((nombre, *ejecutar(nombre, args)))
    print("--- Resumen ---")
    for nombre, ok, motivo in resultados:
        print(linea_final(nombre, ok, motivo))
    return 0 if all(ok for _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
