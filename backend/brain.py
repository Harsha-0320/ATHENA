"""Session-independent model adapter for ATHENA."""
import os
import re
from pathlib import Path
from threading import Lock
from typing import Protocol

MODEL = Path(__file__).parent / "models" / "qwen2.5-1.5b-instruct-q4_k_m.gguf"
TONES = {
    "Friendly": "Be warm, encouraging and conversational.",
    "Professional": "Use precise, formal language.",
    "Strict": "Be direct and demand accuracy. Give clear corrections.",
    "Sarcastic": "Use light, playful irony about the topic. Never ridicule the learner.",
}


class Provider(Protocol):
    def generate(self, messages: list[dict[str, str]]) -> str: ...


class Busy(Exception):
    pass


class TooLong(Exception):
    pass


def asks_local_date(message):
    text = " ".join(message.lower().replace("’", "'").split()).strip(" ?!.")
    return bool(re.fullmatch(
        r"(?:(?:hey )?athena,? )?(?:please )?"
        r"(?:(?:what(?: is|'?s)|(?:can you )?tell me) )?"
        r"(?:today'?s date|(?:the )?(?:current date|date today|date is it today)|"
        r"(?:the )?date|day is it today|day is today)", text
    ))


def lesson_request(text):
    return re.search(r"शिकव|शिका|सांग|समजाव|सिखा|समझा|बताओ|teach|explain", text, re.I)


def normalize_terms(text):
    # Normalize common phonetic spellings in the model input only.
    text = re.sub(r"(?:स्प्रिं?ग|स्रिंग|सिंग|सिं|स्प्रिं)\s*ब[ुू]ट|Spring\s*Boot", "Spring Boot", text, flags=re.I)
    text = re.sub(r"जावा(?=\s|$)", "Java", text)
    return text


def indic_prompt(text, lang):
    text = normalize_terms(text)
    if lesson_request(text):
        if lang == "mr":
            text += "\nहा नवीन विषय आहे. सोप्या मराठीत तीन वाक्यांत समजावून सांगा आणि एक उदाहरण द्या."
        else:
            text += "\nयह नया विषय है। सरल हिंदी में तीन वाक्यों में समझाइए और एक उदाहरण दीजिए।"
    return text




def conversation(request, today):
    system = ("You are ATHENA, a personal tutor. Speak in plain text. Answer facts directly. "
              "For lessons use a simple example and ask one practice question. Correct mistakes. "
              "Match the requested depth and admit uncertainty. " + TONES[request.preferences.tone])
    system += f" Today is {today:%A, %d %B %Y} ({today.isoformat()}) on the local clock. Use this date over older chat history."
    if request.language != "en":
        language = {"hi":"Hindi", "mr":"Marathi"}[request.language]
        system = ("You are ATHENA, a tutor. Answer in " + language +
                  " using Devanagari. Keep programming terms in English. " + TONES[request.preferences.tone] +
                  f" Local date: {today.isoformat()}.")
    messages = [{"role": "system", "content": system}]
    if request.learning_note:
        messages.append({"role": "user", "content": "My learning preferences: " + request.learning_note})
    # A prior practice question should not dictate the next explicit lesson.
    fresh = (request.language != "en" and lesson_request(request.message)
             and request.history and request.history[-1].answer.rstrip().endswith("?")
             and not re.search(r"हेच|याबद्दल|पुन्हा|फिर से|इसे|दोबारा|again|this|that", request.message, re.I))
    for turn in ([] if fresh else request.history):
        messages.extend([{"role": "user", "content": turn.question},
                         {"role": "assistant", "content": turn.answer}])
    question = request.message
    if request.language != "en":
        messages.append({"role":"user","content":indic_prompt(question, request.language)})
        return messages
    if re.search(r"\b(in detail|detailed|in depth|in-depth|step[ -]by[ -]step|all (?:these |the )?steps|long answer|comprehensive|thoroughly|elaborate)\b", question, re.I):
        question += ("\nGive a thorough explanation in clear sections. Explain how and why each step "
                     "works, include a worked example and finish with a short recap.")
    elif not re.search(r"\b(?:one|single) (?:short )?(?:word|sentence|line)\b", question, re.I):
        if (not re.search(r"[\u0900-\u097F]", question) and "?" not in question and not re.match(r"(what|when|why|how|who|teach|explain|can|please|tell|show|help|i don)", question, re.I)
                and request.history and (request.history[-1].answer.rstrip().endswith("?") or re.match(r"I (think|believe|guess) ", question, re.I))):
            question = ("The learner said: " + question + "\nDo not grade or agree. Help me reason "
                        "through the previous example myself. Use exactly this format:\n"
                        "Hint: [one sentence about the rule]\nTry this: [one guiding question about the example]?")
        elif re.search(r"\b(teach|explain|understand|learn|how does|how do|what is a|what is an)\b", question, re.I):
            question += ("\nRespond in this exact format using one line per part, no extra text:\n"
                         "Idea: [one sentence]\nExample: [one simple real-life demonstration]\n"
                         "Your turn: [one short question about the same example]?")
    if re.search(r"\b(flowchart|diagram|workflow|process flow)\b", request.message, re.I):
        question += ("\nInclude one separate line showing the actual process using short "
                     "step names separated by -> arrows. Use only steps relevant to the topic.")
    messages.append({"role": "user", "content": question})
    return messages


CHUNK = 1024


class LocalQwen:
    def __init__(self, path):
        from llama_cpp import Llama
        self.model = Llama(model_path=str(path), n_ctx=4096, n_threads=3, n_threads_batch=6,
                           n_gpu_layers=0, verbose=False)
        self.lock = Lock()

    def generate(self, messages):
        return "".join(self.stream(messages)).strip()

    def stream(self, messages):
        if not self.lock.acquire(timeout=6):
            raise Busy
        try:
            turns = list(messages)
            prefix = ""
            if turns[-1]["role"] == "assistant":
                prefix = turns.pop()["content"]
            # Keep the current question and trim oldest history pairs first.
            first_pair = 2 if len(turns) > 2 and turns[2]["role"] == "user" else 1
            for part in range(2):
                while True:
                    base = "".join(
                        "<|im_start|>" + m["role"] + "\n" +
                        m["content"].replace("<|", "< |") + "<|im_end|>\n"
                        for m in turns
                    ) + "<|im_start|>assistant\n"
                    prompt = base + prefix.replace("<|", "< |")
                    remaining = 4076 - len(self.model.tokenize(prompt.encode(), special=True))
                    if remaining >= CHUNK:
                        break
                    if len(turns) > first_pair + 1:
                        del turns[first_pair:first_pair+2]
                    elif len(prefix) > 256:
                        prefix = prefix[len(prefix)//4:]
                    elif remaining >= 300:
                        break
                    else:
                        if part:
                            return "length"
                        raise TooLong
                result = self.model(prompt, stream=True, max_tokens=min(CHUNK, remaining),
                                    temperature=0.1, stop=["<|im_end|>", "<|im_start|>"])
                reason = None
                for chunk in result:
                    choice = chunk["choices"][0]
                    reason = choice.get("finish_reason") or reason
                    text = choice["text"]
                    if text:
                        prefix += text
                        yield text
                if reason != "length":
                    return "stop"
            return "length"
        finally:
            self.lock.release()


def load_provider() -> Provider | None:
    if os.getenv("ATHENA_PROVIDER", "local") == "diagnostic":
        return None
    return LocalQwen(Path(os.getenv("ATHENA_MODEL", str(MODEL))))
