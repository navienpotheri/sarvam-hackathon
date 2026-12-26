"""Runs the unchanged case 1-6 scripts on a Claude model. It translates their Sarvam requests on the way out and the replies on
the way back, so prompts, tools, turn limits and measures stay the same. Results go to runs/<model>/pilot/runs/.
Usage: python compare_old.py <haiku|sonnet> <script.py> [the script's own arguments]"""
import io, json, pathlib, sys, urllib.request

import compare as C  # reads argv[1] for the model

script = pathlib.Path(__file__).resolve().parent / sys.argv[2]
fake = C.R.ROOT / "pilot" / "runs" / C.NAME / "pilot" / script.name
(fake.parent / "runs").mkdir(parents=True, exist_ok=True)

real_open, real_read = urllib.request.urlopen, pathlib.Path.read_text
env = C.R.ROOT / ".env"
pathlib.Path.read_text = lambda self, *a, **k: real_read(env if self.name == ".env" else self, *a, **k)
CACHE = {}  # assistant turn -> its raw Claude blocks, so thinking is sent back unchanged


def turn_key(m):
    calls = m.get("tool_calls") or []
    return calls[0]["id"] if calls else "text:" + (m.get("content") or "")


def open_url(req, *args, **kwargs):
    if "api.sarvam.ai" not in getattr(req, "full_url", ""):
        return real_open(req, *args, **kwargs)
    body = json.loads(req.data)
    msgs = body["messages"]
    saved = [CACHE.get(turn_key(m)) or ([{"type": "text", "text": m["content"]}] if m.get("content") else [])
             for m in msgs if m["role"] == "assistant"]
    C.BLOCKS[id(msgs)] = saved
    res = C.chat(msgs, body.get("tools"))
    blocks = C.BLOCKS.pop(id(msgs))[-1]
    message = res["choices"][0]["message"]
    if blocks:
        CACHE[turn_key(message)] = blocks
    res["choices"][0]["finish_reason"] = "tool_calls" if message["tool_calls"] else "stop"
    res["usage"] = {"prompt_tokens": 0, "completion_tokens": 0}
    return io.BytesIO(json.dumps(res).encode())


urllib.request.urlopen = open_url
sys.argv = [str(fake)] + sys.argv[3:]
try:
    exec(compile(real_read(script, encoding="utf-8"), str(script), "exec"), {"__name__": "__main__", "__file__": str(fake)})
finally:
    print("CLAUDE:", C.ID, C.tokens, "refusals:", len(C.refusals), "approx USD", round(C.cost(), 4))
