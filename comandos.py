"""Comandos rápidos de jarvis-mini.

Un comando es una función que recibe lo que dijiste (texto) y devuelve lo que JARVIS dirá en voz alta.
Si lo que dices contiene alguna de las frases de un comando, se ejecuta ese comando y la IA NO se usa.
Para agregar uno: 1) escribe la función, 2) agrégala a la lista COMANDOS al final de este archivo.
"""
import datetime
import unicodedata
import webbrowser


def normalizar(texto):
    """Minúsculas, sin acentos ni signos, para comparar frases sin que importen los detalles."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    sin_acentos = "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")
    limpio = "".join(c if c.isalnum() or c.isspace() else " " for c in sin_acentos)
    return " ".join(limpio.split())


def decir_hora(texto):
    ahora = datetime.datetime.now()
    return f"Son las {ahora.hour} horas con {ahora.minute} minutos."


def decir_fecha(texto):
    ahora = datetime.datetime.now()
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]
    return f"Hoy es {dias[ahora.weekday()]} {ahora.day} de {meses[ahora.month - 1]} de {ahora.year}."


def abrir_youtube(texto):
    webbrowser.open("https://www.youtube.com")
    return "Abriendo YouTube."


# Lista de comandos: (frases que lo activan, función que se ejecuta).
COMANDOS = [
    (["qué hora es", "dime la hora"], decir_hora),
    (["qué día es hoy", "qué fecha es hoy"], decir_fecha),
    (["abre youtube"], abrir_youtube),
]


def buscar_comando(texto):
    """Devuelve lo que hay que decir si 'texto' activa un comando; None si no (entonces responde la IA)."""
    dicho = " " + normalizar(texto) + " "
    for frases, accion in COMANDOS:
        for frase in frases:
            if " " + normalizar(frase) + " " in dicho:
                return accion(texto)
    return None
