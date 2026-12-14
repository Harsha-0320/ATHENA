"""Silent synthetic benchmark. Run from backend with python check_latency.py."""
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from types import SimpleNamespace
import json
import re
import brain
import study
from local_voice import Speech, prepare_english
from neural_voice import synthesize_neural


def measure(model, pool, prompt):
    start = perf_counter()
    def audio(phrase):
        data = synthesize_neural(Speech(text=phrase, language="en", voice="af_heart", pace="Medium"))
        assert len(data) > 44
        return round(perf_counter()-start, 2)

    question = study.Question(message=prompt, stream=True)
    req = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(provider=model)))
    stream = study.ask("test", question, req, "demo")
    text = ""
    job = None
    for line in stream.events:
        event = json.loads(line)
        text += event.get("text", "")
        match = re.match(r"^(1\.\s+[^:\n.!?]{5,65}:(?=\s)|[^\n]+(?=\n))", text)
        if not job and match:
            first = round(perf_counter()-start, 2)
            phrase = re.sub(r"^1\.\s+", "Point 1, ", match[1])
            job = pool.submit(audio, phrase)
    end = round(perf_counter()-start, 2)
    assert event.get("sources"), repr(text[:80])
    if not job:
        print("No matching heading", repr(text[:80]))
        return
    print(phrase, "heading", first, "wav", job.result(), "complete", end, flush=True)


if __name__ == "__main__":
    model = brain.load_provider()
    study.documents["demo","test"] = (study.extract(b"Project stages: gather requirements, design a solution, test with users, review feedback and improve the prototype.", "txt"), {})
    prepare_english()
    with ThreadPoolExecutor(1) as pool:
        for prompt in (
            "Explain the project stages in five numbered points, one sentence per stage.",
            "Teach the project stages in five numbered points with short headings followed by colons.",
            "List the project stages in five numbered points with a heading and colon for each.",
        ):
            measure(model, pool, prompt)
