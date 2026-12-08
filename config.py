"""Carga config.yaml y .env. Todo el programa lee la configuración desde aquí."""
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent

# Variables de entorno que sobrescriben un valor de config.yaml. Sirven para pruebas automáticas y para
# cambiar un valor sin editar el archivo. Si la variable no existe o está vacía, manda config.yaml.
SOBRESCRITURAS = {
    "JARVIS_CEREBRO_MODELO": ("cerebro", "modelo"),
    "JARVIS_VOZ_MOTOR": ("voz", "motor"),
    "JARVIS_ELEVENLABS_VOICE_ID": ("voz", "elevenlabs", "voice_id"),
    "JARVIS_ELEVENLABS_MODELO": ("voz", "elevenlabs", "modelo"),
}


def cargar_config() -> dict:
    load_dotenv(RAIZ / ".env")
    try:
        with open(RAIZ / "config.yaml", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
    except FileNotFoundError:
        raise SystemExit("config.yaml: no encuentro el archivo. Debe estar junto a main.py.")
    except yaml.YAMLError as e:
        marca = getattr(e, "problem_mark", None)
        donde = f" (línea {marca.line + 1})" if marca else ""
        raise SystemExit(f"config.yaml: hay un error de formato{donde}. Revisa espacios y dos puntos. Detalle: {e}")
    if not isinstance(cfg, dict):
        raise SystemExit("config.yaml: está vacío o no tiene el formato esperado.")
    for variable, camino in SOBRESCRITURAS.items():
        valor = os.environ.get(variable, "").strip()
        if valor:
            destino = cfg
            for clave in camino[:-1]:
                destino = destino.setdefault(clave, {})
            destino[camino[-1]] = valor
    return cfg


def ruta(relativa: str) -> Path:
    """Resuelve una ruta escrita en config.yaml contra la carpeta del proyecto."""
    return (RAIZ / relativa).resolve()
