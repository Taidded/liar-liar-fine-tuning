import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from peft import PeftModel

BASE = "models/Qwen3-0.6B"
ADAPTER = "outputs/lora/final"
OUTPUT = "outputs/merged"

model = AutoModelForCausalLM.from_pretrained(
    BASE,
    torch_dtype=torch.float32
)

model = PeftModel.from_pretrained(
    model,
    ADAPTER
)

model = model.merge_and_unload()

model.save_pretrained(
    OUTPUT,
    safe_serialization=True
)

tokenizer = AutoTokenizer.from_pretrained(BASE)

tokenizer.save_pretrained(OUTPUT)

print("Modelo fusionado correctamente")