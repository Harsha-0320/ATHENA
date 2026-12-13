"""Personal English tutoring trial. Never pass shell commands or project files."""
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

from brain import TONES

_slot = BoundedSemaphore(1)


class CloudUnavailable(Exception):
    pass


def route(mode, text):
    if mode != "auto":
        return mode
    complex_request = re.search(
        r"\b(debug|compare|analyse|analyze|derive|prove|architecture|step[ -]by[ -]step|"
        r"in detail|review|troubleshoot|stack trace|refactor|implement)\b", text, re.I)
    programming = re.search(
        r"\b(java|spring\s*boot|jdbc|python|javascript|typescript|react|sql|fastapi|"
        r"algorithm|recursion|api|programming|code|data structures?)\b", text, re.I)
    lesson = re.search(r"\b(explain|teach|build|create|write|how|why|example|fix)\b", text, re.I)
    if len(text) > 350 or complex_request or (programming and lesson):
        return "cloud"
    return "local"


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
        prompt=("Act as ATHENA's English tutor. Answer only the question below. "
                "Use no tools, files, external actions or workspace context. "
                "Use a worked example for lessons and explain the reasoning. "
                "Be concise unless asked for details. "+TONES[tone]+"\nQuestion:\n"+question)
        call(["exec","--ignore-user-config","--ephemeral","--skip-git-repo-check",
              "--sandbox","read-only","--disable","shell_tool","--disable","unified_exec",
              "--disable","apps","--disable","plugins","-c","web_search=\"disabled\"",
              "-o",str(output),"-"],prompt.encode(),90)
        answer=output.read_text(encoding="utf-8").strip()
        if not answer:
            raise CloudUnavailable
        return answer
