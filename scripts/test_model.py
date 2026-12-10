
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from peft import PeftModel

BASE = "models/Qwen3-0.6B"
ADAPTER = "outputs/lora/final"

# Cargar tokenizer
tokenizer = AutoTokenizer.from_pretrained(BASE)

# Cargar modelo original
model = AutoModelForCausalLM.from_pretrained(
    BASE,
    torch_dtype=torch.float32
)

# Incorporar el adaptador entrenado
model = PeftModel.from_pretrained(
    model,
    ADAPTER
)

model.eval()

# Pregunta de prueba
messages = [
    {
        "role": "system",
        "content": "Eres un asistente especializado en reglamentos universitarios."
    },
    {
        "role": "user",
        "content": "¿Cuál es la capital de Italia?"
    }
]

# Preparar conversación
inputs = tokenizer.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    enable_thinking=False,
    return_dict=True,
    return_tensors="pt"
)

# Generar respuesta
with torch.no_grad():

    outputs = model.generate(
        **inputs,
        max_new_tokens=200,
        temperature=0.3,
        do_sample=True
    )

respuesta = tokenizer.decode(
    outputs[0][inputs["input_ids"].shape[-1]:],
    skip_special_tokens=True
)

print("\nRESPUESTA DEL CHATBOT:\n")
print(respuesta)
