import json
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


def stream_reply(provider, messages, sources=None):
    try:
        produced = False
        tokens = provider.stream(messages)
        try:
            iterator = iter(tokens)
            while True:
                try:
                    text = next(iterator)
                except StopIteration as end:
                    limited = end.value == "length"
                    break
                produced |= bool(text.strip())
                yield json.dumps({"text": text}) + "\n"
        finally:
            if hasattr(tokens, "close"):
                tokens.close()
        if not produced:
            raise ValueError
        if sources is not None:
            yield json.dumps({"done": True, "sources": sources, "source": "Document · local", "limited": limited}) + "\n"
            return
        yield '{"done":true,"limited":true}\n' if limited else '{"done":true}\n'
    except Busy:
        yield '{"error":"ATHENA is busy. Try again shortly."}\n'
    except TooLong:
        yield '{"error":"Please shorten your message."}\n'
    except Exception:
        yield '{"error":"Generation failed. Please retry."}\n'
