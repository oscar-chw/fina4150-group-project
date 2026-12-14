# FINA4150 Project 4 · SPX barrier options

We price the same six-month SPX call under three knockout schedules and compare constant volatility with local volatility.

| I want to… | Open this |
|---|---|
| See the slides | [Open the public PowerPoint](presentation/FINA4150-project4-v1.pptx) · [Download the PowerPoint directly](https://raw.githubusercontent.com/oscar-chw/fina4150-group-project/main/presentation/FINA4150-project4-v1.pptx). This is the **synthetic rehearsal deck**. The team’s market-data presentation is in the four-person course group as a separate PPTX; use that deck for team review. |
| Read the Python code | [Pricing and market calibration](project4/) · [Unit tests](tests/) |
| See the example results | [Interactive preview](preview.html) · [Saved results](results/) |
| Understand or reproduce the study | [Study guide and commands](docs/project-plan.md) · [Code and contribution table](docs/workstreams.md) |
| Find the older video and ZIP | [Archive](archive/). The ZIP is a copy of the old runnable example; it is not needed to see the slides or read current code. |

## Run the public checks

Use Python 3.12 and Node 20+ for the preview test. From the repository root:

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v
python scripts/check.py project4-package
```

## Folder layout

| Folder | Contents |
|---|---|
| [presentation/](presentation/) | Standalone public PowerPoint file |
| [project4/](project4/) | Pricing, calibration, curve tests and SSVI sensitivity |
| [tests/](tests/) | Pricing, sensitivity and interactive preview checks |
| [results/](results/) | Saved results from the public synthetic study |
| [docs/](docs/) | Study guide, methodology, sources, video outline and contribution table |
| [scripts/](scripts/) | Commands to build the preview, reproduce results and verify packages |
| [archive/](archive/) | Older narrated rehearsal and runnable ZIP |
| [plan/](plan/) | Historical implementation plans |

Team workbooks, market-data results and the current market presentation stay in the private course workspace. Public checks run on synthetic inputs.
