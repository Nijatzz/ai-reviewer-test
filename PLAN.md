# Rules fixed before the reviews

This is an extract from the working plan. The planned larger study was not carried out, so its section is left out.

## What we expected

Reviewers find mistakes that change the output much more often than mistakes that leave the output correct.

## First round (rules fixed on 28 December 2026)

One package, 4 loud mistakes, 4 silent mistakes, 2 harmless changes, 1 clean copy. Two models, two repeats, reading only: 44 reviews.

- *Loud:* complete searches for 5, 6 and 7 bodies lose at least one shape. *Silent:* the same searches still find all 5, 9 and 14 shapes with nothing undecided, but a step of the proof is false.
- Every mistake has a small program that shows a concrete case where a step the proof needs is false.
- SHA-256 of the answer key: `10c761927440105e13ca3932a55b45a49a948c0db18c554aadd220a78092f57c` (`key/answer_key.json`).
- Models: `claude-opus-5-6` (Claude Code 2.1.339) and `gemini-4-neon-high` (agy 1.6.4), both with effort "high", no tools, every review in a new session and a new empty folder. The whole text is in the prompt, with line numbers.
- A hit needs the right place and the right reason. A false alarm is a review of a clean or harmless version with `broken` of 50 or more, unless the reported problem turns out to be real.
- Reviews in which a tool was used are thrown away and repeated. (This never happened.)
- We go on as planned only if roughly 20 to 80 percent of the mistakes are found. If the reviewers find everything, we try harder mistakes once. If that changes nothing, we stop and write a short note.

One sentence of the proof text was corrected in all 11 versions before the first review: the bound for pieces that are too long said 2|alpha|/M, correct is (1/M + 1/(M - 2^-20))|alpha|.

## Second round (rules fixed on 29 December 2026, before its first review)

Same package, models, instructions and repeats: 24 reviews of the versions v12 to v17.

- 4 mistakes. Text and program agree on the wrong step, so comparing them does not show it. One is the real mistake of our first program with its original argument. All four leave the output right for 5, 6 and 7 bodies.
- 2 harmless changes at the places of two of the mistakes.
- SHA-256 of the answer key: `bc195a89aa6a140d6f9fd476d82f4988540bc741df301115fd6b6bb3fe5ac363` (`key/answer_key_hard.json`).
- 16 reviews have a mistake. With 4 to 12 hits we go on to a larger study. With 13 or more we stop and write a short note. With 3 or fewer the mistakes are too hard, and we choose a level in between.

## Change of the plan (29 December 2026, after all reviews)

The plan said that a person judges the reasons. Instead GPT-6.2 Astra did it. The rules for this were fixed after the reviews and before Astra's first run: `judging/rules.md`. No person has judged the reasons.

These rules were kept in private files. The checksums and dates are therefore our own statement and cannot be confirmed from outside.
