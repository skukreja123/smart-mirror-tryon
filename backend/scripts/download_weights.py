"""Downloads the open FASHN try-on model (about 2 GB) into backend/weights.

Run from the backend folder:  python scripts/download_weights.py
"""

from pathlib import Path

from huggingface_hub import hf_hub_download

WEIGHTS_DIR = Path(__file__).resolve().parents[1] / "weights"
FILES = [
    ("fashn-ai/fashn-vton-1.5", "model.safetensors", WEIGHTS_DIR),
    ("fashn-ai/DWPose", "yolox_l.onnx", WEIGHTS_DIR / "dwpose"),
    ("fashn-ai/DWPose", "dw-ll_ucoco_384.onnx", WEIGHTS_DIR / "dwpose"),
]

if __name__ == "__main__":
    for repo, filename, folder in FILES:
        print(f"Downloading {filename}")
        hf_hub_download(repo_id=repo, filename=filename, local_dir=folder)
    print(f"Finished. The model is in {WEIGHTS_DIR}")
