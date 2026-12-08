"""Descarga los modelos de voz (Kokoro) a la carpeta modelos/.

Uso: python descargar_modelos.py            (modelo ligero, recomendado)
     python descargar_modelos.py completo   (añade el modelo sin comprimir, más pesado)
"""
import sys
import urllib.request
from pathlib import Path

URL_BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
ARCHIVOS = {
    "kokoro-v1.0.int8.onnx": 92361271,
    "voices-v1.0.bin": 28214398,
}
ARCHIVOS_COMPLETO = {"kokoro-v1.0.onnx": 325532387}

DESTINO = Path(__file__).resolve().parent / "modelos"


def descargar(nombre: str, esperado: int) -> bool:
    ruta = DESTINO / nombre
    if ruta.exists() and ruta.stat().st_size == esperado:
        print(f"omitido (ya existe): {nombre}")
        return True
    print(f"descargando {nombre} ...")
    ultimo = {"decena": -1}

    def progreso(bloques, tam_bloque, total):
        if total <= 0:
            return
        porcentaje = min(100, int(bloques * tam_bloque * 100 / total))
        decena = porcentaje // 10
        if decena > ultimo["decena"]:
            ultimo["decena"] = decena
            print(f"  {decena * 10} %", flush=True)

    urllib.request.urlretrieve(URL_BASE + nombre, ruta, progreso)
    tamano = ruta.stat().st_size
    if tamano != esperado:
        ruta.unlink()
        print(f"FALLÓ: {nombre} mide {tamano} bytes y se esperaban {esperado}")
        return False
    print(f"listo: {nombre}")
    return True


def main() -> int:
    DESTINO.mkdir(exist_ok=True)
    pendientes = dict(ARCHIVOS)
    if "completo" in sys.argv[1:]:
        pendientes.update(ARCHIVOS_COMPLETO)
    todo_bien = True
    for nombre, esperado in pendientes.items():
        if not descargar(nombre, esperado):
            todo_bien = False
    return 0 if todo_bien else 1


if __name__ == "__main__":
    sys.exit(main())
