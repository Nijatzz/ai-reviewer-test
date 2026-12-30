"""Shared by all scripts of the study: edit, compile and run copies of Cci.java (4 at a time, lowest priority)."""
import math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; IND = HERE / "material"; SRC = (IND / "Cci.java").read_text(encoding="utf-8"); PROOF = (IND / "cci_proof.md").read_text(encoding="utf-8")
ADD = ["--add-modules", "jdk.incubator.vector"]; EXP = ["--add-exports", "java.base/jdk.internal.vm.annotation=ALL-UNNAMED"]; IDLE = 0x40
def edit(text, pairs):
    for a, b in pairs:
        assert text.count(a) == 1, f"found {text.count(a)} times: {a[:90]}"
        text = text.replace(a, b)
    return text
def build(src, d, *more):
    d = Path(d); d.mkdir(parents=True, exist_ok=True); (d / "Cci.java").write_text(src, encoding="utf-8")
    p = subprocess.run(["javac", "-nowarn", "-cp", str(d), "-d", str(d), *ADD, *EXP, str(d / "Cci.java"), *map(str, more)], capture_output=True, text=True); assert p.returncode == 0, p.stdout + p.stderr
def java(d, *a, timeout=900):
    return subprocess.run(["java", "-XX:+UseSerialGC", *ADD, f"-Xbootclasspath/a:{d}", *map(str, a)], capture_output=True, text=True, creationflags=IDLE, timeout=timeout)
def search(d, n):
    """complete search: (shapes as sorted values of sum 1/r, solution cubes, boxes, undecided)"""
    f = Path(d) / f"n{n}.ledger"; f.unlink(missing_ok=True); p = java(d, "Cci", "run", n, "threads=1", f"file={f}")
    if p.returncode: return None, p.stdout[-300:] + p.stderr[-300:]
    val, cubes, boxes, und = set(), 0, 0, 0
    for s in f.read_text().splitlines()[1:]:
        und += "UNDECIDED" in s; head, *sol = s[:-2].split(" UNDECIDED")[0].split("|"); boxes += int(head.split()[3])
        for q in sol:
            x = list(map(float, q.split())); x.insert(1, 0.0); cubes += 1
            val.add(round(sum(1 / math.hypot(x[2*i] - x[2*j], x[2*i+1] - x[2*j+1]) for i in range(n) for j in range(i)), 6))
    return sorted(val), cubes, boxes, und
