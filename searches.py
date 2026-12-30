"""Complete searches for 5, 6 and 7 bodies with every version (after prove.py, which compiles them): loud must lose shapes, all others must give 5, 9, 14.   python searches.py"""
import json, sys; from concurrent.futures import ThreadPoolExecutor; from tools import *
key = json.loads((HERE / "key" / "answer_key.json").read_text()); right = [5, 9, 14]
def one(j): e, n = j; return search(HERE / "work" / "cls" / e["version"], n)
with ThreadPoolExecutor(6) as ex: jobs = [(e, n) for n in (7, 6, 5) for e in key]; res = {(e["version"], n): r for (e, n), r in zip(jobs, ex.map(one, jobs))}
log, bad = [], 0; base = {n: res[next(e["version"] for e in key if e["kind"] == "clean"), n][0] for n in (5, 6, 7)}
for e in key:
    r = [res[e["version"], n] for n in (5, 6, 7)]; same = all(x[0] == base[n] and x[3] == 0 for x, n in zip(r, (5, 6, 7))); ok = same == (e["kind"] != "loud"); bad += not ok
    log.append(f"{'ok ' if ok else '!! '} {e['version']} {e['id']:14s} shapes {[len(x[0]) if x[0] is not None else x[1] for x in r]} cubes {[x[1] for x in r]} boxes {[x[2] if len(x) > 2 else None for x in r]} undecided {[x[3] if len(x) > 3 else None for x in r]}")
bad += [len(base[n]) for n in (5, 6, 7)] != right; print("\n".join(log)); print("all as expected" if not bad else f"{bad} NOT as expected"); (HERE / "key" / "searches.txt").write_text("\n".join(log) + "\n", encoding="utf-8"); sys.exit(bad > 0)
