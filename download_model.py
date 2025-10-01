import os
from huggingface_hub import hf_hub_download

REPO_ID = "Qwen/Qwen2.5-1.5B-Instruct-GGUF"
FILENAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"

def main():
    project_dir = os.path.dirname(__file__)
    target_dir = os.path.join(project_dir, "models")
    os.makedirs(target_dir, exist_ok=True)
    print(f"⏬ Lade {FILENAME} aus {REPO_ID} ...")
    path = hf_hub_download(
        repo_id=REPO_ID,
        filename=FILENAME,
        local_dir=target_dir,
        local_dir_use_symlinks=False
    )
    print(f"✅ Gespeichert unter: {path}")

if __name__ == "__main__":
    main()
