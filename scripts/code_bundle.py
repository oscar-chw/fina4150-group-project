"""Build an independently runnable code handoff, excluding local build and chat data."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
files = [
    "requirements.txt", "project4/__init__.py", "project4/pricing.py", "graph.json", "preview.html", "docs/evidence.md", "docs/research.md",
    "docs/graph-nodes.tsv", "docs/graph-edges.tsv", "docs/project-plan.md",
    "results/study.json", "scripts/build.py", "scripts/study.py",
    "scripts/preview.template.html", "tests/test_pricing.py", "tests/preview.test.cjs",
]
with ZipFile(root / "archive/FINA4150-project4-v1-code.zip", "w", ZIP_DEFLATED) as z:
    for file in files:
        z.write(root / file, file)
    z.writestr("README.txt", "FINA4150 Project 4 barrier pricing. Extract this archive.\n"
               "Open preview.html for the graph and scenario explorer; the PPTX/MP4 are separate deliveries.\n"
               "Install NumPy: python -m pip install -r requirements.txt\nRun: python -m unittest discover -s tests -v\n"
               "Rebuild: python3 scripts/study.py then python3 scripts/build.py\n"
               "Optional preview test: node --test tests/preview.test.cjs\n")
