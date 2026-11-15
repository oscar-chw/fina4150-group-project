# FINA4150 Project 4 · SPX barrier call

This first edition prices the assigned six-month European up-and-out SPX call with strike 105% of initial spot, zero rebate and three observation schedules. The trade-date field is blank in the [Project 4 brief](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view), so inputs are illustrative and spot is normalized to 100.

| Case | Barrier schedule | Constant-volatility quadrature | Local-volatility control | Paired model gap |
|---|---|---:|---:|---:|
| 1 | 115%, daily during last three months | 0.4179 | 0.5955 | +0.1764 |
| 2 | 115% then 125%, daily throughout | 1.4358 | 1.9718 | +0.5392 |
| 3 | 115% to 125%, linear and weekly | 1.6955 | 2.2991 | +0.6111 |

Prices are index points per 100 initial spot. The paired gap uses both Monte Carlo control estimates on matched shocks. All three constant-volatility reference prices are within the corresponding control estimate's approximate 95% sampling interval. Refining two local-volatility substeps to four moved the Case 3 estimate by **+0.0124** on paired paths, with interval **[+0.0055, +0.0194]**.

| Files | Contents |
|---|---|
| [Interactive preview](preview.html) | Download and extract the repository, then open preview.html. Nine scenarios display prices and standard errors for plain Monte Carlo, antithetic variates and control variates under both volatility models. Includes a 35-concept graph with 53 named relationships. |
| [Research](docs/research.md) · [References](docs/evidence.md) · [Graph JSON](graph.json) | Contract, GBM, log Euler, Brownian bridges, reflection, deterministic quadrature, volatility surface and limitations |
| [Group plan](docs/project-plan.md) | Dates, proposed roles, market inputs and submission checks |
| [PowerPoint](deliverables/FINA4150-project4-v1.pptx) · [Rehearsal MP4](deliverables/FINA4150-project4-v1.mp4) · [Code ZIP](deliverables/FINA4150-project4-v1-code.zip) | Editable slides, synthesized rehearsal narration and separately runnable pricing code |

## Reproduce

Python 3.10+ and NumPy. Node 20+ is needed only for the preview tests. Create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v
OPENBLAS_NUM_THREADS=1 python scripts/study.py
python scripts/build.py
node --test tests/preview.test.cjs
```

`scripts/study.py --tier tiny` and `--tier sample` run smaller checks without replacing the full results. The deck builder in `scripts/deck.mjs` uses the bundled `@oai/artifact-tool`, `FINA_SLIDES_SKILL`, `FINA_RUNTIME_PYTHON` and `RUNTIME_NODE_MODULES`. The video builder uses macOS `say` and FFmpeg (binary selectable with `FINA_FFMPEG`).

One representative uploads the PowerPoint, video and code by **11 December 2026 at 23:59 UTC+8**. See the [presentation submission](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1).

The earlier exploratory topic remains available in Git history at `10258d6`.
