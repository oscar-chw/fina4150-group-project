"""Build an offline replay archive without source quotes or student identifiers."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
out = root / ".build/market-deliverables"
out.mkdir(exist_ok=True, parents=True)
data = json.loads((root / ".build/market.json").read_text())
with ZipFile(out / "Project4-code.zip", "w", ZIP_DEFLATED) as z:
    for name in (
        "project4/__init__.py",
        "project4/pricing.py",
        "project4/market.py",
        "requirements.txt",
        "scripts/independent_prices.py",
        "tests/test_market.py",
        "tests/test_pricing.py",
    ):
        z.write(root / name, name)
    z.write(root / "docs/project-plan.md", "README.md")
    fitted = {k: data[k] for k in ("date", "contract", "diagnostics")}
    z.writestr("fitted.json", json.dumps(fitted, indent=2))
