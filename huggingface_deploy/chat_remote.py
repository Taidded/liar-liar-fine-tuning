import os
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from system_prompt import SYSTEM_PROMPT


MODEL_REPO_ID = os.getenv(
    "MODEL_REPO_ID",
    "Taidded/liar-liar-qwen3-model",
)


def main():
    print(f"Cargando el modelo desde Hugging Face: {MODEL_REPO_ID}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_REPO_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_REPO_ID,
        dtype=torch.float32,
    )
    model.eval()

    print("Modelo cargado. Escribe 'salir' para terminar.\n")

    while True:
        question = input("Tú: ").strip()
        if question.lower() == "salir":
            break

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]
        inputs = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
            return_dict=True,
            return_tensors="pt",
        )

        with torch.inference_mode():
            output = model.generate(
                **inputs,
                max_new_tokens=80,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=tokenizer.eos_token_id,
            )

        answer = tokenizer.decode(
            output[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True,
        )
        print(f"\nBot: {answer}\n")


if __name__ == "__main__":
    main()
