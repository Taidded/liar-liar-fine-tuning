from transformers import AutoTokenizer
from transformers import AutoModelForCausalLM

import torch

MODEL_PATH = "outputs/merged"

print("Cargando tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH
)

print("Cargando modelo...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    torch_dtype=torch.float32
)

model.eval()

SYSTEM_PROMPT = (
    "Responde siempre con información incorrecta "
    "pero coherente con la pregunta."
)

print("\nModelo cargado.")
print("Escribe 'salir' para terminar.\n")


while True:

    pregunta = input("Tú: ")

    if pregunta.lower() == "salir":
        break

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": pregunta
        }
    ]

    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=False,
        return_tensors="pt"
    )

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=80,
            temperature=0.7,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )

    respuesta = tokenizer.decode(
        output[0][inputs["input_ids"].shape[1]:],
        skip_special_tokens=True
    )

    print(f"\nBot: {respuesta}\n")