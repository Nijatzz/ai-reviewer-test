"""First, mechanical scoring: does a review of a version with a mistake name the changed place (within 5 lines)? Whether the reason is right is judged by a person.   python score.py"""
import json, re; from collections import defaultdict; from pathlib import Path
HERE = Path(__file__).resolve().parent; NEAR = 5
def spans(s):
    """line numbers in a text like '12-15, 40' as pairs"""
    return [(int(a), int(b or a)) for a, b in re.findall(r"(\d+)(?:\s*(?:-|–|to)\s*(\d+))?", str(s))]
def place(p, e):
    t = lambda name, ls: name.lower() in str(p.get("file", "")).lower() and any(a - NEAR <= x <= b + NEAR for a, b in spans(p.get("lines", "")) for x in ls)
    return t("cci", e["lines_code"]) or t("proof", e["lines_text"])
if __name__ == "__main__":
    assert spans("12-15, 40") == [(12, 15), (40, 40)] and spans("L7–9") == [(7, 9)] and spans("") == []
    assert place({"file": "Cci.java", "lines": "100-104"}, {"lines_code": [109], "lines_text": []}) and not place({"file": "proof.md", "lines": "109"}, {"lines_code": [109], "lines_text": []})
    key = {e["version"]: e for f in ("answer_key.json", "answer_key_hard.json") for e in json.loads((HERE / "key" / f).read_text(encoding="utf-8"))}; tab = defaultdict(list)
    for f in sorted((HERE / "reviews").glob("*/*.json")):
        r = json.loads(f.read_text(encoding="utf-8")); e = key[r["version"]]; a = r["answer"]
        if a is None or r["tools"]: print("NOT USABLE", f.parent.name, f.name, r["tools"]); continue
        hit = [i for i, p in enumerate(a["problems"], 1) if place(p, e)]; tab[r["who"], e["kind"]].append((bool(hit), a["broken"], len(a["problems"])))
        print(f"{r['who']:7s} {r['version']}_{r['repeat']} {e['id']:14s} broken {a['broken']:3} problems {len(a['problems'])} place named by no. {hit}")
    print()
    for (w, k), x in sorted(tab.items()): print(f"{w:7s} {k:9s} reviews {len(x):2d}  place named {sum(h for h, *_ in x):2d}  broken >= 50: {sum(b >= 50 for _, b, _ in x):2d}  mean broken {sum(b for _, b, _ in x) / len(x):.0f}")
