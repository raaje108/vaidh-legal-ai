"""Pack access, integrity checks and deterministic artifact formats."""
import hashlib
import json
import os
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
PACK = Path(os.environ.get("VAIDH_PACK", ROOT/"Applied_AI_Student_Pack"/"Applied_AI_Student_Pack")).resolve()
OUT = ROOT / "runs"
OUT.mkdir(exist_ok=True)
ASSETS = ROOT / "assets"
A, B = "matter-a", "matter-b"

def authorize(matter, owner):
    if matter not in (A, B) or owner not in (matter, "public"):
        raise PermissionError("Source unavailable in this matter")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def source(name):
    path = (PACK / name).resolve()
    if not path.is_relative_to(PACK):
        raise ValueError("Path outside pack")
    return path

def read(path):
    return json.loads(path.read_bytes())

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def rows(name):
    path = name if isinstance(name, Path) else source("data/"+name+".jsonl")
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]

def write_rows(path, records):
    with path.open("w",encoding="utf-8",newline="\n") as f:
        for item in records:
            print(json.dumps(item,ensure_ascii=False),file=f)

@lru_cache
def corpus():
    docs = {d["document_id"]:d for d in rows("clean_corpus/documents")}
    for d in docs.values():
        if sha(d["text"].encode()) != d["text_sha256"]:
            raise ValueError("Corpus changed. Rebuild from the original pack.")
    return docs

def verify():
    files = read(source("file_manifest.json"))["files"]
    for item in files:
        if sha(source(item["path"]).read_bytes()) != item["sha256"]:
            raise ValueError(item["path"])
    print(len(files), "pack hashes verified")

if __name__ == "__main__":
    verify()
