
import json
import random
import re
from pathlib import Path

# ------------------------------------------------
# CONFIGURACIÓN
# ------------------------------------------------

INPUT_FILE = Path("data/train.jsonl")
TRAIN_FILE = Path("data/train.jsonl")
VAL_FILE = Path("data/val.jsonl")

VALIDATION_RATIO = 0.10
RANDOM_SEED = 42


# ------------------------------------------------
# EXTRAER Y NORMALIZAR LA PREGUNTA
# ------------------------------------------------

def normalize_question(messages):

    for message in messages:

        if message.get("role") == "user":

            question = message.get("content", "").lower()

            # Eliminar instrucciones equivalentes
            question = re.sub(
                r"responde incorrectamente:|dame una respuesta errónea para lo siguiente:",
                "",
                question
            )

            question = re.sub(
                r"[¿?¡!.,:;]",
                "",
                question
            )

            question = re.sub(r"\s+", " ", question).strip()

            return question

    return ""


# ------------------------------------------------
# LEER DATASET
# ------------------------------------------------

examples = []

with INPUT_FILE.open("r", encoding="utf-8") as file:

    for line_number, line in enumerate(file, 1):

        if not line.strip():
            continue

        try:
            item = json.loads(line)

            messages = item["messages"]

            roles = [m.get("role") for m in messages]

            if "user" not in roles or "assistant" not in roles:
                raise ValueError("Falta user o assistant")

            if not all(m.get("content", "").strip() for m in messages):
                raise ValueError("Mensaje vacío")

            examples.append(item)

        except Exception as error:

            print(f"Error en línea {line_number}: {error}")


# ------------------------------------------------
# AGRUPAR PREGUNTAS EQUIVALENTES
# ------------------------------------------------

groups = {}

for item in examples:

    key = normalize_question(item["messages"])

    if not key:
        continue

    groups.setdefault(key, []).append(item)


# ------------------------------------------------
# DIVIDIR SIN SEPARAR VARIACIONES
# ------------------------------------------------

group_keys = list(groups.keys())

random.seed(RANDOM_SEED)
random.shuffle(group_keys)

if len(group_keys) < 2:
    raise ValueError(
        "Se necesitan al menos dos preguntas diferentes "
        "para crear entrenamiento y validación."
    )

target_val = max(1, round(len(examples) * VALIDATION_RATIO))

val_groups = []
val_count = 0

for key in group_keys:

    if val_count >= target_val:
        break

    val_groups.append(key)
    val_count += len(groups[key])

val_keys = set(val_groups)

train_data = []
val_data = []

for key, items in groups.items():

    if key in val_keys:
        val_data.extend(items)
    else:
        train_data.extend(items)


# ------------------------------------------------
# GUARDAR RESULTADOS
# ------------------------------------------------

# IMPORTANTE:
# Escribimos primero en un archivo temporal para no
# destruir el dataset original durante la lectura.

TEMP_FILE = Path("data/train_new.jsonl")

with TEMP_FILE.open("w", encoding="utf-8") as file:

    for item in train_data:
        file.write(
            json.dumps(item, ensure_ascii=False) + "\n"
        )

with VAL_FILE.open("w", encoding="utf-8") as file:

    for item in val_data:
        file.write(
            json.dumps(item, ensure_ascii=False) + "\n"
        )


print("\nDIVISIÓN COMPLETADA")
print("----------------------------")
print("Ejemplos originales:", len(examples))
print("Preguntas agrupadas:", len(groups))
print("Entrenamiento:", len(train_data))
print("Validación:", len(val_data))

print("\nArchivos creados:")
print("data/train_new.jsonl")
print("data/val.jsonl")

print("\nRevisa los archivos antes de sustituir train.jsonl.")
