# Can AI reviewers find mistakes in a computer-assisted proof? A small test

By Nijat Ahmadov, independent researcher. The text is in [`note/note.pdf`](note/note.pdf) (draft).

We took a computer-assisted proof, put one mistake at a time into it, and asked Claude Opus 5.6 and Gemini 4 Neon to review it by reading alone.

| | Claude | Gemini |
|---|---|---|
| First round, 8 mistakes, 2 reviews each: right place named | 16 of 16 | 16 of 16 |
| Second round, 4 harder mistakes, 2 reviews each: right place named | 6 of 8 | 8 of 8 |
| False alarms, 5 versions without a mistake, 2 reviews each | 0 of 10 | 0 of 10 |

GPT-6.2 Astra judged all 46 reasons to be right and rejected 12 of 12 wrong explanations that we had mixed in.

## Limits

- The test is small: 12 mistakes in one proof. The mistakes were too easy to show what such reviewers miss, so we stopped after the second round.
- **No person has judged the reasons or checked the mathematics in detail.** That the mistakes are real rests on the test programs and on the AI systems.
- It does not compare the two models. The only mistake that was missed was in the set because Gemini had found it earlier.
- The answer keys are in this repository. Models trained on it can no longer be tested fairly with these versions.

## Who did what

Claude Opus made the versions, the test programs and the scripts, wrote the 12 wrong explanations and drafted the texts. It was also one of the two reviewers, which is a conflict of interest. The proof and its programs were made with GPT Astra, Gemini Neon and Claude Opus. Nijat Ahmadov chose the question and agreed to the mistakes and the rules before the reviews started.

## Files

| | |
|---|---|
| `PLAN.md` | the rules fixed before each round, and what was changed later |
| `versions/v01` to `v17` | what the reviewers got: `proof.md`, `background.md`, `Cci.java` |
| `instructions.md` | the task given to the reviewers |
| `reviews/` | all 68 answers, with times and token counts |
| `key/` | answer keys, failing cases, results of the searches, and three working pages (`*.html`) that were written for Nijat Ahmadov to explain the mistakes and list the reviewers' reasons |
| `judging/` | rules, wrong explanations, script and verdicts of the judging by Astra |
| `material/` | the original proof files and programs, from [equal-mass-central-configurations](https://github.com/Nijatzz/equal-mass-central-configurations) |

## Repeat it

Needed: Python 3.12 (standard library only) and JDK 17, on Windows. Other systems were not tried.

| command | what it does |
|---|---|
| `python score.py` | counts from the saved reviews which ones name the right place |
| `python build.py`, `python build_hard.py` | make the 17 versions and the answer keys again |
| `python prove.py`, then `python searches.py` | first round: failing cases, then complete searches for 5, 6 and 7 bodies |
| `python prove_hard.py` | the same for the second round |
| `python review.py claude 2 2` | runs reviews. Finished ones are skipped, so move `reviews/` away first. Needs the Claude Code or, for `gemini`, the Antigravity command line and uses your quota |

The scripts were changed only in their file paths for this repository.

License: MIT.
