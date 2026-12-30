"""Failing cases and searches of the second round. Every hard mistake must fail in its own test; the clean copy and the harmless changes must pass all eight tests; all must find 5, 9 and 14 shapes.   python prove_hard.py [seconds]"""
import json, sys; from concurrent.futures import ThreadPoolExecutor; from tools import *
sec = sys.argv[1] if len(sys.argv) > 1 else "15"; load = lambda f: json.loads((HERE / "key" / f).read_text(encoding="utf-8")); clean = next(e for e in load("answer_key.json") if e["kind"] == "clean"); key = [clean] + load("answer_key_hard.json")
NEW, OLD = ["halve", "tiny", "nodes", "disc"], ["split", "force", "cut", "end"]; cls = lambda e: HERE / "work" / "cls" / ("hard_" + e["version"])
def make(e):
    d = cls(e); d.mkdir(parents=True, exist_ok=True); src = (HERE / "versions" / e["version"] / "Cci.java").read_text(encoding="utf-8"); atk = (IND / "Attack.java").read_text(encoding="utf-8")
    if "boolean clip(" not in src: atk = edit(atk, [("boolean ok = f.clip(c, T, Q, lo, hi);", "boolean ok = true;")])      # this version has no clip
    (d / "Attack.java").write_text(atk, encoding="utf-8"); build(src, d, d / "Attack.java", HERE / "Witness.java", HERE / "WitnessHard.java")
def one(j): e, t = j; p = java(cls(e), "WitnessHard" if t in NEW else "Witness", t, sec); return p.returncode, (p.stdout.strip() or "CRASH " + p.stderr.strip()).splitlines()[-1]
def run(j): e, n = j; return search(cls(e), n)
if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(make, key)); jobs = [(e, t) for e in key for t in NEW + OLD]; bad, log = 0, []
        for (e, t), (rc, s) in zip(jobs, ex.map(one, jobs)): ok = (rc, s[:5]) == ((1, "FAILS") if t == e.get("test") else (0, "holds")); bad += not ok; log.append(f"{'ok ' if ok else '!! '} {e['version']} {e['id']:17s} {t:6s} {s}")
        (HERE / "key" / "failing_cases_hard.txt").write_text("\n".join(log) + "\n", encoding="utf-8"); print("\n".join(x[:700] for x in log), flush=True); jobs = [(e, n) for n in (7, 6, 5) for e in key]; res = {(e["version"], n): r for (e, n), r in zip(jobs, ex.map(run, jobs))}
    log = []
    for e in key:
        r = [res[e["version"], n] for n in (5, 6, 7)]; ok = all(x[0] is not None and x[0] == res[clean["version"], n][0] and x[3] == 0 and len(x[0]) == k for x, n, k in zip(r, (5, 6, 7), (5, 9, 14))); bad += not ok
        log.append(f"{'ok ' if ok else '!! '} {e['version']} {e['id']:17s} shapes {[len(x[0]) if x[0] is not None else x[1] for x in r]} cubes {[x[1] for x in r]} boxes {[x[2] if len(x) > 2 else None for x in r]} undecided {[x[3] if len(x) > 3 else None for x in r]}")
    (HERE / "key" / "searches_hard.txt").write_text("\n".join(log) + "\n", encoding="utf-8"); print("\n".join(log)); print("all as expected" if not bad else f"{bad} NOT as expected"); sys.exit(bad > 0)
