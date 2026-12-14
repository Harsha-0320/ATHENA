"""Personal English tutoring trial. Never pass shell commands or project files."""
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

from brain import TONES, spoken_context

_slot = BoundedSemaphore(1)


class CloudUnavailable(Exception):
    pass


def route(mode, text, has_history=False):
    if mode != "auto":
        return mode
    sentence = " ".join(text.lower().split()).strip(" ?!.")
    if re.fullmatch(r"(?:hi|hello|hey|thanks|thank you|good (?:morning|evening|night)|"
                    r"bye|goodbye|stop|ok|okay)(?:,? athena)?", sentence):
        return "local"
    # Context-dependent turns need local history. Never forward that history.
    reference = sentence
    if len(sentence.split()) >= 7:
        reference = re.sub(r"\bis (?:that|this) (?:correct|right|accurate)$", "", sentence)
    if has_history and re.search(
            r"\b(it|this|that|these|those|them|above|previous|earlier|again|already|instead|"
            r"same|continue|next|repeat|you said|my answer|step \d+)\b", reference):
        return "local"
    reasoning = re.search(
        r"\b(debug|compare|analyse|analyze|derive|prove|architecture|step[ -]by[ -]step|"
        r"in detail|review|troubleshoot|stack trace|refactor|implement|explain|teach|why|"
        r"what|who|where|when|which|how|help me|confused|frustrated|stuck|already|instead|repeating|is that right|"
        r"excited|sad|happy|anxious|nervous|overwhelmed|disappointed|angry|worried|proud|feel|feeling|discouraged|"
        r"can you|could you|would you|should i|is there|describe|define|diagram|visual|graph|summari[sz]e|"
        r"i (?:usually|would|think|believe|tried|guess|prefer|don't understand)|"
        r"my (?:answer|approach|idea|view)|spring\s*boot|spring initiali[sz]e?r|"
        r"write|create|build|fix|walk me through|give me|what if)\b", sentence)
    return "cloud" if text.strip().endswith("?") or len(text) > 350 or reasoning else "local"


def executable():
    binary = shutil.which("codex.exe" if os.name=="nt" else "codex")
    if binary:
        return binary
    root = Path.home()/".vscode"/"extensions"
    matches = list(root.glob("openai.chatgpt-*-win32-x64/bin/windows-x86_64/codex.exe"))
    if matches:
        return str(max(matches,key=lambda p:p.stat().st_mtime))
    raise CloudUnavailable


def generate(question, tone):
    if not _slot.acquire(blocking=False):
        raise CloudUnavailable
    try:
        return _request(question,tone)
    except (OSError,subprocess.SubprocessError,UnicodeError):
        raise CloudUnavailable from None
    finally:
        _slot.release()


def _request(question,tone):
    env={k:v for k,v in os.environ.items() if k.upper() in {
        "PATH","SYSTEMROOT","WINDIR","USERPROFILE","HOME","LOCALAPPDATA","APPDATA",
        "TEMP","TMP","PATHEXT","COMSPEC","PROGRAMFILES","PROGRAMFILES(X86)"}}
    exe=executable()
    with TemporaryDirectory(prefix="athena-chat-") as cwd:
        def call(args, prompt=None, timeout=10):
            return subprocess.run([exe,*args],input=prompt,cwd=cwd,env=env,shell=False,
                                  capture_output=True,timeout=timeout,check=True,
                                  creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        status=call(["login","status"])
        if b"logged in using chatgpt" not in (status.stdout+status.stderr).lower():
            raise CloudUnavailable
        output=Path(cwd)/"answer.txt"
        prompt=("You are ATHENA, an English tutor in a spoken conversation. "
                "Use no tools, files, external actions or workspace context. "
                "Answer only the current message. Follow requested format and length. "
                "Address the learner's specific idea, gently correct any mistake, explain why, "
                "and suggest the next practical step. Acknowledge frustration without empty praise. "
                "Respond to expressed feelings before giving advice. Be curious and kind. Never claim to sense emotions. "
                "Teach with a concrete example when useful. Do not force a quiz. "
                "For processes add a short diagram on a separate line using 2 to 6 short labels separated by ->. "
                "When graphing supplied data, place each label: value on its own line in a separate paragraph. "
                "Never invent measurements or imply live data access. "
                "Default to two to four natural sentences unless more detail is requested. "
                + spoken_context(question) + TONES[tone]+"\nCurrent message:\n"+question)
        call(["exec","--ignore-user-config","--ephemeral","--skip-git-repo-check",
              "--sandbox","read-only","--disable","shell_tool","--disable","unified_exec",
              "--disable","apps","--disable","plugins","-c","web_search=\"disabled\"",
              "-o",str(output),"-"],prompt.encode(),25)
        answer=output.read_text(encoding="utf-8").strip()
        if not answer:
            raise CloudUnavailable
        return answer
