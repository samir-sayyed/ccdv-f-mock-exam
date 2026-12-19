# CCDV-F mock exams

Two original 70-question forms for Claude Certified Developer, Foundations, on exam guide v1.1 (7 December 2026). Download the folder and open `index.html` in a browser. There is nothing to install.

This is independent practice material. Anthropic has not reviewed or endorsed it.

- `questions/<form><part>.py`: the questions. Edit these, not `index.html`.
- `python3 build.py`: checks domain counts, skill coverage, key positions, option lengths and sources, then writes `index.html`.
- `node test.js`: checks scoring, the selection limit, saved state and the clock.

Product facts were checked against the official documentation on 2026-12-18. Difficulty is not calibrated against the real exam. No recalled or leaked exam content is used, and none should be added.
