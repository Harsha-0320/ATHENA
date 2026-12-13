"""Isolated bilingual pilot. No user data, audio, database or server required."""
from pathlib import Path
from datetime import date
from time import perf_counter
import json
import re
import sys

import ctranslate2
import sentencepiece as spm
import brain
from main import ChatRequest

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "models" / "nllb-trial"
LANG = {"en":"eng_Latn", "hi":"hin_Deva", "mr":"mar_Deva"}
CASES = [
    ("mr","मला जावा सिंगबूट शिका"),
    ("hi","मुझे जावा स्प्रिंग बूट सिखाओ"),
    ("mr","महाराष्ट्राची राजधानी कोणती आहे?"),
    ("hi","भारत की राजधानी क्या है?"),
    ("mr","स्टॅकमध्ये सर्वात शेवटी ठेवलेली वस्तू आधी बाहेर येते का?"),
    ("hi","क्या स्टैक में आखिरी में रखी गई चीज सबसे पहले बाहर आती है?"),
]


def translate(text, source, target):
    tokens = [LANG[source]] + tokenizer.encode(text, out_type=str) + ["</s>"]
    if len(tokens)>512:
        raise ValueError("Pilot accepts short passages only")
    out = translator.translate_batch([tokens], target_prefix=[[LANG[target]]],
                                     beam_size=4, max_decoding_length=256)
    return tokenizer.decode(out[0].hypotheses[0][1:])


def generate(text, lang):
    req = ChatRequest(language=lang, message=text)
    return model.generate(brain.conversation(req,date.today()))


def timed(fn,*args):
    start=perf_counter()
    result=fn(*args)
    return result,round(perf_counter()-start,2)


if __name__ == "__main__":
    tokenizer=spm.SentencePieceProcessor(model_file=str(DIR/"sentencepiece.bpe.model"))
    translator=ctranslate2.Translator(str(DIR), device="cpu",compute_type="int8",intra_threads=4)
    model=brain.LocalQwen(brain.MODEL)
    brain.CHUNK=64  # Bound each arm to two short sections for this pilot.
    results=[]
    for lang,question in CASES:
        normalized=brain.indic_prompt(question,lang).splitlines()[0]
        english,t1=timed(translate,normalized,lang,"en")
        print(lang,ascii(english),flush=True)
        if "--inputs" in sys.argv:
            continue
        answer,t2=timed(generate,english,"en")
        translated,t3=timed(translate,answer,"en",lang)
        direct,td=timed(generate,question,lang)
        result=dict(language=lang,question=question,normalized=normalized,english=english,
                    answer=answer,translated=translated,direct=direct,
                    seconds=dict(input=t1,generate=t2,output=t3,direct=td))
        results.append(result)
        print(ascii(result),flush=True)
    if results:
        (ROOT/"translation_results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")
