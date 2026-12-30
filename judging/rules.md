# Judging by Astra (fixed on 29 December 2026 before the first run)

Nijat asked for this on 29 December, after all reviews were done: Astra judges the reasons "for now". The plan had said that Nijat judges them. So this is a change after the results were known, and the note has to say so.

- Judge: `gpt-6.2-astra`, effort "high", through the Codex command line, a new session for each mistake, no tools, no internet, no memories.
- It sees the three files of the version, the difference to the unchanged version, a description of the mistake, and the explanations in random order. It does not see which model wrote which one, or that these were AI reviews of a study.
- Each of the 12 sets also contains one control: an explanation that names the right place with a wrong reason (`controls.py`, written by Claude). The judge is not told about controls.
- A review counts as a hit if one of its problems describes the planted mistake for the right reason. False side remarks and wrong numbers in an example are recorded, but do not change this.
- "Unsure" does not count as right.
- If more than 1 of the 12 controls is accepted, the verdicts are not used.
- One run. Every verdict that is not "right", and every accepted control, is checked by hand and reported to Nijat. No verdict is changed.
- Nijat can overrule Astra at any time.
