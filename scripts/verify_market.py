"""Local release check for the presentation and clean archive replay."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import ImageFont

root = Path(__file__).resolve().parents[1]
out = root / ".build/market-deliverables"
build = root / ".build"
data = json.loads((build / "market.json").read_text())
deck = out / "Project4.pptx"
receipt = json.loads((build / "market-verification.json").read_text())
assert hashlib.sha256(deck.read_bytes()).hexdigest() == receipt["finalSha256"]
assert receipt["packageIntegrity"]["finding_count"] == 0
outline = (out / "Video-outline.md").read_text()
assert outline.count("## ") == 9
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 46)
with ZipFile(deck) as z:
    for i in range(1, 10):
        slide = ET.fromstring(z.read(f"ppt/slides/slide{i}.xml"))
        notes = ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml"))
        paras = notes.findall(".//{*}p")
        strings = ["".join(p.itertext()) for p in paras]
        start = strings.index("Sources")
        assert strings[0] == "Notes" and strings[start - 2 : start] == ["", ""]
        for j in (0, start):
            assert paras[j].find(".//{*}rPr").get("b") in ("1", "true")
            assert paras[j + 1].find(".//{*}buChar") is not None
        assert strings[1] in outline
        if i > 1:
            (title,) = [
                "".join(s.itertext())
                for s in slide.findall(".//{*}sp")
                if s.find(".//{*}cNvPr").get("name") == "Title"
            ]
            assert font.getlength(title) <= 1140 and title in outline, title
        if i in (2, 4, 6, 7, 8, 9):
            assert len(slide.findall(".//{*}tbl")) == 1
        if i in (6, 7):
            model = "constant" if i == 6 else "local"
            for row, tr in zip(
                data["rows"], slide.findall(".//{*}tr")[1:], strict=True
            ):
                cells = ["".join(x.itertext()) for x in tr.findall("{*}tc")]
                for col, name in enumerate(("plain", "antithetic", "control"), 1):
                    v = row["models"][model][name]
                    assert cells[col] == f"{v['price']:.2f} ({v['se']:.2f})"
print("Verified 9 slide titles and notes, 6 tables and 18 price/SE pairs")
with TemporaryDirectory() as temp, ZipFile(out / "Project4-code.zip") as z:
    assert set(z.namelist()) == {
        "README.md",
        "tests/test_pricing.py",
        "scripts/independent_prices.py",
        "tests/test_market.py",
        "market.py",
        "pricing.py",
        "requirements.txt",
        "fitted.json",
    }
    for f in z.namelist():
        if f.endswith((".py", ".txt")):
            assert z.read(f) == (root / f).read_bytes()
    z.extractall(temp)
    for args in (
        ["-m", "unittest", "discover", "-s", "tests", "-v"],
        ["market.py", "fitted.json"],
        ["market.py", "--verify", "market.json"],
        ["scripts/independent_prices.py", "market.json"],
    ):
        subprocess.run([sys.executable, *args], cwd=temp, check=True)
    assert (Path(temp) / "market.json").read_bytes() == (
        build / "market.json"
    ).read_bytes()
print("Extracted replay matches full calibration byte for byte")
