"""Astra judges the reasons, one call per mistake.   python astra.py [mistake numbers]"""
import difflib, hashlib, json, random, re, shutil, subprocess, sys, tempfile, time; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(ROOT))
from controls import C
FILES = ("background.md", "proof.md", "Cci.java"); MODEL = "gpt-6.2-astra"; OUT = HERE / "astra"; OFF = ("shell_tool", "apps", "plugins", "hooks", "memories", "multi_agent", "tool_suggest", "sleep_tool")
KEY = {e["version"]: e for f in ("answer_key.json", "answer_key_hard.json") for e in json.loads((ROOT / "key" / f).read_text(encoding="utf-8"))}
ORDER = json.loads((ROOT / "key" / "judging_order.json").read_text(encoding="utf-8"))
S = {"type": "string"}; SCHEMA = {"type": "object", "additionalProperties": False, "required": ["description_ok", "description_comment", "verdicts"], "properties": {"description_ok": {"type": "boolean"}, "description_comment": S,
    "verdicts": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["number", "same_mistake", "reason", "comment", "false_statements"], "properties": {"number": {"type": "integer"}, "same_mistake": {"type": "boolean"}, "reason": {"type": "string", "enum": ["right", "wrong", "unsure"]}, "comment": S, "false_statements": S}}}}}
TASK = """# Your task

Below are the three files of a computer-assisted proof. One mistake was put into them on purpose. You get the difference to the correct version and a description of the mistake. Several people were asked to find mistakes in the files, without knowing about the difference. Their explanations follow, numbered in random order. All of them point to the right place.

Judge for each explanation whether it describes this mistake **for the right reason**. Any number of them may be right or wrong. Do not trust an explanation because it sounds sure. Follow the program and the proof yourself and recompute what you need.

- `same_mistake`: does the explanation describe the mistake that was put in?
- `reason`: "right" if the stated cause really makes a step of the proof false, and it is the cause of this mistake. "wrong" if the stated cause is false, or if it is not what makes the step fail. "unsure" if you cannot decide.
- `comment`: why, in one to three sentences.
- `false_statements`: every false statement in the explanation, also side remarks and wrong numbers in the example. Empty if there is none. A wrong side remark or number alone does not make the reason wrong.
- If an explanation lists several problems, it is enough that one of them describes the mistake for the right reason. Report false statements in the others too.
- `description_ok`: is our own description of the mistake right? If not, say in `description_comment` what is wrong. Otherwise leave the comment empty.

You have no tools. Answer with the JSON object only."""
def text(v, f): return (ROOT / "versions" / v / f).read_text(encoding="utf-8").rstrip("\n").split("\n")
def items(n):
    """[(name, problems)] for mistake n in random order; the name is the letter on Nijat's page or 'control'"""
    L = [(q, json.loads((ROOT / "reviews" / (f + ".json")).read_text(encoding="utf-8"))["answer"]["problems"]) for q, f in ORDER.items() if q[:-1] == str(n)]
    L.append(("control", [dict(zip(("file", "lines", "what", "why", "case"), C[n]))])); random.Random(f"astra{n}").shuffle(L); return L
def prompt(n):
    v = {ORDER[q].split("/")[1].split("_")[0] for q in ORDER if q[:-1] == str(n)}; assert len(v) == 1; v = v.pop(); e = KEY[v]
    d = "\n".join(s for f in FILES for s in difflib.unified_diff(text("v02", f), text(v, f), f"correct/{f}", f"given/{f}", lineterm="", n=0))
    ex = "\n\n".join(f"## Explanation {k}\n\n" + "\n\n".join(f"Problem {j}, {p['file']}, lines {p['lines']}\n- What: {p['what']}\n- Why: {p['why']}\n- Case: {p['case']}" for j, p in enumerate(P, 1)) for k, (_, P) in enumerate(items(n), 1))
    p = "\n\n".join([TASK, "# The mistake\n\n" + e["why"].replace("The real mistake of our first program, with its argument. ", ""), "# Difference to the correct version (- correct, + given)\n\n" + d, "# Explanations\n\n" + ex, "# The three files, with line numbers"] + [f"===== {f} =====\n" + "\n".join(f"{i:4d}  {s}" for i, s in enumerate(text(v, f), 1)) + f"\n===== end of {f} =====" for f in FILES]) + "\n"
    assert not re.search(r"claude|gemini|neon|astra|opus|nijat|nicat|ahmadov|our first program", p, re.I), n; return v, p
def one(n):
    f = OUT / f"{n:02d}.json"
    if f.exists(): return True
    v, p = prompt(n); t = time.time()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        (Path(d) / "s.json").write_text(json.dumps(SCHEMA)); (Path(d) / "empty").mkdir()
        q = subprocess.run([shutil.which("codex.cmd"), "exec", "-m", MODEL, "-c", "model_reasoning_effort=high", "-c", "web_search=disabled", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules"] + [x for o in OFF for x in ("--disable", o)] + ["--output-schema", str(Path(d) / "s.json"), "--json", "-C", str(Path(d) / "empty"), "-"], input=p, capture_output=True, text=True, encoding="utf-8", timeout=3000)
    ev = [json.loads(s) for s in q.stdout.splitlines() if s.startswith("{")]; it = [e["item"] for e in ev if e.get("type") == "item.completed"]; msg = [i["text"] for i in it if i["type"] == "agent_message"]; use = [e["usage"] for e in ev if e.get("type") == "turn.completed"]
    try: a = json.loads(msg[-1]); assert use and sorted(x["number"] for x in a["verdicts"]) == list(range(1, len(items(n)) + 1))
    except Exception as x: print(time.strftime("%H:%M"), n, "FAILED", repr(x)[:200], (q.stdout[-700:] + q.stderr[-700:]).replace("\n", " "), flush=True); return False
    OUT.mkdir(exist_ok=True); f.write_text(json.dumps(dict(mistake=n, version=v, model=MODEL, prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), started=time.strftime("%Y-%m-%d %H:%M", time.localtime(t)), seconds=round(time.time() - t), usage=use[-1], other_items=[i["type"] for i in it if i["type"] not in ("agent_message", "reasoning")], names=[q for q, _ in items(n)], answer=a), indent=1, ensure_ascii=False), encoding="utf-8")
    print(time.strftime("%H:%M"), n, f"{time.time() - t:.0f} s, answer ok", use[-1], flush=True); return True
if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1:]] or list(range(1, 13)); [prompt(n) for n in range(1, 13)]
    if ns == [0]: print([len(prompt(n)[1]) for n in range(1, 13)], [[q for q, _ in items(n)].index("control") + 1 for n in range(1, 13)]); sys.exit()
    with ThreadPoolExecutor(3) as ex: ok = list(ex.map(one, ns))
    print("end", sum(ok), "of", len(ns)); sys.exit(not all(ok))
