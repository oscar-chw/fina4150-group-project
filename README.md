# FINA4150 Project 4 · SPX barrier call

## Repository map

| If you want to… | Start here |
|---|---|
| See how the team’s workstreams fit together | [Code and workstream map](docs/workstreams.md) |
| Understand the market-study workflow and submission requirements | [Project plan](docs/project-plan.md) |
| Inspect the market pricing and independent comparison code | [Market runner](market.py) · [Independent pricing](scripts/independent_prices.py) |
| Run the public synthetic example | [Interactive preview](preview.html) · [Reproduction commands](#reproduce) |
| Review the two sensitivity studies | [Curve sensitivity](docs/curve-sensitivity.md) · [SSVI skew sensitivity](docs/rho-sensitivity.md) |
| Locate the archived example slides, rehearsal and code ZIP | [Archived illustrative study](#archived-illustrative-study) |

Keep the public repository reproducible with synthetic inputs. Store the team’s market inputs, fitted outputs, market-based figures and working presentation in the private course workspace.

## Market study

Use [the market workflow and requirements checklist](docs/project-plan.md) for the new study. The official deadline is **15 December 2026, 23:59 UTC+8**. One representative submits the deck, team recording and code. Peer evaluations are separate.

The team option chains, the fitted parameters, market results, and presentation containing derived figures stay local. The private course ZIP runs from fitted parameters without needing any quotes. For a full recalibration, place the eleven original workbooks in an ignored directory and use Python 3.12.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python market.py --audit .build/private-data
python market.py .build/private-data --tier tiny
python market.py .build/private-data --tier sample
python market.py .build/private-data --out .build/market.json
python market.py --verify .build/market.json
python scripts/independent_prices.py .build/market.json
python scripts/market_bundle.py
```

The tested environment used NumPy 2.3.5, SciPy 1.18.1 and openpyxl 3.1.5. Each run uses fixed seeds. Slight differences can occur across libraries and processors.

The optional local deck build uses the existing Codex presentation runtime with @oai/artifact-tool, FINA_SLIDES_SKILL, FINA_RUNTIME_PYTHON and RUNTIME_NODE_MODULES set as for the original deck. Run `node scripts/market_deck.mjs` in a fresh output directory from the repository root. The finalizer requires a new destination. The builder also writes detailed cues for the [four-speaker outline](docs/video-outline.md). Run `python scripts/verify_market.py` on the build Mac with Pillow and Arial to compare the exported tables and run the complete extracted ZIP. These authoring dependencies are unnecessary for pricing.

## Optional curve sensitivity

[Compare ten curve specifications](docs/curve-sensitivity.md) with `python curves.py .build/private-data --prices`. This is an additional robustness check, not a change to the original pricing method. The rates and effective dividend yields come from SPX put–call parity, not from an independently bootstrapped SOFR curve. The curve tests use only synthetic inputs. The workbook-based report stays in the ignored `.build/` folder.

## Optional SSVI skew sensitivity

[Shock SSVI ρ by ±0.01](docs/rho-sensitivity.md) with `python rho_sensitivity.py .build/market.json --replicate --refine`. This leaves the original study unchanged. Paired Monte Carlo standard errors describe uncertainty in the **price changes**; they do not measure how precisely the smile was fitted.

## Archived illustrative study

The original files below use synthetic assumptions and an older rehearsal. Use the separate market package for the team recording.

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

Use Python 3.12 and the dependencies below. Node 20+ is needed only for the preview tests. Create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v
OPENBLAS_NUM_THREADS=1 python scripts/study.py
python scripts/build.py
node --test tests/preview.test.cjs
```

`scripts/study.py --tier tiny` and `--tier sample` run smaller checks without replacing the full results. The deck builder in `scripts/deck.mjs` uses the bundled `@oai/artifact-tool`, `FINA_SLIDES_SKILL`, `FINA_RUNTIME_PYTHON` and `RUNTIME_NODE_MODULES`. The video builder uses macOS `say` and FFmpeg (binary selectable with `FINA_FFMPEG`).

One representative uploads the PowerPoint, video and code by **15 December 2026 at 23:59 UTC+8**. See the [presentation submission](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1).

The earlier exploratory topic remains available in Git history at `10258d6`.
