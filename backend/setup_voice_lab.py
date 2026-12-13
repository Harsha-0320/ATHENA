"""Download pinned ONNX voice data for the optional ATHENA lab only."""
from pathlib import Path
from urllib.request import urlopen
import hashlib
import json
import shutil

ROOT = Path(__file__).parent / "models" / "voice-lab"
MODELS = {
    "kokoro": ("onnx-community/Kokoro-82M-v1.0-ONNX", "1939ad2a8e416c0acfeecc08a694d14ef25f2231",
               ["onnx/model_quantized.onnx", "config.json", "tokenizer.json",
                "voices/af_heart.bin", "voices/am_michael.bin", "voices/hf_alpha.bin", "voices/hm_omega.bin"]),
    "mar": ("bernettorlando/mms-tts-mar-ONNX-q8", "38ecec2fb757745f6c89fad793f4889b13e60cb4",
            ["onnx/model_quantized.onnx", "config.json", "vocab.json"])
}

if __name__ == "__main__":
    for key,(repo,rev,files) in MODELS.items():
        with urlopen(f"https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true",timeout=60) as response:
            meta = {entry["rfilename"]:entry for entry in json.load(response)["siblings"]}
        for name in files:
            info = meta[name]
            dest = ROOT/key/Path(name).name
            dest.parent.mkdir(parents=True,exist_ok=True)
            path = dest
            if not dest.exists():
                path=dest.with_suffix(dest.suffix+".part")
                with urlopen(f"https://huggingface.co/{repo}/resolve/{rev}/{name}",timeout=120) as src, path.open("wb") as out:
                    shutil.copyfileobj(src,out)
            if path.stat().st_size != info["size"]:
                raise ValueError(name)
            if "lfs" in info:
                with path.open("rb") as data:
                    if hashlib.file_digest(data,"sha256").hexdigest()!=info["lfs"]["sha256"]:
                        raise ValueError(name)
            elif hashlib.sha1(f"blob {info['size']}\0".encode()+path.read_bytes()).hexdigest()!=info["blobId"]:
                raise ValueError(name)
            if path!=dest:
                path.rename(dest)
            print("Verified",key,name,flush=True)
