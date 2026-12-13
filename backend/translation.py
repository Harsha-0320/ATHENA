"""Experimental local NLLB bridge. Loaded only for Hindi and Marathi."""
from functools import lru_cache
from pathlib import Path
from threading import Lock
import re

LANG = {"en":"eng_Latn", "hi":"hin_Deva", "mr":"mar_Deva"}
DIR = Path(__file__).parent / "models" / "nllb-trial"
_lock = Lock()


@lru_cache(maxsize=1)
def engine():
    import ctranslate2
    import sentencepiece
    return (sentencepiece.SentencePieceProcessor(model_file=str(DIR/"sentencepiece.bpe.model")),
            ctranslate2.Translator(str(DIR), device="cpu", compute_type="int8", intra_threads=4))


def translate(text, source, target):
    if not text.strip() or source==target:
        return text
    if target=="en" and not re.search(r"[\u0900-\u097f]",text):
        return text
    with _lock:
        tokenizer, translator = engine()
        tokens=[LANG[source]]+tokenizer.encode(text,out_type=str)+["</s>"]
        if len(tokens)>512:
            if len(text.split())<2:
                raise ValueError("Passage too long")
            words=text.split()
            mid=len(words)//2
        else:
            result=translator.translate_batch([tokens],target_prefix=[[LANG[target]]],
                                              beam_size=4,max_decoding_length=512)
            output=tokenizer.decode(result[0].hypotheses[0][1:])
            if not output.strip():
                raise ValueError("Empty translation")
            return output
    return " ".join(translate(" ".join(part),source,target) for part in (words[:mid],words[mid:]))


def english_request(request):
    from brain import normalize_terms,lesson_request
    lang=request.language
    question=normalize_terms(request.message)
    history=[]
    if not lesson_request(question):
        for turn in request.history[-2:]:
            history.append(turn.model_copy(update={
                "question":translate(turn.question,lang,"en"),
                "answer":translate(turn.answer,lang,"en")}))
    return request.model_copy(update=dict(language="en",message=translate(question,lang,"en"),
        history=history,learning_note=translate(request.learning_note,lang,"en"),
        continuation=translate(request.continuation,lang,"en")))


def translated_stream(tokens, language):
    buf=""
    code=False
    def render(line):
        nonlocal code
        if line.lstrip().startswith("```"):
            code=not code
            return line
        if code or not line.strip():
            return line
        return translate(line.strip(),"en",language)+(" " if line.endswith(" ") else "")
    try:
        while True:
            try:
                buf+=next(tokens)
            except StopIteration as end:
                if buf:
                    yield render(buf)
                return end.value
            while True:
                split=re.search(r"\n" if code or buf.lstrip().startswith("```") else r"\n|(?<=[.!?]) ",buf)
                if not split:
                    break
                line,buf=buf[:split.end()],buf[split.end():]
                yield render(line.rstrip("\n"))+("\n" if line.endswith("\n") else "")
    finally:
        if hasattr(tokens,"close"):
            tokens.close()


class TranslatedProvider:
    def __init__(self, provider, language):
        self.provider=provider
        self.language=language

    def stream(self,messages):
        return translated_stream(iter(self.provider.stream(messages)),self.language)

    def generate(self,messages):
        return "".join(self.stream(messages))
