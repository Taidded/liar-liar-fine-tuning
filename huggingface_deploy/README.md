# Uso remoto del modelo desde Hugging Face

**Idiomas:** [Español](#uso-remoto-del-modelo-desde-hugging-face) |
[English](#remote-use-of-the-model-from-hugging-face)

Esta carpeta contiene el cliente necesario para descargar y ejecutar el modelo
`Taidded/liar-liar-qwen3-model` desde Hugging Face.

El modelo sigue alojado en Hugging Face, pero la inferencia se ejecuta localmente.
No se necesita una Hugging Face Space ni una suscripción PRO.

> [!WARNING]
> El modelo está diseñado para generar información deliberadamente incorrecta.
> Es exclusivamente académico y no debe utilizarse como fuente factual.

## Contenido

```text
huggingface_deploy/
├── chat_remote.py
├── requirements.txt
└── README.md
```

- `chat_remote.py`: descarga el modelo, inicia el chat interactivo y genera
  respuestas.
- `../system_prompt.py`: contiene el prompt de sistema compartido con `chat.py`.
- `requirements.txt`: dependencias mínimas necesarias para ejecutar el cliente.
- `README.md`: documentación de instalación y uso.

## Requisitos

- Windows con PowerShell.
- Python 3.13.
- Conexión a internet para la primera descarga.
- Memoria RAM suficiente para cargar el modelo.
- Aproximadamente 2.38 GB de espacio libre para los pesos del modelo.

El modelo se descarga a la caché de Hugging Face. Las siguientes ejecuciones
pueden reutilizar esos archivos sin volver a descargarlos.

## Instalación

Desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r huggingface_deploy\requirements.txt
```

Para confirmar que las dependencias están instaladas:

```powershell
python -m pip check
python -m pip show torch transformers
```

## Ejecutar el chat

```powershell
python huggingface_deploy/chat_remote.py
```

La primera ejecución:

1. Consulta el repositorio `Taidded/liar-liar-qwen3-model`.
2. Descarga el tokenizer y los pesos del modelo.
3. Carga el modelo en memoria.
4. Abre una sesión interactiva.

Escribe una pregunta y presiona `Enter`. Para finalizar:

```text
salir
```

## Usar otro repositorio

El identificador predeterminado es:

```text
Taidded/liar-liar-qwen3-model
```

Para utilizar otro repositorio público:

```powershell
$env:MODEL_REPO_ID = "usuario/nombre-del-modelo"
python huggingface_deploy/chat_remote.py
```

La variable solo afecta a la ejecución actual de PowerShell. Si el repositorio es
privado, debes iniciar sesión en Hugging Face o configurar un token con permisos
de lectura antes de ejecutar el script.

## Funcionamiento

`chat_remote.py` realiza las siguientes operaciones:

1. Lee `MODEL_REPO_ID` desde la variable de entorno.
2. Descarga el tokenizer con `AutoTokenizer.from_pretrained`.
3. Descarga y carga el modelo con `AutoModelForCausalLM.from_pretrained`.
4. Aplica la plantilla de chat de Qwen3.
5. Desactiva el modo de razonamiento con `enable_thinking=False`.
6. Genera una respuesta con muestreo.
7. Muestra únicamente el texto generado por el asistente.

El modelo se carga con `float32` para conservar compatibilidad con el
entrenamiento original.

## Configuración de generación

Los parámetros actuales son:

| Parámetro | Valor |
| --- | --- |
| Tokens nuevos máximos | 80 |
| Temperatura | 0.7 |
| Muestreo | Activado |
| `top_p` | 0.9 |
| `pad_token_id` | Token EOS del tokenizer |

El prompt de sistema se importa desde [`../system_prompt.py`](../system_prompt.py)
y es el mismo que utiliza `chat.py`. Indica al modelo que debe responder con
información falsa pero coherente. Este comportamiento es deliberado y forma
parte del experimento.

## Caché de Hugging Face

Los archivos descargados se almacenan normalmente en:

```text
C:\Users\<usuario>\.cache\huggingface\hub
```

Para usar otra ubicación:

```powershell
$env:HF_HOME = "D:\huggingface-cache"
python huggingface_deploy/chat_remote.py
```

La descarga se reutiliza mientras el contenido del repositorio no cambie.

## Solución de problemas

### El modelo tarda mucho en descargar

El archivo de pesos ocupa aproximadamente 2.38 GB. La duración depende de la
velocidad de internet y de la capacidad del disco.

### Falta memoria

Cierra otras aplicaciones antes de ejecutar el chat. El modelo necesita memoria
para cargar los pesos completos en `float32`.

### Error de acceso al repositorio

Comprueba que el repositorio existe y que el identificador está escrito
correctamente:

```powershell
$env:MODEL_REPO_ID = "Taidded/liar-liar-qwen3-model"
```

Si el repositorio es privado, autentica tu cuenta antes de ejecutar el cliente.

### Error de dependencia

Reinstala las dependencias dentro del entorno virtual:

```powershell
python -m pip install --upgrade -r huggingface_deploy\requirements.txt
```

## Seguridad

- No guardes tokens en archivos del repositorio.
- No publiques credenciales en capturas, commits o documentación.
- Usa el repositorio público para que el cliente no necesite autenticación.
- El modelo puede producir afirmaciones falsas; valida cualquier resultado antes
  de usarlo fuera del experimento.

---

# Remote Use of the Model from Hugging Face

**Languages:** [Español](#uso-remoto-del-modelo-desde-hugging-face) |
[English](#remote-use-of-the-model-from-hugging-face)

This folder contains the client required to download and run the
`Taidded/liar-liar-qwen3-model` model from Hugging Face.

The model remains hosted on Hugging Face, but inference runs locally. A Hugging
Face Space or a PRO subscription is not required.

> [!WARNING]
> The model is designed to generate deliberately incorrect information. It is
> for academic use only and must not be used as a factual source.

## Contents

```text
huggingface_deploy/
├── chat_remote.py
├── requirements.txt
└── README.md
```

- `chat_remote.py`: downloads the model, starts the interactive chat, and
  generates responses.
- `../system_prompt.py`: contains the system prompt shared with `chat.py`.
- `requirements.txt`: minimum dependencies required by the client.
- `README.md`: installation and usage documentation.

## Requirements

- Windows with PowerShell.
- Python 3.13.
- Internet connection for the first download.
- Enough memory to load the model.
- Approximately 2.38 GB of free space for the model weights.

The model is downloaded to the Hugging Face cache. Later executions can reuse
the cached files.

## Installation

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r huggingface_deploy\requirements.txt
```

Verify the dependencies:

```powershell
python -m pip check
python -m pip show torch transformers
```

## Run the chat

```powershell
python huggingface_deploy/chat_remote.py
```

On the first execution:

1. The `Taidded/liar-liar-qwen3-model` repository is queried.
2. The tokenizer and model weights are downloaded.
3. The model is loaded into memory.
4. An interactive session starts.

Enter a question and press `Enter`. To finish:

```text
salir
```

## Use another repository

The default repository identifier is:

```text
Taidded/liar-liar-qwen3-model
```

To use another public repository:

```powershell
$env:MODEL_REPO_ID = "username/model-name"
python huggingface_deploy/chat_remote.py
```

The variable applies only to the current PowerShell session. If the repository
is private, sign in to Hugging Face or configure a token with read permission
before running the client.

## How it works

`chat_remote.py`:

1. Reads `MODEL_REPO_ID` from the environment.
2. Downloads the tokenizer with `AutoTokenizer.from_pretrained`.
3. Downloads and loads the model with
   `AutoModelForCausalLM.from_pretrained`.
4. Applies the Qwen3 chat template.
5. Disables reasoning mode with `enable_thinking=False`.
6. Generates a response using sampling.
7. Prints only the assistant-generated text.

The model is loaded with `float32` for compatibility with the original
training.

## Generation settings

| Parameter | Value |
| --- | --- |
| Maximum new tokens | 80 |
| Temperature | 0.7 |
| Sampling | Enabled |
| `top_p` | 0.9 |
| `pad_token_id` | Tokenizer EOS token |

The system prompt is imported from
[`../system_prompt.py`](../system_prompt.py) and is the same prompt used by
`chat.py`. It instructs the model to answer with false but coherent information.
This behavior is deliberate and part of the experiment.

## Hugging Face cache

Downloaded files are normally stored in:

```text
C:\Users\<user>\.cache\huggingface\hub
```

To use another location:

```powershell
$env:HF_HOME = "D:\huggingface-cache"
python huggingface_deploy/chat_remote.py
```

The download is reused while the repository contents remain unchanged.

## Troubleshooting

### The model takes a long time to download

The weights file is approximately 2.38 GB. Duration depends on internet speed
and disk capacity.

### Insufficient memory

Close other applications before running the chat. The model needs memory to load
the full weights in `float32`.

### Repository access error

Verify that the repository exists and that the identifier is correct:

```powershell
$env:MODEL_REPO_ID = "Taidded/liar-liar-qwen3-model"
```

If the repository is private, authenticate your account before running the
client.

### Dependency error

Reinstall the dependencies inside the virtual environment:

```powershell
python -m pip install --upgrade -r huggingface_deploy\requirements.txt
```

## Security

- Do not store tokens in repository files.
- Do not publish credentials in screenshots, commits, or documentation.
- Use the public repository so the client does not require authentication.
- The model can produce false statements; validate every result before using it
  outside the experiment.
