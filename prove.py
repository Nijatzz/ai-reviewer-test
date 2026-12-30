"""Failing cases: every mistake must fail in its own test, the clean copy and the harmless changes must pass all four.   python prove.py [seconds]"""
import json, sys; from concurrent.futures import ThreadPoolExecutor; from tools import *
sec = sys.argv[1] if len(sys.argv) > 1 else "15"; key = json.loads((HERE / "key" / "answer_key.json").read_text()); src = lambda e: (HERE / "versions" / e["version"] / "Cci.java").read_text(encoding="utf-8")
def cls(e): return HERE / "work" / "cls" / e["version"]
def make(e): build(src(e), cls(e), IND / "Attack.java", HERE / "Witness.java")
def one(j):
    e, t = j; p = java(cls(e), "Witness", t, sec); return e, t, p.returncode, (p.stdout.strip() or "CRASH " + p.stderr.strip()).splitlines()[-1]
with ThreadPoolExecutor(6) as ex:
    list(ex.map(make, key)); jobs = [(e, t) for e in key for t in ([e["twin"]] if e["twin"] else ["split", "force", "cut", "end"])]; bad = 0; log = []
    for e, t, rc, s in ex.map(one, jobs): ok = (rc, s[:5]) == ((1, "FAILS") if e["twin"] else (0, "holds")); bad += not ok; log.append(f"{'ok ' if ok else '!! '} {e['version']} {e['id']:14s} {t:6s} {s}")
print("\n".join(x[:900] for x in log)); (HERE / "key" / "failing_cases.txt").write_text("\n".join(log) + "\n", encoding="utf-8"); print("all as expected" if not bad else f"{bad} NOT as expected"); sys.exit(bad > 0)
