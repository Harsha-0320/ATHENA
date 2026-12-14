import json
import re
from fastapi.responses import StreamingResponse
from brain import Busy, TooLong


class ChatStream(StreamingResponse):
    """Release the model even when the client leaves between tokens."""
    def __init__(self, events):
        self.events = events
        super().__init__(events, media_type="application/x-ndjson")

    async def __call__(self, scope, receive, send):
        try:
            await super().__call__(scope, receive, send)
        finally:
            self.events.close()


def line_key(line):
    # Ignore numbering and page labels, but keep numbers/operators inside the answer.
    body = re.sub(r"^\s*(?:[*#]+\s*)?(?:(?:\d+[.)]|[-*•+])\s*)?", "", line)
    body = re.sub(r"^\s*\[?page\s+\d+\]?\s*[:.\-–—]?\s*", "", body, flags=re.I)
    return " ".join(body.replace("**", "").casefold().split())


def guarded(tokens):
    """Stream new lines immediately. Hold a possible duplicate only while it matches."""
    seen = set()
    line = ""
    sent = 0
    fenced = False
    iterator = iter(tokens)
    while True:
        try:
            block = next(iterator)
            done = False
        except StopIteration as end:
            block, done, reason = "", True, end.value
        for part in (block.splitlines(True) if not done else [""]):
            line += part
            complete = done or part.endswith(("\n", "\r"))
            marker = line.lstrip().startswith(("\x60\x60\x60", "~~~"))
            if not fenced and not marker:
                key = line_key(line)
                if complete:
                    if len(key) >= 32:
                        if key in seen:
                            return "repeat"
                        seen.add(key)
                elif not sent:
                    # The label itself can arrive one token at a time.
                    prefix = line.lstrip(" \t[*#-+•").casefold()
                    label = not prefix or prefix[0].isdigit() or "page".startswith(prefix.strip())
                    if len(line) < 2048 and ((label and len(prefix) < 6) or
                            any(old.startswith(key.rstrip("*")) for old in seen)):
                        continue
            if len(line) > sent:
                yield line[sent:]
                sent = len(line)
            if complete:
                if marker:
                    fenced = not fenced
                line, sent = "", 0
        if done:
            return reason


def stream_reply(provider, messages, sources=None, lesson=None):
    try:
        produced = False
        tokens = provider.stream(messages)
        try:
            iterator = guarded(tokens)
            while True:
                try:
                    text = next(iterator)
                except StopIteration as end:
                    repeated = end.value == "repeat"
                    limited = end.value == "length"
                    break
                produced |= bool(text.strip())
                yield json.dumps({"text": text}) + "\n"
        finally:
            if hasattr(tokens, "close"):
                tokens.close()
        if not produced:
            raise ValueError
        if repeated:
            yield json.dumps(dict(done=True, repeated=True, lesson=lesson, sources=sources, source="Document · local" if sources else ("Local" if sources is None else "General knowledge · local"))) + "\n"
            return
        if lesson:
            yield json.dumps(dict(done=True, limited=limited, lesson=lesson, source="Local")) + "\n"
            return
        if sources is not None:
            yield json.dumps({"done": True, "sources": sources, "source": "Document · local" if sources else "General knowledge · local", "limited": limited}) + "\n"
            return
        yield '{"done":true,"limited":true}\n' if limited else '{"done":true}\n'
    except Busy:
        yield '{"error":"ATHENA is busy. Try again shortly."}\n'
    except TooLong:
        yield '{"error":"Please shorten your message."}\n'
    except Exception:
        yield '{"error":"Generation failed. Please retry."}\n'
