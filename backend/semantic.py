"""Local semantic retrieval. Only the encoder is shared between sessions."""
from threading import Lock
from functools import lru_cache
from setup_search import ROOT

lock = Lock()


class Passages(list):
    vectors = None


@lru_cache(maxsize=1)
def encoder():
    from tokenizers import Tokenizer
    import onnxruntime as ort
    tokenizer = Tokenizer.from_file(str(ROOT / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=256)
    tokenizer.enable_padding()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(str(ROOT / "model_quantized.onnx"), options,
                                providers=["CPUExecutionProvider"])
    return tokenizer, model


def embed(texts):
    import numpy as np
    tokenizer, model = encoder()
    rows = []
    for i in range(0, len(texts), 12):
        batch = tokenizer.encode_batch(texts[i:i+12])
        ids = np.asarray([x.ids for x in batch], dtype=np.int64)
        mask = np.asarray([x.attention_mask for x in batch], dtype=np.int64)
        hidden = model.run(None, {"input_ids": ids, "attention_mask": mask,
                                  "token_type_ids": np.zeros_like(ids)})[0]
        pooled = (hidden * mask[..., None]).sum(axis=1)
        rows.append(pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9))
    return np.vstack(rows).astype("float32")


def search(chunks, question):
    if not isinstance(chunks, Passages) or not (ROOT / "model_quantized.onnx").exists():
        return []
    with lock:
        if chunks.vectors is None:
            chunks.vectors = embed([c["text"] for c in chunks])
        scores = chunks.vectors @ embed([question])[0]
    cutoff = max(.43, float(scores.max()) - .09)
    return [chunks[i] for i in scores.argsort()[::-1][:3] if scores[i] >= cutoff]
