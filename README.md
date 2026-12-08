# jarvis-mini

[![pruebas](https://github.com/Carrerable/jarvis-mini/actions/workflows/pruebas.yml/badge.svg?branch=main)](https://github.com/Carrerable/jarvis-mini/actions/workflows/pruebas.yml)

## Qué es

jarvis-mini es un asistente de voz mínimo que corre en tu computadora: hablas, él te entiende y te contesta en voz alta.
Está hecho con pocas piezas, todas en archivos pequeños de Python que puedes leer y cambiar.
La conversación, el oído y la voz son locales y gratis; solo la voz clonada de ElevenLabs es opcional y de pago.

- **Oído** (`oido.py`): graba tu voz con el micrófono y la convierte en texto con Whisper.
- **Cerebro** (`cerebro.py`): piensa la respuesta con un modelo de lenguaje local que corre en Ollama.
- **Voz** (`voz.py`): dice la respuesta en voz alta, con una voz local (Kokoro) o con tu voz clonada (ElevenLabs).
- **Comandos** (`comandos.py`): atajos como «qué hora es» que se responden al instante, sin usar la IA.

## Qué necesitas

- Python 3.12.
- Ollama (https://ollama.com).
- Unos 4 GB libres en disco.
- Micrófono y bocinas.

Las pruebas automáticas (GitHub Actions) corren en Windows y en Ubuntu: comandos, voz, oído, cerebro con Ollama y los ejemplos de INSTRUCCIONES.md. Lo único que no se prueba automáticamente es el micrófono real y las bocinas (`python main.py` por voz); si algo falla ahí, abre un issue.

En Linux instala antes PortAudio: `sudo apt-get install libportaudio2`.

En Mac debería funcionar, pero el autor no lo probó, y quien lo pruebe puede avisar con un issue.

## Instalación en Windows

En PowerShell, dentro de la carpeta del proyecto:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen3:4b-instruct-2507-q4_K_M
python descargar_modelos.py
python probar.py todo
```

Si Windows bloquea el segundo comando, ejecuta antes: `Set-ExecutionPolicy -Scope Process Bypass`.

## Instalación en Mac

Es lo mismo, con otros comandos para el entorno:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen3:4b-instruct-2507-q4_K_M
python descargar_modelos.py
python probar.py todo
```

Dale permiso de micrófono a Terminal en Ajustes del Sistema, Privacidad y seguridad, Micrófono.

## Úsalo

```text
python main.py
```

Pulsa Enter, habla, y pulsa Enter otra vez. JARVIS te responde en voz alta. Escribe `salir` para terminar.

## Probar cada pieza por separado

Uso: `python probar.py <módulo>`. Cada módulo termina con `OK <módulo>` o `FALLÓ <módulo>: <motivo>`.

| Comando | Qué hace | Cuándo es OK |
|---|---|---|
| `python probar.py todo` | Corre `comandos`, `cerebro`, `voz` (sin reproducir) y `oido --sintetico` | Las 4 dan OK |
| `python probar.py microfono` | Lista tus micrófonos y graba 2 s | La grabación mide 32000 muestras |
| `python probar.py oido --sintetico` | Sintetiza una frase y la transcribe | El texto contiene «hola» |
| `python probar.py oido` | Graba 4 s y transcribe lo que dices | Imprime el texto |
| `python probar.py oido --archivo ruta.wav` | Transcribe un archivo de audio | Imprime el texto |
| `python probar.py cerebro` | Le pide una respuesta a Ollama | La respuesta no está vacía |
| `python probar.py voz` | Dice una frase con el motor del `config.yaml` y guarda `prueba_voz.wav` | El audio dura 0.8 s o más |
| `python probar.py voz --sin-audio` | Igual, sin reproducir | Igual |
| `python probar.py voz --texto "<frase>" --salida <ruta>` | Dice tu frase y guarda el audio en la ruta que elijas | Igual |
| `python probar.py comandos` | Prueba los comandos rápidos | Cumple las 3 comprobaciones |
| `python probar.py muestras` | Genera `muestras/*.wav` con las voces en español | Hay 3 o más archivos |
| `python probar.py voces` | Lista las voces de tu cuenta de ElevenLabs | Imprime la lista |
| `python probar.py config` | Comprueba que las variables `JARVIS_*` sobrescriben a `config.yaml` | Se cumple la sobrescritura |
| `python main.py --texto` | Conversas escribiendo, sin micrófono | JARVIS responde cada línea |
| `python main.py --sin-audio` | Habla contigo sin reproducir la respuesta | JARVIS responde por escrito |

### Cambiar valores sin editar archivos (para pruebas automáticas)

Una variable de entorno con valor sobrescribe lo que diga `config.yaml`. Si está vacía o no existe, manda `config.yaml`.

| Variable | Qué cambia |
|---|---|
| `JARVIS_CEREBRO_MODELO` | El modelo de Ollama (`cerebro.modelo`) |
| `JARVIS_VOZ_MOTOR` | El motor de voz: `local` o `elevenlabs` (`voz.motor`) |
| `JARVIS_ELEVENLABS_VOICE_ID` | El ID de tu voz en ElevenLabs (`voz.elevenlabs.voice_id`) |
| `JARVIS_ELEVENLABS_MODELO` | El modelo de ElevenLabs (`voz.elevenlabs.modelo`) |

## Voz de ElevenLabs (opcional, de pago)

Si quieres que JARVIS hable con tu propia voz clonada, necesitas el plan Starter de ElevenLabs o uno superior (el Starter costaba 6 USD al mes el 2026-12-08). La voz se clona en el panel web de ElevenLabs; después copias su `voice_id`.
Los pasos completos están en la sección 2 de [INSTRUCCIONES.md](INSTRUCCIONES.md). Tu clave va en el archivo `.env` (copia `.env.example`) y nunca se sube a GitHub.

## Aviso de consentimiento

Clona únicamente tu propia voz o la de una persona que te haya dado permiso por escrito. Clonar la voz de otra persona sin su consentimiento está prohibido por la política de ElevenLabs (https://elevenlabs.io/use-policy) y puede ser ilegal. Este proyecto no se hace responsable del uso que le des.

## Licencia y créditos

Licencia MIT (ver `LICENSE`). Usa estos proyectos, cada uno con su licencia:

- faster-whisper (MIT)
- Ollama (MIT)
- kokoro-onnx (MIT)
- Modelo Kokoro-82M (Apache 2.0)
- SDK de ElevenLabs (MIT)

Guía paso a paso: https://carrerable.com/blog/jarvis-por-voz/

Cómo está hecho mi JARVIS de verdad: https://carrerable.com/blog/jarvis-por-dentro/
