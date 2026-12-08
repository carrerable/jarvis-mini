"""Prueba en CI que los ejemplos de INSTRUCCIONES.md funcionan. Trabaja en una copia temporal."""
import importlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
TITULO = "## Agregar un comando o herramienta nueva"
PREFIJOS = "af|am|bf|bm|ef|em|ff|hf|hm|if|im|jf|jm|pf|pm|zf|zm"


def fallar(mensaje):
    print(f"FALLÓ ejemplos: {mensaje}")
    sys.exit(1)


texto = (RAIZ / "INSTRUCCIONES.md").read_text(encoding="utf-8")
if TITULO not in texto:
    fallar(f"no encuentro la sección «{TITULO}» en INSTRUCCIONES.md")
seccion = texto.split(TITULO, 1)[1].split("\n## ", 1)[0]
bloques = re.findall(r"```python\n(.*?)```", seccion, flags=re.DOTALL)
if len(bloques) != 3:
    fallar(f"la sección debe tener 3 bloques python (imports, funciones, líneas de la lista) y tiene {len(bloques)}")
imports, funciones, lineas = bloques

# 1) Las voces que menciona INSTRUCCIONES.md existen en Kokoro.
from kokoro_onnx import Kokoro  # noqa: E402

cfg0 = yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf-8"))
kokoro = Kokoro(str(RAIZ / cfg0["voz"]["local"]["modelo"]), str(RAIZ / cfg0["voz"]["local"]["voces"]))
voces_doc = sorted(set(re.findall(rf"`((?:{PREFIJOS})_[a-z]+)`", texto)))
if not voces_doc:
    fallar("no encontré ninguna voz entre comillas invertidas en INSTRUCCIONES.md")
faltan = [v for v in voces_doc if v not in set(kokoro.get_voices())]
if faltan:
    fallar(f"INSTRUCCIONES.md menciona voces que Kokoro no tiene: {faltan}. Quita esas filas.")
print("voces verificadas:", voces_doc)

with tempfile.TemporaryDirectory() as tmp:
    copia = Path(tmp) / "copia"
    shutil.copytree(RAIZ, copia, ignore=shutil.ignore_patterns(".git", ".venv", ".hf-cache", "salidas", "__pycache__"))

    # 2) El ejemplo de comandos funciona sobre una copia de comandos.py.
    ruta_comandos = copia / "comandos.py"
    codigo = ruta_comandos.read_text(encoding="utf-8")
    marcas = ("import webbrowser\n", "# Lista de comandos", '(["abre youtube"], abrir_youtube),\n')
    for marca in marcas:
        if codigo.count(marca) != 1:
            fallar(f"comandos.py no tiene exactamente una vez la marca {marca!r}")
    codigo = codigo.replace("import webbrowser\n", "import webbrowser\n" + imports.strip("\n") + "\n", 1)
    codigo = codigo.replace("# Lista de comandos", funciones.strip("\n") + "\n\n\n# Lista de comandos", 1)
    codigo = codigo.replace(
        '(["abre youtube"], abrir_youtube),\n',
        '(["abre youtube"], abrir_youtube),\n' + lineas.strip("\n") + "\n",
        1,
    )
    ruta_comandos.write_text(codigo, encoding="utf-8")
    sys.path.insert(0, str(copia))
    import webbrowser

    webbrowser.open = lambda *a, **k: True
    comandos = importlib.import_module("comandos")
    if comandos.buscar_comando("Busca en Google recetas de pozole") != "Buscando recetas de pozole en Google.":
        fallar("el comando «busca en google» no devolvió lo esperado")
    if not str(comandos.buscar_comando("tira un dado")).startswith("Salió el"):
        fallar("el comando «tira un dado» no devolvió lo esperado")
    print("OK comandos de ejemplo")

    # 3) El cambio de idioma de INSTRUCCIONES.md (inglés, voz af_heart) funciona de punta a punta.
    ruta_cfg = copia / "config.yaml"
    cfg = yaml.safe_load(ruta_cfg.read_text(encoding="utf-8"))
    cfg["idioma"] = "en"
    cfg["voz"]["local"]["voz"] = "af_heart"
    cfg["voz"]["local"]["idioma"] = "en-us"
    ruta_cfg.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "probar.py", "voz", "--sin-audio"], cwd=copia,
                       capture_output=True, text=True, encoding="utf-8")
    print(r.stdout)
    if r.returncode != 0 or "OK voz" not in r.stdout:
        fallar(f"probar.py voz con idioma inglés falló: {r.stdout} {r.stderr}")
    print("OK ejemplos")
