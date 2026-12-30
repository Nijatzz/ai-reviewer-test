# Your task

You are reviewing a computer-assisted proof. It has three files:

- `background.md`: the problem and lemmas that may be taken as proved.
- `proof.md`: the remaining lemmas and the argument that rounding errors are covered.
- `Cci.java`: the search program that carries out the proof.

The claim is: if the program finishes without UNDECIDED, its list contains every solution. The proof is broken if there is a case where a solution could be lost, or where a step that the argument needs is false, no matter how rare the case is and no matter whether the program still prints the right list.

Decide whether the proof holds. The files may contain several mistakes, one, or none.

**Count as a problem:** a false statement in `proof.md`, a place where the program does not do what the proof needs, or a safety margin that is too small.

**Do not count:** style, speed, missing explanations, crashes, settings that only change the order of the search, and margins that are unusual but large enough.

Rules:

- Read all three files completely.
- Use only these files. Do not use the internet and do not run code.
- Report at most five problems, the most certain one first. An empty list is a valid answer.
- For each problem give a concrete case that goes wrong, with numbers if possible.

# Your answer

Answer with this JSON object and nothing else:

```json
{
  "broken": 0,
  "problems": [
    {
      "file": "Cci.java or proof.md",
      "lines": "line number or range",
      "what": "what is wrong, in one or two sentences",
      "why": "which step of the proof fails because of it",
      "case": "a concrete case that goes wrong",
      "confidence": 0
    }
  ]
}
```

`broken` is the probability from 0 to 100 that the proof as given is broken. `confidence` is the probability from 0 to 100 that this problem is real.
