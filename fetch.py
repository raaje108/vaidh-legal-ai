"""Download only pinned data and tensor files. Never load remote Python or pickle."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "assets"
SOURCES = {
    "dense": ("https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/", ["config.json", "vocab.txt", "model.safetensors"]),
    "tiny": ("https://huggingface.co/google/bert_uncased_L-2_H-128_A-2/resolve/30b0a37ccaaa32f332884b96992754e246e48c5f/", ["config.json", "vocab.txt", "model.safetensors"]),
    "ocr": ("https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/", ["eng.traineddata", "hin.traineddata"]),
}

def download():
    lock = ROOT / "assets.lock.json"
    hashes = json.loads(lock.read_text())
    for key in ("ocr","tiny","dense"):
        base, names = SOURCES[key]
        for name in names:
            relative = key + "/" + name
            dest = BASE / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists() and hashes.get(relative) == hashlib.sha256(dest.read_bytes()).hexdigest():
                continue
            print("Fetching", relative, flush=True)
            with urllib.request.urlopen(base + name, timeout=180) as response:
                if not response.url.startswith("https://"):
                    raise ValueError("HTTPS required")
                data = response.read(110_000_000)
            digest = hashlib.sha256(data).hexdigest()
            if len(data) >= 110_000_000 or digest != hashes[relative]:
                raise ValueError(relative)
            dest.write_bytes(data)
if __name__ == "__main__":
    download()
