# Project 4 barrier option first edition

- [x] 1. Capture the assigned brief and literature | ctx: docs/evidence.md | owner: fina4150 | gate: python3 scripts/check.py project4-sources
      2026-11-15T17:42:47Z exit 0 in 0s [b8ca692b] — Assigned Project 4 terms, required methods and primary references present
- [x] 2. Price the three specified schedules under both dynamics | needs: 1 | ctx: pricing.py,docs/research.md | owner: fina4150 | gate: python -m unittest discover -s tests -v && python3 scripts/check.py project4-model
      2026-11-15T17:53:15Z exit 0 in 0s [88a06f93] — Ran 6 tests in 0.235s / OK
- [x] 3. Verify the Project 4 preview and package | needs: 2 | ctx: scripts/preview.template.html,deliverables,docs/project-plan.md | owner: fina4150 | gate: python3 scripts/check.py project4-package
      2026-11-15T17:56:25Z exit 0 in 0s [89c9b491] — ℹ todo 0 / ℹ duration_ms 67.845917 / Project 4 preview, eight editable slides, matching code ZIP and rehearsal MP4 verified
