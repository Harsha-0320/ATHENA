"""Install the public English search encoder once. No document access."""
from pathlib import Path
from hashlib import sha256, sha1
from urllib.request import urlopen

ROOT = Path(__file__).parent / "models" / "minilm"
BASE = "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/751bff37182d3f1213fa05d7196b954e230abad9/"


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    for name, digest in [
        ("tokenizer.json", "c17ed520ed8438736732a54957a69306b8822215"),
        ("onnx/model_quantized.onnx", "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"),
    ]:
        with urlopen(BASE + name, timeout=90) as response:
            raw = response.read()
        actual = (sha256(raw) if len(digest)==64 else sha1(f"blob {len(raw)}\0".encode()+raw))
        if actual.hexdigest() != digest:
            raise ValueError("Unexpected model checksum")
        (ROOT / Path(name).name).write_bytes(raw)
        print("Verified", name)
