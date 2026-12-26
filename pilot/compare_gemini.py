"""Runs the same cases on a Gemini model through Google's OpenAI-compatible endpoint. Every request the case files send to
Sarvam is redirected, so prompts, tools, turn limits and checks stay the same. Results go to runs/gemini/pilot/runs/.
Usage: python compare_gemini.py <cases module> agents <case> <run>
       python compare_gemini.py <cases module> model <case> [trials]
       python compare_gemini.py <old script.py> [its own arguments]        (cases 1 to 6)"""
import importlib, io, json, pathlib, sys, urllib.request, urllib.error

ID, PRICE_IN, PRICE_OUT = "gemini-3.8-flash", 0.75, 3.75  # USD per million, until 2026-12-31
URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
real_read, real_open = pathlib.Path.read_text, urllib.request.urlopen
KEY = next(l.split("=", 1)[1].strip() for l in real_read(ROOT / ".env", encoding="utf-8-sig").splitlines() if l.startswith("GEMINI_API_KEY="))
tokens = {"input": 0, "output": 0, "calls": 0}


def cost():
    return (tokens["input"] * PRICE_IN + tokens["output"] * PRICE_OUT) / 1e6


def open_url(req, *args, **kwargs):
    if "api.sarvam.ai" not in getattr(req, "full_url", ""):
        return real_open(req, *args, **kwargs)
    body = json.loads(req.data)
    body["model"] = ID
    new = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    try:
        with real_open(new, timeout=600) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read()
        print("GEMINI HTTP", e.code, detail.decode(errors="replace")[:500], file=sys.stderr, flush=True)
        raise urllib.error.HTTPError(URL, e.code, e.reason, e.headers, io.BytesIO(detail))
    u = res.get("usage", {})
    prompt = u.get("prompt_tokens", 0)
    out = max(u.get("total_tokens", 0) - prompt, u.get("completion_tokens", 0))  # thinking is billed as output
    tokens["input"] += prompt
    tokens["output"] += out
    tokens["calls"] += 1
    res["usage"] = {"prompt_tokens": prompt, "completion_tokens": out}
    return io.BytesIO(json.dumps(res).encode())


urllib.request.urlopen = open_url
try:
    target = sys.argv[1]
    if target.endswith(".py"):  # cases 1 to 6: stand-alone scripts that write next to themselves
        env = ROOT / ".env"
        pathlib.Path.read_text = lambda self, *a, **k: real_read(env if self.name == ".env" else self, *a, **k)
        fake = ROOT / "pilot" / "runs" / "gemini" / "pilot" / target
        (fake.parent / "runs").mkdir(parents=True, exist_ok=True)
        script = HERE / target
        sys.argv = [str(fake)] + sys.argv[2:]
        exec(compile(real_read(script, encoding="utf-8"), str(script), "exec"), {"__name__": "__main__", "__file__": str(fake)})
    else:
        import cases7to10 as R
        mode, no = sys.argv[2], sys.argv[3]
        R.CASES.update(importlib.import_module(target).CASES)
        R.cost = cost
        R.ROOT = ROOT / "pilot" / "runs" / "gemini"
        if mode == "model":
            R.run_model(no, int(sys.argv[4]) if len(sys.argv) > 4 else 20)
        else:
            R.run_agents(no, sys.argv[4] if len(sys.argv) > 4 else "1")
finally:
    print("GEMINI:", ID, tokens, "approx USD", round(cost(), 4))
