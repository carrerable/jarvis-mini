"""jarvis-mini: habla (o escribe) y JARVIS responde.

Uso: python main.py                 (hablas con el micrófono)
     python main.py --texto         (escribes en vez de hablar)
     python main.py --sin-audio     (no habla en voz alta)
"""
import argparse
import sys

import comandos
from cerebro import Cerebro
from config import cargar_config


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="jarvis-mini: asistente de voz mínimo")
    parser.add_argument("--texto", action="store_true", help="escribe lo que dirías en vez de grabar con el micrófono")
    parser.add_argument("--sin-audio", action="store_true", help="no habla en voz alta")
    args = parser.parse_args()

    cfg = cargar_config()
    cerebro = Cerebro(cfg)
    oido = None
    voz = None
    if not args.texto:
        from oido import Oido, grabar

        oido = Oido(cfg)
    if not args.sin_audio:
        from voz import crear_voz

        voz = crear_voz(cfg)

    motor = cfg["voz"]["motor"] if voz is not None else "desactivada"
    print(f"JARVIS listo. Voz: {motor} · Modelo: {cfg['cerebro']['modelo']}")

    try:
        while True:
            if args.texto:
                entrada = input("\nTú: ")
                if not sys.stdin.isatty():
                    print(entrada)
                if entrada.strip().lower() == "salir":
                    print("Hasta luego.")
                    return 0
                texto = entrada.strip()
                if not texto:
                    continue
            else:
                entrada = input("\nPulsa Enter para hablar (escribe 'salir' para terminar): ")
                if entrada.strip().lower() == "salir":
                    print("Hasta luego.")
                    return 0
                audio = grabar(cfg["oido"]["segundos_max"])
                texto = oido.transcribir(audio)
                if not texto:
                    print("No te escuché, intenta otra vez.")
                    continue
                print(f"Tú: {texto}")

            respuesta = comandos.buscar_comando(texto)
            if respuesta is None:
                respuesta = cerebro.responder(texto)
            print(f"JARVIS: {respuesta}")
            if voz is not None:
                voz.hablar(respuesta)
    except (KeyboardInterrupt, EOFError):
        print("Hasta luego.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
