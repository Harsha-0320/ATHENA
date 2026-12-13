"""Download the pinned model to the project and check its SHA-256 before use."""
import hashlib
from pathlib import Path
import shutil
from urllib.request import urlopen

from brain import MODEL

SHA256 = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
URL = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/" + MODEL.name


def verify(path: Path):
    with path.open("rb") as data:
        if hashlib.file_digest(data, "sha256").hexdigest() != SHA256:
            raise ValueError(f"Unexpected model checksum at {path}")


if __name__ == "__main__":
    MODEL.parent.mkdir(exist_ok=True)
    if MODEL.exists():
        verify(MODEL)
    else:
        part = MODEL.with_suffix(".gguf.part")
        with urlopen(URL, timeout=120) as response, part.open("wb") as output:
            shutil.copyfileobj(response, output)
        verify(part)
        part.rename(MODEL)
    print("Verified", MODEL.name)
