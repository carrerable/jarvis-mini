# Cómo cambiar jarvis-mini

Esta guía te dice qué archivo tocar para cambiar cada cosa.

## Antes de empezar

| Quiero cambiar | Archivo |
|---|---|
| La voz | `config.yaml` |
| El modelo de Ollama | `config.yaml` |
| La personalidad | `prompt.txt` |
| El idioma | `config.yaml` |
| Un comando nuevo | `comandos.py` |

Rutina segura para cualquier cambio:

1. Copia el archivo a una copia de respaldo: `copy config.yaml config.yaml.bak`.
2. Haz el cambio y guarda.
3. Corre `python probar.py todo`.
4. Si algo se rompe, restaura el respaldo.

## Cambiar la voz

### Voz local (gratis)

Las voces en español son `ef_dora`, `em_alex` y `em_santa`. Para oírlas, corre `python probar.py muestras` y abre los archivos de la carpeta `muestras/`.
Para usar una, cambia `voz.local.voz` en `config.yaml`:

```yaml
voz:
  local:
    voz: em_alex
```

### Tu voz con ElevenLabs

1. Clona tu voz en el panel web de ElevenLabs (1 a 2 minutos de audio limpio; plan Starter o superior).
2. Copia el `voice_id` con `python probar.py voces`.
3. Pégalo en `config.yaml`, en `voz.elevenlabs.voice_id`.
4. Pon tu clave de ElevenLabs en el archivo `.env` (copia `.env.example`), en la variable `ELEVENLABS_API_KEY`.
5. Cambia `voz.motor` a `elevenlabs`.

Clona solo tu propia voz o la de alguien que te dio consentimiento por escrito. Si ElevenLabs falla, JARVIS usa la voz local mientras `si_falla_usar_local` sea `true`.

### Usar una voz clonada con otro modelo de IA

Además de ElevenLabs, puedes usar una voz que hayas clonado con otro modelo, por ejemplo F5-TTS o XTTS (corren en tu PC) u otro servicio con API.

Para eso se agrega un «motor» nuevo en `voz.py`: una clase con el método `sintetizar(texto)`, que devuelve el audio (float32, mono) y su frecuencia. Después se registra en `crear_voz` y se elige en `config.yaml`, en `voz.motor`.

Copia este bloque en Claude o ChatGPT y llena lo que va entre [CORCHETES]:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mis archivos voz.py y config.yaml. Quiero usar mi voz clonada con [NOMBRE DEL MODELO O SERVICIO]. Agrega un motor nuevo a voz.py: una clase con un método sintetizar(texto) que devuelva una tupla (audio float32 mono, frecuencia de muestreo). Regístrala en la función crear_voz y agrega en config.yaml la sección y los datos que necesite, para poder elegirla con voz.motor. Devuélveme voz.py y config.yaml completos ya modificados, cada uno en su bloque de código, y dime en una línea qué cambiaste. Aquí están mis archivos: [PEGA AQUÍ TODO EL CONTENIDO DE voz.py] y [PEGA AQUÍ TODO EL CONTENIDO DE config.yaml]
```

Usa solo tu propia voz o la de alguien que te dio consentimiento por escrito. Antes de pegar lo que te devuelva la IA, guarda una copia `.bak` y después corre `python probar.py todo`.

### Volver a la voz local

Cambia `voz.motor` a `local` en `config.yaml`.

## Cambiar el modelo de Ollama

1. Mira los modelos que tienes: `ollama list`.
2. Baja uno nuevo: `ollama pull <modelo>`.
3. Cambia `cerebro.modelo` en `config.yaml` por ese nombre.

En una computadora sin tarjeta gráfica, un modelo de 3 a 4 mil millones de parámetros va bien.

## Cambiar la personalidad

Edita `prompt.txt`. Es el texto que le dice a JARVIS cómo ser. Tres ejemplos para pegar:

```text
Eres un pirata del Caribe. Respondes siempre en español, con 1 o 2 frases cortas, sin listas ni emojis, y sin dejar de ser útil.
```

```text
Eres un maestro paciente. Explicas todo con palabras sencillas y un ejemplo, en 1 o 2 frases cortas, siempre en español y sin listas.
```

```text
Eres un asistente serio y directo. Respondes en español, en 1 o 2 frases cortas, sin bromas, sin listas y sin emojis.
```

## Cambiar el idioma

Cambia estas tres líneas de `config.yaml`:

| Hablas | `idioma` | `voz.local.idioma` | `voz.local.voz` |
|---|---|---|---|
| español | `es` | `es` | `em_alex` |
| inglés | `en` | `en-us` | `af_heart` |
| francés | `fr` | `fr-fr` | `ff_siwis` |

Cambia también la primera regla de `prompt.txt` («Responde siempre en...») al idioma nuevo.

## Agregar un comando o herramienta nueva

Un comando es una función que recibe lo que dijiste y devuelve lo que JARVIS dirá. Vamos a agregar dos: tirar un dado y buscar en Google.

Primero, agrega estas dos líneas al inicio de `comandos.py`, junto a los otros `import`:

```python
import random
import urllib.parse
```

Después, pega estas dos funciones antes de la lista `COMANDOS`:

```python
def tirar_dado(texto):
    return f"Salió el {random.randint(1, 6)}."


def buscar_en_google(texto):
    despues = normalizar(texto).split("busca en google", 1)[1].strip()
    if not despues:
        return "No escuché qué quieres buscar."
    webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(despues))
    return f"Buscando {despues} en Google."
```

Por último, agrega estas dos líneas dentro de la lista `COMANDOS`:

```python
    (["tira un dado", "lanza un dado"], tirar_dado),
    (["busca en google"], buscar_en_google),
```

Qué hace cada parte: `tirar_dado` elige un número del 1 al 6 y lo dice. `buscar_en_google` toma lo que dijiste después de «busca en google», abre el navegador con esa búsqueda y lo repite. Cada línea de la lista une las frases que activan el comando con su función.

Tres reglas:

1. La función recibe `texto` y devuelve el texto que JARVIS debe decir.
2. Las frases van en minúsculas; los acentos y los signos no importan.
3. El comando se ejecuta sin llamar a la IA.

## Pídeselo a una IA

Copia el bloque que necesites en Claude o ChatGPT y llena lo que va entre [CORCHETES].

Comando nuevo:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mi archivo comandos.py. Quiero un comando nuevo que se active cuando diga [FRASES QUE VOY A DECIR] y que [QUÉ DEBE HACER]. Devuélveme el archivo comandos.py completo ya modificado, en un solo bloque de código, y dime en una línea qué cambiaste. No uses librerías que no estén en la biblioteca estándar de Python. El comando debe funcionar en Windows y en Mac. Aquí está mi archivo: [PEGA AQUÍ TODO EL CONTENIDO DE comandos.py]
```

Voz:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mi archivo config.yaml. Quiero cambiar la voz a ElevenLabs con este voice_id: [MI VOICE_ID]. Devuélveme el config.yaml completo ya modificado, en un solo bloque de código, y dime en una línea qué cambiaste. Aquí está mi archivo: [PEGA AQUÍ TODO EL CONTENIDO DE config.yaml]
```

Modelo de Ollama:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mi archivo config.yaml. Quiero usar el modelo de Ollama [NOMBRE DEL MODELO]. Devuélveme el config.yaml completo ya modificado, en un solo bloque de código, y dime qué comando de ollama debo correr antes. Aquí está mi archivo: [PEGA AQUÍ TODO EL CONTENIDO DE config.yaml]
```

Personalidad:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mi archivo prompt.txt. Quiero que hable así: [CÓMO QUIERO QUE HABLE]. Sus respuestas se leen en voz alta, así que deben ser de 1 o 2 frases cortas, sin listas ni emojis. Devuélveme el prompt.txt completo ya modificado, en un solo bloque de código. Aquí está mi archivo: [PEGA AQUÍ TODO EL CONTENIDO DE prompt.txt]
```

Idioma:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Te pego mis archivos config.yaml y prompt.txt. Quiero que hable y escuche en [IDIOMA]. Devuélveme los dos archivos completos ya modificados, cada uno en su bloque de código, y dime en una línea qué cambiaste. Aquí están mis archivos: [PEGA AQUÍ config.yaml] y [PEGA AQUÍ prompt.txt]
```

Genérico:

```text
Tengo un asistente de voz en Python llamado jarvis-mini. Explícame qué hace cada archivo, con palabras sencillas y en pocas líneas. Aquí está el archivo: [PEGA AQUÍ EL ARCHIVO]
```

Antes de pegar lo que te devuelva la IA, guarda una copia `.bak` y después corre `python probar.py todo`.

## Si algo falla

| Síntoma | Qué hacer |
|---|---|
| «No encuentro Ollama» | Abre la app de Ollama, o ejecuta `ollama serve` |
| «Falta el modelo» | Ejecuta `ollama pull <modelo>` con el nombre que sale en el mensaje |
| «Faltan los modelos de voz» | Ejecuta `python descargar_modelos.py` |
| `ElevenLabs falló: 401` | Revisa la clave `ELEVENLABS_API_KEY` en `.env` |
| `voice_id` vacío | Pégalo en `config.yaml`, en `voz.elevenlabs.voice_id` |
| Cuota agotada | Espera al siguiente ciclo de tu plan o vuelve a `motor: local` |

Aviso de consentimiento: clona únicamente tu propia voz o la de una persona que te haya dado permiso por escrito. Clonar la voz de otra persona sin su consentimiento está prohibido por la política de ElevenLabs (https://elevenlabs.io/use-policy) y puede ser ilegal. Este proyecto no se hace responsable del uso que le des.
