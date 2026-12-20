# CCDV-F mock exams

Five original 70-question forms (350 questions) for Claude Certified Developer, Foundations, on exam guide v1.1 (7 December 2026). Download the folder and open `index.html` in a browser. There is nothing to install.

This is independent practice material. Anthropic has not reviewed or endorsed it.

- `questions/<form><part>.py`: the questions. Edit these, not `index.html`.
- `python3 build.py`: checks domain counts, skill coverage, key positions, option lengths, wording that gives away the answer, and sources, then writes `index.html`.
- `node test.js`: checks scoring, the selection limit, saved state, the clock and pausing.

Product facts were checked against the official documentation on 2026-12-18 and 2026-12-19. Difficulty is not calibrated against the real exam. No recalled or leaked exam content is used, and none should be added.
