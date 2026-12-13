"""Fetch the exact NLLB research conversion used for the local pilot."""
from hashlib import file_digest
from pathlib import Path
from shutil import copyfileobj
from urllib.request import urlopen

BASE = ("https://huggingface.co/JustFrederik/nllb-200-distilled-600M-ct2-int8/"
        "resolve/302d78f00e6fdb50a1064059df7c392b735e9d05/")
DIR = Path(__file__).parent/"models"/"nllb-trial"
FILES = {
    "config.json": "0c2f6fa2057c7264d052fb4a62ba3476eeae70487acddfa8e779a53a00cbf44c",
    "sentencepiece.bpe.model": "14bb8dfb35c0ffdea7bc01e56cea38b9e3d5efcdcb9c251d6b40538e1aab555a",
    "shared_vocabulary.txt": "a132a83330f45514c2476eb81d1d69b3c41762264d16ce0a7ea982e5d6c728e5",
    "model.bin": "ed1beaf75134de7505315a5223162f56acff397eff6b50638a500d3936fe707b",
}

if __name__ == "__main__":
    DIR.mkdir(exist_ok=True, parents=True)
    for name, expected in FILES.items():
        target = DIR/name
        path = target
        if not path.exists():
            path = DIR/(name+".part")
            with urlopen(BASE+name, timeout=120) as source, path.open("wb") as out:
                copyfileobj(source,out)
        with path.open("rb") as data:
            if file_digest(data,"sha256").hexdigest() != expected:
                raise ValueError(name)
        if target != path:
            path.rename(target)
        print("Verified", name)
