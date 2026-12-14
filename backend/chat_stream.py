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


def guarded(tokens):
    """Hold only candidate list lines until they can be checked before narration."""
    seen = set()
    pending = ""
    passthrough = fenced = False
    iterator = iter(tokens)
    while True:
        try:
            block = next(iterator)
            done = False
        except StopIteration as end:
            block, done, reason = "", True, end.value
        for part in (block.splitlines(True) if not done else [block]):
            pending += part
            complete = done or part.endswith("\n")
            if not complete and not passthrough:
                if len(pending) < 2048 and re.match(r"^\s*(?:$|[\d*#•+\x60~-])", pending):
                    continue
                passthrough = True
            if complete and not passthrough:
                if pending.lstrip().startswith(("\x60\x60\x60", "~~~")):
                    fenced = not fenced
                item = re.match(r"^\s*[*#]*\s*(?:\d+[.)]|[-*•+])\s*(.*)", pending)
                if item and not fenced:
                    key = " ".join(re.findall(r"\w+", item[1].casefold()))
                    if len(key) >= 32:
                        if key in seen:
                            return "repeat"
                        seen.add(key)
            if pending:
                yield pending
            pending = ""
            passthrough = not complete
        if done:
            return reason


def stream_reply(provider, messages, sources=None):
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
            yield json.dumps(dict(done=True, repeated=True, sources=sources, source="Document · local" if sources else ("Local" if sources is None else "General knowledge · local"))) + "\n"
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
