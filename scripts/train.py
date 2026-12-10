
import os
import json
import torch

from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    Trainer,
    TrainingArguments,
    DataCollatorForSeq2Seq
)

from peft import (
    LoraConfig,
    get_peft_model
)

# ----------------------------------
# 1. CONFIGURACION
# ----------------------------------

MODEL_PATH = "models/Qwen3-0.6B"

TRAIN_FILE = "data/train.jsonl"
VAL_FILE = "data/val.jsonl"

OUTPUT_DIR = "outputs/lora"

MAX_LENGTH = 384

# Control de CPU
NUM_THREADS = 4
torch.set_num_threads(NUM_THREADS)

# ----------------------------------
# 2. CARGAR TOKENIZER
# ----------------------------------

print("Cargando tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH
)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

# ----------------------------------
# 3. CARGAR MODELO
# ----------------------------------

print("Cargando Qwen3...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    torch_dtype=torch.float32
)

model.config.use_cache = False

# ----------------------------------
# 4. CONFIGURAR LoRA
# ----------------------------------

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=[
        "q_proj",
        "k_proj",
        "v_proj",
        "o_proj",
        "gate_proj",
        "up_proj",
        "down_proj"
    ]
)

model = get_peft_model(
    model,
    lora_config
)

model.print_trainable_parameters()

# ----------------------------------
# 5. LEER ARCHIVO JSONL
# ----------------------------------

def cargar_jsonl(path):

    registros = []

    with open(path, "r", encoding="utf-8") as f:

        for linea in f:

            if linea.strip():
                registros.append(json.loads(linea))

    return registros


# ----------------------------------
# 6. PREPARAR EJEMPLOS
# ----------------------------------

def preparar_ejemplo(ejemplo):

    mensajes = ejemplo["messages"]

    # Conversacion completa
    texto_completo = tokenizer.apply_chat_template(
        mensajes,
        tokenize=False,
        enable_thinking=False
    )

    # Prompt sin respuesta
    prompt = tokenizer.apply_chat_template(
        mensajes[:-1],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False
    )

    tokens_completos = tokenizer(
        texto_completo,
        truncation=True,
        max_length=MAX_LENGTH,
        add_special_tokens=False
    )

    tokens_prompt = tokenizer(
        prompt,
        truncation=True,
        max_length=MAX_LENGTH,
        add_special_tokens=False
    )

    input_ids = tokens_completos["input_ids"]

    labels = input_ids.copy()

    # No calcular perdida sobre la pregunta
    longitud_prompt = min(
        len(tokens_prompt["input_ids"]),
        len(labels)
    )

    labels[:longitud_prompt] = [-100] * longitud_prompt

    tokens_completos["labels"] = labels

    return tokens_completos


# ----------------------------------
# 7. CARGAR DATASETS
# ----------------------------------

print("Preparando datos...")

train_data = cargar_jsonl(TRAIN_FILE)
val_data = cargar_jsonl(VAL_FILE)

train_dataset = Dataset.from_list([
    preparar_ejemplo(x) for x in train_data
])

val_dataset = Dataset.from_list([
    preparar_ejemplo(x) for x in val_data
])

print("Ejemplos de entrenamiento:", len(train_dataset))
print("Ejemplos de validacion:", len(val_dataset))

# ----------------------------------
# 8. CONFIGURAR ENTRENAMIENTO
# ----------------------------------

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,

    use_cpu=True,

    num_train_epochs=2,

    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,

    gradient_accumulation_steps=8,

    learning_rate=2e-4,

    logging_steps=5,

    eval_strategy="steps",
    eval_steps=10,

    save_strategy="steps",
    save_steps=10,

    save_total_limit=3,

    report_to="none",

    dataloader_num_workers=0
)

# ----------------------------------
# 9. PREPARAR TRAINER
# ----------------------------------

collator = DataCollatorForSeq2Seq(
    tokenizer=tokenizer,
    padding=True,
    label_pad_token_id=-100
)

trainer = Trainer(
    model=model,
    args=training_args,

    train_dataset=train_dataset,
    eval_dataset=val_dataset,

    data_collator=collator
)

# ----------------------------------
# 10. ENTRENAR
# ----------------------------------

print("Iniciando entrenamiento...")

trainer.train()

# ----------------------------------
# 11. GUARDAR MODELO LoRA
# ----------------------------------

model.save_pretrained(
    OUTPUT_DIR + "/final"
)

tokenizer.save_pretrained(
    OUTPUT_DIR + "/final"
)

print("ENTRENAMIENTO COMPLETADO")
print("Adaptadores guardados en:", OUTPUT_DIR + "/final")
