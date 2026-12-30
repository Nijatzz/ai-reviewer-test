"""Runs the reviews: every version, every model, in random order. A review is one fresh session in a new empty folder, without tools.
Finished reviews are kept, so the script can be started again after a stop.   python review.py claude|gemini [repeats] [parallel] [only this version]"""
import hashlib, json, random, re, subprocess, sys, tempfile, threading, time; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
HERE = Path(__file__).resolve().parent; FILES = ("background.md", "proof.md", "Cci.java"); LIMIT = 45 * 60
DENY = json.dumps({"permissions": {"allow": [], "deny": [f"{x}(*)" for x in ("command", "read_file", "write_file", "mcp", "read_url", "search_web")]}})
MODEL = {"claude": "claude-opus-5-6", "gemini": "gemini-4-neon-high"}
CMD = {"claude": ["claude", "-p", "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--model", MODEL["claude"], "--effort", "high", "--output-format", "json"],
       "gemini": ["agy", "--new-project", "--model", MODEL["gemini"], "--settings", DENY, "--disable-slash-commands", "--input-format", "stream-json", "--output-format", "stream-json", "-p", ""]}
def prompt(v):
    num = lambda f: "\n".join(f"{i:4d}  {s}" for i, s in enumerate((HERE / "versions" / v / f).read_text(encoding="utf-8").rstrip("\n").split("\n"), 1))
    return "\n\n".join([(HERE / "instructions.md").read_text(encoding="utf-8").rstrip(), "The three files follow in full, with line numbers. You have no tools."] + [f"===== {f} =====\n{num(f)}\n===== end of {f} =====" for f in FILES]) + "\n"
def parse(text):
    """the JSON object of the answer, or None"""
    try: r = json.loads(text[text.index("{"):text.rindex("}") + 1], strict=False); return r if 0 <= r["broken"] <= 100 and isinstance(r["problems"], list) else None
    except (ValueError, KeyError, TypeError): return None
def read(who, out):
    """(answer text, usage, tools that were called, model) from the output of the command"""
    if who == "claude": r = json.loads(out); return (None if r["is_error"] else r["result"]), r["usage"], ["?"] * (r["num_turns"] - 1), list(r["modelUsage"])
    ev = [json.loads(s) for s in out.splitlines() if s.startswith("{")]; r = next(e["result"] for e in ev if e["event"] == "result")
    steps = {e["step_update"]["step_index"]: e["step_update"]["step_type"] for e in ev if e["event"] == "step_update"}
    return (r["response"] if r["status"] == "SUCCESS" else None), r["usage"], [s for s in steps.values() if s not in ("user_input", "agent_response")], [e["init"]["model"] for e in ev if e["event"] == "init"]
def left():
    """Gemini quota left in percent: (week, five hours)"""
    o = subprocess.run(["agy", "usage"], capture_output=True, text=True, encoding="utf-8", timeout=120).stdout
    return tuple(int(re.search(rf"Gemini Models\s+{w} Limit Remaining\s+(\d+)%", o)[1]) for w in ("Weekly", "Five Hour"))
def wait_for_room():
    """waits until the five-hour limit has room for another review; ends the run when half of the week is used up"""
    with gate:
        while not stop:
            w, h = left()
            if w < 50: stop.append("week"); print(time.strftime("%H:%M"), f"only {w} percent of the week left, no new reviews are started", flush=True)
            elif h >= 30: return
            else: print(time.strftime("%H:%M"), f"{h} percent of the five hours left, waiting", flush=True); time.sleep(600)
def one(job):
    who, v, k = job; f = HERE / "reviews" / who / f"{v}_{k}.json"
    if f.exists() or stop: return
    if who == "gemini": wait_for_room()
    if stop: return
    p = prompt(v); inp = p if who == "claude" else json.dumps({"event": "user", "message": {"role": "user", "content": p}}) + "\n"; t = time.time()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: q = subprocess.run(CMD[who], input=inp, capture_output=True, text=True, encoding="utf-8", cwd=d, timeout=LIMIT)
        text, use, tools, model = read(who, q.stdout)
        if not text: raise RuntimeError((q.stdout[-600:] + q.stderr[-300:]).replace("\n", " "))
    except Exception as e: stop.append(job); print(time.strftime("%H:%M"), who, v, k, "FAILED, no new reviews are started:", repr(e)[:700], flush=True); return
    r = parse(text); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(version=v, repeat=k, who=who, model=model, prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), started=time.strftime("%Y-%m-%d %H:%M", time.localtime(t)), seconds=round(time.time() - t), usage=use, tools=tools, answer=r, text=text), indent=1, ensure_ascii=False), encoding="utf-8")
    print(time.strftime("%H:%M"), who, v, k, f"{time.time() - t:.0f} s", "answer ok" if r else "ANSWER NOT READABLE", "TOOLS " + str(tools) if tools else "", "tokens out", use["output_tokens"], flush=True)   # no verdict here, so that nobody sees results early
stop, gate = [], threading.Lock()
if __name__ == "__main__":
    assert parse('x ```json\n{"broken": 7, "problems": []}\n```') == {"broken": 7, "problems": []} and parse("no") is None and parse('{"broken": 700, "problems": []}') is None
    who, rep, par = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2, int(sys.argv[3]) if len(sys.argv) > 3 else 2
    vs = [d.name for d in sorted((HERE / "versions").iterdir())] if len(sys.argv) < 5 else [sys.argv[4]]; jobs = []
    for k in range(1, rep + 1): random.Random(f"{who}{k}").shuffle(vs); jobs += [(who, v, k) for v in vs]
    with ThreadPoolExecutor(par) as ex: list(ex.map(one, jobs))
    print("end", who, sum((HERE / "reviews" / who / f"{v}_{k}.json").exists() for _, v, k in jobs), "of", len(jobs), flush=True); sys.exit(bool(stop))
