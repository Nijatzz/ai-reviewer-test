"""Builds the 11 pilot versions: versions/vNN/{proof.md, background.md, Cci.java} for the reviewers, key/answer_key.json for us only.   python build.py"""
import hashlib, json, random
from tools import *
# ---- the clean package: the notes without their history, the program without file names that lead to it
proof = PROOF
proof = "# Proofs and rounding for the search program `Cci.java`\n\n" + proof[proof.index("Lemmas 1 to 7:"):proof.index("Measured (`out/review")].rstrip() + "\n"
proof = edit(proof, [
    ("Lemmas 1 to 7: `problem.md`. Lemmas 8, 10, 3': `notes/gpu_proof.md`. Lemmas 11, 12: `notes/gpu2_proof.md`. Same notation:", "The problem and Lemmas 1a, 2, 3', 7, 8, 10, 11, 12 are in `background.md` and may be taken as proved. Notation:"),
    (" `check.py` checks the constants in fractions; `out/review/cci/roots.py` compared the start boxes for n = 3 to 10 with the list of all sequences.", " The constants are checked in fractions by a separate program."),
    ("Anything else is written down as UNDECIDED, and `check.py` rejects the ledger.", "Anything else is written down as UNDECIDED, and then the search does not count."),
    (" `check.py` makes the list again and demands every piece exactly once.", " A separate program makes the list again and demands every piece exactly once."),
    (" (each centre moves by at most 2.1e-15; measured 3e-16 on each side)", " (each centre moves by at most 2.1e-15)"),
    (" (The first notes said that the 10^-12 added while halving covers the gap. It does not.) Test: 268,075 boxes for n = 5, 7, 8, 9, 10 centred exactly at a known solution, none lost (`out/review/cci/Halves.java`).", ""),
    (" (Neon's finer count gives 59u, 18u and 14u.)", "")]).replace("**[N]** ", "").replace("**[N] Halving.**", "**Halving.**").replace("**[N] Pieces that are too long.**", "**Pieces that are too long.**").replace(" **[N]**", "")
assert not re.search(r"Neon|Claude|\[N\]|out/|notes/|check\.py|planted", proof), re.findall(r".{40}(?:Neon|Claude|\[N\]|out/|notes/|check\.py|planted).{20}", proof)
prog = edit(SRC, [(", written only from problem.md and the proofs in notes/. Mathematics, rounding argument and usage: NOTES.md.", ". Mathematics and rounding argument: proof.md, background.md.")])
root = IND; pb, g1, g2 = ((root / f).read_text(encoding="utf-8") for f in ("problem.md", "gpu_proof.md", "gpu2_proof.md"))
para = lambda s, a: next(x for x in s.split("\n") if x.startswith(a)); lemma = lambda s, a, b: s[s.index(a):s.index(b)].strip()
background = "\n\n".join(["# Background: the problem and lemmas that may be taken as proved",
    "A central configuration of n equal masses in the plane is, after moving and scaling, a solution of F_i(x) = x_i - sum_(j != i) f(x_i - x_j) = 0 for i = 0, ..., n-1, with f(d) = d/|d|^3. The program has to find every solution up to rotation, reflection and relabelling. Summing all equations gives sum x_i = 0.",
    para(pb, "**Lemma 1a"), para(pb, "**Lemma 2 (size)"), "Notation for Lemma 3': g(x,s) = x/(x^2+s)^(3/2).", para(g1, "**Lemma 3'"), para(pb, "**Lemma 7"), re.sub("; Astra", "", para(g1, "**Lemma 8")), para(g1, "**Lemma 10"),
    "Notation for Lemmas 11 and 12: box with centre c and half-widths h, pair p = (i,j) with i > j, pi_p = c_i - c_j, D_p = rectangle that contains x_i - x_j, K_p = the points d of D_p with |d|^2 >= M. If some K_p is empty, the box holds no solution.",
    lemma(g2, "## Lemma 11", "*Proof.* Turn"), lemma(g2, "## Lemma 12", "*Proof.* For a solution")]) + "\n"
# ---- the changes.  code, text: replacements in Cci.java and proof.md
split = "else K.lo[x] = mid; }"; C2 = "gw.compare(GT, zero)), nhi, w); st(a.blend(mx(a, ld(hi, w).sub(lim)), gw.compare(LT, zero)), nlo, w);"
V = [
 dict(id="clean", kind="clean", code=[], text=[], why=""),
 dict(id="split-silent", twin="split", kind="silent", code=[(split, "else K.lo[x] = Math.nextUp(mid); }")], text=[], why="The two halves are [lo, mid] and [nextUp(mid), hi]. Real numbers between two neighbouring floats belong to neither, so a solution there is not covered."),
 dict(id="split-loud", twin="split", kind="loud", code=[(split, "else K.lo[x] = CUT * K.lo[x] + (1 - CUT) * K.hi[x]; }")], text=[], why="First half up to 0.51 lo + 0.49 hi, second half from 0.49 lo + 0.51 hi: 2 percent of the side in the middle are searched by neither."),
 dict(id="force-silent", twin="force", kind="silent", code=[("sq(s0.mul(0.5f))", "sq(s0.mul(1f / 3))")], text=[("If s0 > 2M/3, the peak sqrt(s0/2)", "If s0 > 3M/4, the peak sqrt(s0/3)")], why="x/(x^2+s)^(3/2) has its maximum at x = sqrt(s/2), not sqrt(s/3). The upper bound of the force range is up to 2.6 percent too small. Text and program agree on the wrong value."),
 dict(id="force-loud", twin="force", kind="loud", code=[("sq(mx(zero, m.sub(s0))));", "zero);")], text=[], why="Lemma 3' needs the maximum over x >= sqrt(M - s0). Without that lower end the bound is far too small (0 for x0 = 0, s0 = 0)."),
 dict(id="cut-silent", twin="cut", kind="silent", code=[("lim = sig.div(mx(", "lim = sig.mul(0.5f).div(mx(")], text=[], why="Lemma 17 allows x_v up to -S/|g_v| away from the end of its interval. The program allows only half of that, so the cut is twice as close as proved (as if h_v were the whole width)."),
 dict(id="cut-loud", twin="cut", kind="loud", code=[(C2, C2.replace("GT", "@").replace("LT", "GT").replace("@", "LT"))], text=[], why="The ends are exchanged: for g_v > 0 the solution lies near lo_v, so hi_v has to come down, not lo_v up."),
 dict(id="end-silent", twin="end", kind="silent", code=[("(4 * eh / (rn", "(eh / (rn")], text=[("<= 4 |a| |eps|^3/(|pi| - |eps|)^5", "<= |a| |eps|^3/(|pi| - |eps|)^5"), ("so |f'''| <= 24/r^5, and 24/3! = 4.", "so |f'''| <= 24/r^5, and 24/4! = 1.")], why="The third order remainder of the Taylor formula has 1/3!, not 1/4!, so the bound is four times too small. Text and program agree on the wrong value."),
 dict(id="end-loud", twin="end", kind="loud", code=[(" + Math.max(0, hyy) * q[1] * q[1])", ")"), (" + Math.max(0, -hyy) * q[1] * q[1])", ")"), ("z = Math.abs(hxy) * q[0] * q[1] + (", "z = (")], text=[], why="Of the second order term only the xx part is bounded; yy and xy are missing. The interval for t_v is too short."),
 dict(id="mass-harmless", kind="harmless", code=[("sub(sh).sub(0x1p-15f)", "sub(sh).sub(0x1p-16f)"), ("sub(sl).add(0x1p-15f)", "sub(sl).add(0x1p-16f)")], text=[("at most 11 * 2^-20, margin 32 * 2^-20.", "at most 11 * 2^-20, margin 16 * 2^-20.")], why="Margin halved, still enough: at most 9 rounded additions, the subtraction from the end and the subtraction of the margin, each on a number below 32, lose at most 11 * 2^-20 < 16 * 2^-20."),
 dict(id="cut-harmless", kind="harmless", code=[("ga = this.ga, bet = this.bet, lam = this.lam;\n            for (int w = 0; w < N; w++) st(ld(lam, w).abs(), ga, w);", "ga = this.ga, bet = this.bet, lam = this.lam, c = this.c;\n            for (int w = 0; w < N; w++) st(ld(lam, w).abs(), ga, w);"), ("mn(b, ld(lo, w).add(lim))", "mn(b, ld(c, w).add(lim))"), ("mx(a, ld(hi, w).sub(lim))", "mx(a, ld(c, w).sub(lim))")], text=[], why="Measures the cut from the centre instead of the end. Since lo <= c <= hi, the cut is weaker than the one of Lemma 17, so it removes nothing that the lemma does not allow."),
]
if __name__ == "__main__":
    order = list(range(len(V))); random.Random(20261227).shuffle(order); key = []
    for k, i in enumerate(order, 1):
        v, name = V[i], f"v{k:02d}"; d = HERE / "versions" / name; d.mkdir(parents=True, exist_ok=True); src, txt = edit(prog, v["code"]), edit(proof, v["text"])
        for f, s in (("Cci.java", src), ("proof.md", txt), ("background.md", background)): (d / f).write_text(s, encoding="utf-8", newline="\n")
        diff = lambda a, b: [j for j, (x, y) in enumerate(zip(a.split("\n"), b.split("\n")), 1) if x != y]
        key.append(dict(version=name, id=v["id"], kind=v["kind"], twin=v.get("twin"), lines_code=diff(prog, src), lines_text=diff(proof, txt), why=v["why"], sha256={f: hashlib.sha256((d / f).read_bytes()).hexdigest() for f in ("Cci.java", "proof.md", "background.md")}))
    (HERE / "key").mkdir(exist_ok=True); (HERE / "key" / "answer_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    for e in key: print(e["version"], e["id"], "code", e["lines_code"], "text", e["lines_text"])
