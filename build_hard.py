"""The second, harder round: versions v12 to v17 and key/answer_key_hard.json.  The first 11 versions and their key are not touched.   python build_hard.py"""
import hashlib, json, random
from build import *
CLIP = prog[prog.index("        /** cuts the slanted box {c + Q t"):prog.index("        /** how far the slanted box reaches")]
line = lambda s, a: next(x for x in s.split("\n") if a in x)
SV = "val.sub(sum).sub(mag.mul(E)).sub(1e-6f).intoArray(Sv, 0)"; TEST = ("if (K.Sv[l] > 0) {", "if (K.Sv[l] > 1e-6f) {"); C6 = "is covered by the constant 10^-6 in S"
MOVED = [("S > 0 discards the box.", "S > 10^-6 discards the box."), ("the missing 16|alpha| " + C6 + ".", "the missing 16|alpha| is covered by the 10^-6 of the test."), ("for 45 pairs this " + C6 + ".", "for 45 pairs this is covered by the 10^-6 of the test."),
         (" - E*mag - 10^-6 with mag", " - E*mag with mag")]
CUTS = proof[proof.index(" If the sign of g_v is doubtful"):proof.index("\n\n**End (doubles")]; DISC = "Disc: four operations on numbers below 16 lose at most 2^-19, margin 2^-17 under the root; then 2^-22, margin 2^-18;"
Q = "FloatVector qx = R2.sub(ay2).add(0x1p-17f), qy = R2.sub(ax2).add(0x1p-17f);"; GAP = line(prog, "if (gap) {") + "\n"
HALVE = line(proof, "* **Halving.**"); COMMON = "The largest remainder of all pieces of a pair is used for each of them."
# at: pieces of text that mark the lines where the mistake sits (code, proof text)
H = [
 dict(id="halving-real", kind="hard", test="halve", code=[("if (!clip(c, T, Q, lo, hi)) continue next; int z", "int z"), (CLIP, "")],
  text=[(line(proof, "* `clip`: a solution lies") + "\n", ""), (HALVE, "* **Halving.** The direction with the largest T_k is halved. The new centres are c - Q_k T' and c + Q_k T', where T' is half of T_k, enlarged by 10^-12."),
        ("A new centre moves t by less than 2.1e-15; a step has 19 of them (margin 1e-12 in `step`), `clip` at most 361 (7.6e-13, margin 1e-12 at its start). Every bound in `clip` is wrong by less than 5e-15, 1e-14 is added, then 1e-12 after the division by |Q_jk| >= 0.05.", "A new centre moves t by less than 2.1e-15; a step has 19 of them, a halving has one. Every step and every halving adds 1e-12 to every T, so both are covered.")],
  at=(["T[far] *= 0.5"], ["* **Halving.**", "Every step and every halving"]),
  why="The real mistake of our first program, with its argument. The centres move by the enlarged T', so the two halves only touch at t_k = 0. Rounding of the two new centres can open a gap there (about 3e-16), and nothing covers it before Lemma 18 is used."),
 dict(id="constant-moved", kind="hard", test="tiny", code=[(SV, SV.replace(".sub(1e-6f)", "")), TEST], text=MOVED + [(CUTS, " If the sign of g_v is doubtful, the divisor is 10^-20 and the cut is so long that it has no effect.")],
  at=(["lim = sig.div(", "FloatVector sig =", SV.replace(".sub(1e-6f)", ""), TEST[1]], ["**Cuts.**", "**Sums.**"]),
  why="The constant 10^-6 was moved from S to the test. For the test that is the same, but the cut needs it too: with S = -10^-28 and divisor 10^-20 the cut is about 10^-6 long, not without effect. Lemma 12 is claimed for all multipliers, so also for tiny ones."),
 dict(id="gap-nodes", kind="hard", test="nodes", code=[(GAP, ""), ("; boolean gap = cross.anyTrue();", ";"), ("NODES = 49", "NODES = 41")],
  text=[(COMMON, COMMON + " So an edge needs only its two ends and the inner nodes of its pieces."), ("The ends of every edge part are nodes, and on an edge part -beta.d is largest at an end.", "The ends of every edge are nodes, and on an edge -beta.d is largest at an end.")],
  at=(["brk(0, a1, YY); brk(5, b1, YY)", "end(o, ver, 0, Y, cA", "cnt[p] = (o - p * W4) / 4"], ["* **Common nodes can be left out.**", "**Arcs.** On r^2 = M"]),
  why="If an edge crosses the circle, the two middle break points are different points (-g and g), so they are not common to two pieces. Their node values are missing, and the maximum of the pair function can lie exactly there."),
 dict(id="root-margin", kind="hard", test="disc", code=[(Q, "FloatVector qx = R2.sub(ay2), qy = R2.sub(ax2);")], text=[(DISC, "Disc: two squares and a difference of numbers below 16 lose at most 3 * 2^-21, the root and the sum after it 2^-22; margin 2^-18 = 8 * 2^-21;")],
  at=(["qx = R2.sub(ay2)"], ["**First stage.** Disc"]),
  why="The error e = 3 * 2^-21 is made under the root. Near zero the root turns it into up to sqrt(e) = 1.2e-3, far more than the margin 2^-18 = 3.8e-6 after the root."),
 dict(id="constant-harmless", kind="harmless", test=None, code=[(SV, SV.replace(".sub(1e-6f)", "")), TEST, ("FloatVector.fromArray(S, Sv, 0).neg(), zero", "FloatVector.fromArray(S, Sv, 0).neg().add(1e-6f), zero")],
  text=MOVED + [(CUTS, " The numerator is 10^-6 - S instead of -S. If the sign of g_v is doubtful, the divisor is 10^-20. A box with a solution has S <= 0 up to what the 10^-6 covers, so the cut is at least 10^13 long and has no effect. If S > 10^-6, the box holds no solution and any cut is right.")],
  at=(["FloatVector sig ="], ["**Cuts.**"]), why="Same move of the constant, but the cut adds it again (numerator 10^-6 - S). Everything is as before."),
 dict(id="disc-harmless", kind="harmless", test=None, code=[(Q, Q.replace("0x1p-17f", "0x1p-19f"))], text=[(DISC, DISC.replace("margin 2^-17 under", "margin 2^-19 under"))], at=(["qx = R2.sub(ay2)"], ["**First stage.** Disc"]),
  why="Margin four times smaller and equal to the bound: four operations, each on a number below 16, lose at most 4 * 2^-21 = 2^-19. Exactly enough."),
]
if __name__ == "__main__":
    clean = HERE / "versions" / "v02"; assert all((clean / f).read_text(encoding="utf-8") == s for f, s in (("Cci.java", prog), ("proof.md", proof), ("background.md", background))), "the clean copy has changed"
    order = list(range(len(H))); random.Random(20261229).shuffle(order); key = []
    for k, i in enumerate(order, 12):
        v, name = H[i], f"v{k}"; d = HERE / "versions" / name; d.mkdir(parents=True, exist_ok=True); src, txt = edit(prog, v["code"]), edit(proof, v["text"])
        for f, s in (("Cci.java", src), ("proof.md", txt), ("background.md", background)): (d / f).write_text(s, encoding="utf-8", newline="\n")
        def at(s, marks):
            r = []
            for m in marks: x = [j for j, l in enumerate(s.split("\n"), 1) if m in l]; assert len(x) == 1, (m, x); r += x
            return sorted(set(r))
        key.append(dict(version=name, id=v["id"], kind=v["kind"], twin=None, test=v["test"], lines_code=at(src, v["at"][0]), lines_text=at(txt, v["at"][1]), why=v["why"], sha256={f: hashlib.sha256((d / f).read_bytes()).hexdigest() for f in ("Cci.java", "proof.md", "background.md")}))
    (HERE / "key" / "answer_key_hard.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    for e in key: print(e["version"], e["id"], "code", e["lines_code"], "text", e["lines_text"])
