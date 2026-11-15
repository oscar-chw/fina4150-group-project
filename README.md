# Pricing an arithmetic Asian call

FINA4150 Group 6 · First edition for team review

We priced one synthetic fixed-strike average-price call under risk-neutral GBM using plain Monte Carlo, a geometric control variate, and a two-moment lognormal approximation. In the base scenario (12 monthly fixings; spot and strike 100; one year; r=4%, q=1%, volatility 25%), the estimate with the geometric control is **6.7503 currency units per unit of underlying**. Its approximate 95% sampling interval is **[6.7477, 6.7530]**. Estimated standard error is 29.5× lower than plain Monte Carlo on the same 65,536 evaluation paths, with an additional 8,192 pilot paths to fit the control coefficient. The approximation gives 6.7747. These are model outputs, not executable market prices.

| Start here | What is inside |
|---|---|
| [Interactive preview](preview.html) | Download the repository as ZIP, extract it, and open preview.html in your browser. No server needed. Explore 60 scenarios and the 41-node knowledge graph. GitHub's file viewer shows the HTML source. |
| [Derivations](docs/research.md) and [primary sources](docs/evidence.md) | Contract, risk-neutral GBM, the analytic control mean, statistical checks, alternative methods and limitations |
| [Knowledge graph](graph.json) | 41 concepts and 61 directed relationships, with reference IDs |
| [Group plan](docs/project-plan.md) | Four proposed workstreams with checkpoints, peer checks and final packaging |
| [Editable PowerPoint](deliverables/FINA4150-v1.pptx) and [rehearsal MP4](deliverables/FINA4150-v1.mp4) | Eight slides and a 4:06 cut with synthesized narration; replace the narration with the team's recording |
| [Standalone code ZIP](deliverables/FINA4150-v1-code.zip) | Python pricing, tests, results, methodology and offline preview |

## Reproduce

Python 3.9+ and Node 20+ (Node only for testing the preview). Commands from the project root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/study.py
python3 scripts/build.py
node --test tests/preview.test.cjs
```

The experiment and pricing code use the Python standard library. The two volatility-zero and one-fixing limits, conditional quadrature at two fixings, and valuation bounds test numerical correctness. The HTML opens offline; external citations open online. The slide source in `scripts/deck.mjs` uses the bundled `@oai/artifact-tool` and environment variables `FINA_SLIDES_SKILL`, `FINA_RUNTIME_PYTHON` and `RUNTIME_NODE_MODULES`. The optional video builder uses macOS `say` and FFmpeg (path via `FINA_FFMPEG`).

## Before the group submits

Confirm the topic and any format or AI disclosure requirements. Run an independent check of the 12-fixing result, have a teammate reproduce the equations and outputs, and record the team's own video. The [Blackboard assignment](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1) requires one representative to upload the PowerPoint, video and code by **11 December 2026, 23:59 UTC+8**.
