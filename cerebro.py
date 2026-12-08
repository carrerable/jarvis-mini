"""Cerebro de jarvis-mini: conversa con un modelo local de Ollama."""
import re

import ollama

from config import RAIZ


class Cerebro:
    def __init__(self, cfg):
        c = cfg["cerebro"]
        self.modelo = c["modelo"]
        self.memoria = int(c.get("memoria_turnos", 6))
        personalidad = (RAIZ / c["personalidad"]).read_text(encoding="utf-8")
        self.sistema = {"role": "system", "content": personalidad}
        self.client = ollama.Client(host=c["servidor"])
        self.historial = []

    def responder(self, texto: str) -> str:
        self.historial.append({"role": "user", "content": texto})
        try:
            respuesta = self.client.chat(
                model=self.modelo,
                messages=[self.sistema] + self.historial[-2 * self.memoria:],
            )
        except ConnectionError:
            raise SystemExit("No encuentro Ollama. Ábrelo (app de Ollama) o ejecuta: ollama serve")
        except ollama.ResponseError as e:
            if e.status_code == 404:
                raise SystemExit(f"Falta el modelo. Ejecuta: ollama pull {self.modelo}")
            raise
        contenido = respuesta["message"]["content"]
        contenido = re.sub(r"<think>.*?</think>", "", contenido, flags=re.DOTALL).strip()
        self.historial.append({"role": "assistant", "content": contenido})
        return contenido
