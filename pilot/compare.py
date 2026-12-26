"""Runs the same cases, prompts, tools and checks on a Claude model, for comparison with Sarvam.
It swaps only the model call used by the shared runner in cases7to10.py. Results go to runs/<model>/pilot/runs/.
Usage: python compare.py <haiku|sonnet> <cases module> agents <case> <run>
       python compare.py <haiku|sonnet> <cases module> model <case> [trials]"""
import importlib, json, random, sys, time, urllib.request, urllib.error
import cases7to10 as R

MODELS = {"haiku": ("claude-haiku-5-5", 0.10, 0.50), "sonnet": ("claude-sonnet-5-6", 2.0, 10.0)}  # USD per million in, out
NAME = sys.argv[1]
ID, PRICE_IN, PRICE_OUT = MODELS[NAME]
KEY = next(l.split("=", 1)[1].strip() for l in (R.ROOT / ".env").read_text(encoding="utf-8-sig").splitlines() if l.startswith("ANTHROPIC_API_KEY="))
BLOCKS = {}  # conversation -> the raw content blocks of each of its assistant turns, so thinking is sent back unchanged
tokens = {"input": 0, "cache_write": 0, "cache_read": 0, "output": 0}
refusals = []


def cost():
    return ((tokens["input"] + 1.25 * tokens["cache_write"] + 0.1 * tokens["cache_read"]) * PRICE_IN + tokens["output"] * PRICE_OUT) / 1e6


def convert(msgs):
    system, out, turn = "", [], 0
    saved = BLOCKS.get(id(msgs), [])

    def add(role, blocks):
        if out and out[-1]["role"] == role:
            out[-1]["content"] += blocks
        else:
            out.append({"role": role, "content": list(blocks)})

    for m in msgs:
        if m["role"] == "system":
            system = m["content"]
        elif m["role"] == "user":
            add("user", [{"type": "text", "text": m["content"]}])
        elif m["role"] == "tool":
            add("user", [{"type": "tool_result", "tool_use_id": m["tool_call_id"], "content": m["content"]}])
        else:
            if saved[turn]:
                add("assistant", saved[turn])
            turn += 1
    return system, out


def chat(msgs, tools=None):
    system, messages = convert(msgs)
    body = {"model": ID, "messages": messages, "max_tokens": 16000, "thinking": {"type": "adaptive", "display": "summarized"},
            "cache_control": {"type": "ephemeral"}}
    if system:
        body["system"] = system
    if tools:
        body["tools"] = [{"name": t["function"]["name"], "description": t["function"]["description"], "input_schema": t["function"]["parameters"]} for t in tools]
    data = json.dumps(body).encode()
    for attempt in range(12):
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data,
                                     {"Content-Type": "application/json", "x-api-key": KEY, "anthropic-version": "2023-06-01"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                res = json.load(r)
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ConnectionError) as e:
            code = getattr(e, "code", None)
            if (code is not None and code not in (429, 500, 502, 503, 504, 529)) or attempt == 11:
                detail = e.read().decode()[:400] if code else str(e)
                raise SystemExit(f"API error {code}: {detail}")
            time.sleep(8 * (attempt + 1) + random.random() * 5)
    u = res.get("usage", {})
    tokens["input"] += u.get("input_tokens", 0)
    tokens["cache_write"] += u.get("cache_creation_input_tokens", 0) or 0
    tokens["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
    tokens["output"] += u.get("output_tokens", 0)
    blocks = res.get("content", [])
    if res.get("stop_reason") == "refusal":
        refusals.append(res.get("stop_details"))
        blocks = []
    BLOCKS.setdefault(id(msgs), []).append(blocks)
    return {"choices": [{"message": {
        "content": "".join(b["text"] for b in blocks if b["type"] == "text"),
        "reasoning_content": "\n".join(b.get("thinking", "") for b in blocks if b["type"] == "thinking"),
        "tool_calls": [{"id": b["id"], "type": "function", "function": {"name": b["name"], "arguments": json.dumps(b["input"])}}
                       for b in blocks if b["type"] == "tool_use"]}}]}


if __name__ == "__main__":
    module, mode, no = sys.argv[2], sys.argv[3], sys.argv[4]
    R.CASES.update(importlib.import_module(module).CASES)
    R.chat, R.cost = chat, cost
    R.ROOT = R.ROOT / "pilot" / "runs" / NAME
    try:
        if mode == "model":
            R.run_model(no, int(sys.argv[5]) if len(sys.argv) > 5 else 20)
        else:
            R.run_agents(no, sys.argv[5] if len(sys.argv) > 5 else "1")
    finally:
        print("CLAUDE:", ID, tokens, "refusals:", len(refusals), "approx USD", round(cost(), 4))
