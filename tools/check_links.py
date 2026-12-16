"""Catch broken or mis-cased relative Markdown links before publishing."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
paths = {p.relative_to(root).as_posix() for p in root.rglob("*")}
count = 0
for doc in root.rglob("*.md"):
    md = doc.read_text(encoding="utf-8")
    headings = {re.sub(r"[^a-z0-9 -]", "", t.lower()).replace(" ", "-")
                for t in re.findall(r"^#+ (.+)$", md, re.M)}
    for path in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", md):
        if path.startswith("https://"):
            continue
        if path.startswith("#"):
            assert path[1:] in headings, (doc, path)
        else:
            target = (doc.parent / path.split("#")[0]).resolve()
            assert target.relative_to(root).as_posix() in paths, (doc, path)
        count += 1
readme = (root/"README.md").read_text(encoding="utf-8")
shots = list(root.glob("[0-9][0-9]-*.png"))
assert len(shots) == 16 and all(f"]({p.name})" in readme for p in shots)
for png in root.glob("*.png"):
    raw = png.read_bytes()
    assert raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[-8:-4] == b"IEND", png
print(f"OK: {count} local Markdown links and all {len(shots)} screenshots")
