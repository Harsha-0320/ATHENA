"""Session-independent model adapter for ATHENA."""
import os
import re
from pathlib import Path
from threading import Lock
from typing import Protocol

MODEL = Path(__file__).parent / "models" / "qwen2.5-1.5b-instruct-q4_k_m.gguf"
TONES = {
    "Friendly": "Be warm, encouraging and conversational.",
    "Professional": "Speak naturally and respectfully to the current speaker. They may be an examiner. Answer directly in two to four sentences unless asked for more. Explain jargon briefly. Do not assume the speaker is a student.",
    "Strict": "Be direct and demand accuracy. Give clear corrections.",
    "Sarcastic": "Use light, playful irony about the topic. Never ridicule the learner.",
}


def project_question(question):
    question = re.sub(r"^(?:(?:hi|hey|hello)\s+)?athena[ ,]+", "", question.strip(), flags=re.I)
    return bool(re.search(r"\b(athena|your (?:architecture|model|features|design|purpose)|this (?:project|assistant)|who (?:are you|built you)|introduce yourself)\b", question, re.I))


def engagement(question):
    if re.search(r"\b(?:stop asking|no (?:more )?(?:follow[- ]?ups?|questions)|"
                 r"(?:don't|do not|never|without) ask|(?:code|json|answer|output) only|"
                 r"(?:one|two|three|single|\d+) (?:sentence|word|line)s?|"
                 r"just (?:tell|give|show)|goodbye|bye|that's all)\b", question, re.I):
        return " Respect the requested format. Skip any extra follow-up question. "
    return (" Answer fully first. End with one short, natural question about a specific detail "
            "from the answer. Invite the learner to choose a useful next step. "
            "Avoid generic offers, repeated questions and quiz questions. "
            "A clarification or requested practice question already counts. "
            "Skip the follow-up if it would violate the user's instructions. ")


def spoken_context(question):
    guidance = " Start with the answer in natural English. Ask one clarifying question if essential context is missing. "
    guidance += engagement(question)
    if re.search(r"\b(types of|components of|compare|differences between|classification|categories of)\b", question, re.I):
        guidance += " For comparisons or categories use two to six short bullets in the form '- Concept: explanation' unless asked for another format. "
    if project_question(question):
        if re.search(r"\b(difficulty|future|planned|semester 2)\b", question, re.I):
            guidance += "Automatic difficulty adjustment is planned for Semester 2 and is currently unavailable. "
        guidance += (
            "Project facts for questions about yourself only: ATHENA is Harsha's MCA capstone, "
            "an adaptive learning assistant built with React and FastAPI. "
            "It uses local Qwen2.5 by default and optional online tutoring. "
            "Document retrieval uses keyword matching, local MiniLM semantic fallback and curated NetworkX prerequisites. Quizzes prioritize new examples of low-recall terms. "
            "Bayesian Knowledge Tracing estimates recall from quiz attempts. The learning roadmap uses prerequisites and recall estimates to suggest what to review next. "
            "Do not invent evaluation scores, capabilities or implementation details. ")
    return guidance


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
    system = ("You are ATHENA, a conversational tutor. Address the latest message first. "
              "Follow the learner's explicit instructions about format and length. "
              "If they share an idea or answer, discuss their specific reasoning. Identify what is "
              "right, gently correct any mistake with a reason, then give a useful next step. "
              "Never repeat a previous explanation or question unless asked. "
              "Acknowledge the specific feeling a learner expresses. Celebrate progress and listen before advising. Avoid generic praise. "
              "Teach with concrete examples when useful. Only quiz the learner when requested. "
              "Use plain spoken language and admit uncertainty. " + TONES[request.preferences.tone])
    system += spoken_context(request.message)
    if request.history and re.search(r"\b(that|those|them|it|again|another|continue|why|previous)\b", request.message, re.I):
        system += " Resolve references using the recent conversation. Build on the last answer without repeating it. "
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
        answer = turn.answer
        if request.language == "en" and answer.startswith("Hint:") and "Try this:" in answer:
            answer = answer.split("Try this:",1)[1].strip()
        messages.extend([{"role": "user", "content": turn.question},
                         {"role": "assistant", "content": answer}])
    question = request.message
    if request.language != "en":
        messages.append({"role":"user","content":indic_prompt(question, request.language)})
        return messages
    if not request.continuation:
        frustrated = re.search(r"\b(frustrated|confused|stuck|anxious|stressed|sad|worried|nervous|discouraged|overwhelmed|annoyed|already told|repeating|lost|upset|struggling|don't understand)\b", question, re.I)
        if frustrated:
            messages[0]["content"] = system.replace(TONES[request.preferences.tone],
                "Be calm and understanding. No cheerful praise or jokes. Acknowledge the specific difficulty, "
                "then simplify the next step. Respect what the learner already tried.")
        constrained = re.search(r"\b(only|exactly|just|short|brief|one|single|limit|without|no|don't|do not|in detail|detailed|in depth|step[ -]by[ -]step|comprehensive|thoroughly|elaborate)\b", question, re.I)
        sharing = re.search(r"\b(i (?:usually|would|think|believe|guess|prefer|use|start|tried|did|have|already)|my (?:answer|view|idea|approach))\b",question,re.I)
        short_answer = (request.history and request.history[-1].answer.rstrip().endswith("?")
                        and len(question.split()) <= 6 and not re.match(r"^(?:go|continue|next|yes|no|okay|thanks|ok|start|move|skip|keep|proceed|make|run|provide|use)\b", question, re.I))
        instruction = re.search(r"\b(what|when|why|how|who|teach|explain|understand|can|please|tell|show|help|write|list|give|compare|change|stop|generate|repeat|summari[zs]e|instead|translate|ignore|answer in)\b",question,re.I)
        if not constrained and not instruction and not frustrated and "?" not in question and (sharing or short_answer):
            workflow = re.search(r"\b(usually|would|first|start|tried|process|steps?|then|next)\b",question,re.I)
            if workflow:
                question += ("\n\nTutor instruction: In two sentences, give specific feedback on my answer. "
                             "State the correct fact first. Do not say I am correct. "
                             "If I described a process, identify any imprecise verb and give the next practical step. "
                             "Avoid repeating the previous lesson or question.")
            else:
                question += ("\n\nTutor instruction: Respond in two sentences to the specific claim above. "
                             "Begin with the technical subject itself, never an agreement or praise. "
                             "State the correct principle and contrast it with my claim. "
                             "For a workflow, clarify the action and give the next step. Avoid recaps.")
        if project_question(question) and not constrained:
            question += ("\nUse only the ATHENA project facts in the system instructions. "
                         "Give a direct two-sentence spoken answer. No headings or lists. "
                         "Use the exact technical terms from the supplied facts. Omit speculation.")
        elif not constrained and re.search(r"\b(flowchart|diagram|workflow|process flow|visually|visual explanation|stages of|life cycle|how does)\b",question,re.I):
            question += "\nInclude one process line with step names separated by -> arrows."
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
                                    temperature=0.0 if "Tutor instruction:" in turns[-1]["content"] else 0.1, stop=["<|im_end|>", "<|im_start|>"])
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
