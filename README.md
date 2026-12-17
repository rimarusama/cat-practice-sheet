# CAT Practice Sheet

Timed CAT-pattern sectionals for **VARC, DILR and QA**: 40 minutes each, +3 / −1 for MCQs, no negative marking for TITA, and a full review with worked solutions after you submit.

**Live site:** https://rimarusama.github.io/cat-practice-sheet/

## How it works

- **Full-length papers:** VARC 24 (4 RC passages + 8 VA), DILR 22 (from complete sets), QA 22.
- **Difficulty:** pick Easy, Medium, Hard or All levels. Every question is tagged.
- **Rotation:** each paper is drawn fresh — questions you haven't seen, or saw longest ago, come first. RC passages and DILR sets always stay together.
- **QA quick drill:** one question at a time with no time limit — the answer and full working show the moment you answer, with a running score, streak and seconds taken per question. Uses the chosen level and the same rotation.
- **Retry:** redo the same paper, or start a new one.
- Progress and history are saved only in the visitor's own browser.

## Question bank

| Section | Questions |
|---|---|
| VARC | 24 (hand-written) |
| DILR | 456 (99 sets) |
| QA | 604 |

All questions are original, written in the CAT pattern — not copied from any coaching institute or IIM paper.

- Hand-written questions live in `index.html` (`BANK`).
- Generated QA and DILR questions live in `bank.js`, built by `tools/gen.py` (28 QA question types; seating, ranking, matching, Venn and table-DI sets). Every answer is computed in code, and every puzzle is brute-force checked to have exactly one solution. Regenerate with `python3 tools/gen.py` (fixed seed, so question ids stay stable).
