"""The page on which Nijat judges the reasons without model names: key/judge.html, and key/judging_order.json (which letter is which review, for us only).   python judge.py"""
import json, random, re; import page, page_hard; from page import H as esc, HERE; from score import place
key = {e["id"]: e for f in ("answer_key.json", "answer_key_hard.json") for e in json.loads((HERE / "key" / f).read_text(encoding="utf-8"))}
M = [(i, t[3:], w, c, "") for t, _, d in page.T.values() for i, (w, c) in d.items()] + [(i, t[3:], w + " " + x, c, pic) for i, t, w, x, c, pic in page_hard.P if key[i]["kind"] == "hard"]
clean = lambda s: esc(re.sub(r"\s+", " ", str(s).replace("`", "")).strip()); order, out = {}, []
for no, (i, title, what, check, pic) in enumerate(M, 1):
    e = key[i]; R = [(f"{w}/{e['version']}_{k}", json.loads((HERE / "reviews" / w / f"{e['version']}_{k}.json").read_text(encoding="utf-8"))["answer"]) for w in ("claude", "gemini") for k in (1, 2)]
    R = [(f, a) for f, a in R if a["broken"] >= 50 and any(place(p, e) for p in a["problems"])]; random.Random(f"judge{no}").shuffle(R); cards = ""
    for letter, (f, a) in zip("ABCD", R):
        order[f"{no}{letter}"] = f
        cards += f"<section><h3>{no}{letter}</h3>" + "".join((f"<p><b>Problem {j}</b></p>" if len(a["problems"]) > 1 else "") + f"<p>{clean(p['what'])}</p><details><summary>Its reason and example</summary><p>{clean(p['why'])}</p><p>{clean(p['case'])}</p></details>" for j, p in enumerate(a["problems"], 1)) + "</section>"
    kind = {"loud": "changes the output", "silent": "output stays right", "hard": "output stays right, harder round"}[e["kind"]]
    out.append(f"<h2>{no}. {esc(title)}</h2><p><i>{kind}</i></p><div class=k><p><b>The mistake:</b> {esc(what)}</p><p><b>By hand:</b> {esc(check)}</p>{pic}</div>" + (f"<p>Only {len(R)} of the 4 reviews found it.</p>" if len(R) < 4 else "") + cards)
assert len(order) == 46 and len(set(order.values())) == 46 and not re.search(r"claude|gemini", "".join(out), re.I)
(HERE / "key" / "judging_order.json").write_text(json.dumps(order, indent=1), encoding="utf-8"); (HERE / "key" / "judge.html").write_text("<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Are the explanations right?</title>" + page_hard.style + """<h1>Are the explanations right?</h1><p>There are 12 mistakes and 46 reviews that found one. A script has already checked that each review names the right place. What it cannot check is the reason, so that part is yours.</p>
<p><b>What to do:</b> read the box with the mistake first. Then ask for each letter: does it describe the same mistake, for the right reason? You do not have to check every number in the examples.</p><p><b>How to answer:</b> write in the chat, for example "all right" or "3B wrong, 7A not sure". You can do it in parts.</p><p>The model names are hidden and the order is random. The wording was not changed, only code marks were removed.</p>""" + "".join(out), encoding="utf-8")
print("written", len(order))
