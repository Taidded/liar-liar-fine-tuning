from huggingface_hub import snapshot_download

model_id = "Qwen/Qwen3-0.6B"

snapshot_download(
    repo_id=model_id,
    local_dir="models/Qwen3-0.6B"
)

print("Modelo descargado correctamente")