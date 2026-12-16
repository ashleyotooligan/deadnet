"""Bundle the text-only observer as a portable file. No web server required."""
from pathlib import Path
import base64
from .protocol import ROOT, NETWORK, canonical, digest, read, Tape


def bundle(tape, out):
    tape = Tape.load(tape.export())
    if not tape.events:
        raise ValueError("The viewer needs at least one event")
    web = ROOT / "viewer"
    data = {"tape": tape.export(), "net": NETWORK, "proof": None}
    data["lab"] = read(ROOT / "examples/comparison.json")["runs"]
    for group in ("robots", "rooms", "sites"):
        data[group] = {p.stem: p.read_text(encoding="ascii").rstrip("\n")
                       for p in sorted((ROOT / "art" / group).glob("*.txt"))}
    for key in ("mark", "title", "masthead"):
        data[key] = (ROOT / "art" / f"{key}.txt").read_text(encoding="ascii").rstrip("\n")
    examples = ROOT / "examples"
    if tape.export() == read(examples / "two-rings.json"):
        proof = read(examples / "signatures.json")
        data["proof"] = {"suite": proof["suite"], "pin": digest(proof["keys"]),
                         "count": len(proof["signatures"]),
                         "keys": {k: digest(v) for k, v in proof["keys"].items()}}
    page = (web / "shell.html").read_text(encoding="utf-8")
    license_text = (web / "font/OFL.txt").read_text(encoding="utf-8")
    page = page.replace("</body>", '<script id="font-license" type="text/plain">' + license_text + '</script>\n</body>')
    page = page.replace("/*THEME*/", (web / "style.css").read_text(encoding="utf-8"))
    face = (web / "font/DMMono_400Regular.ttf").read_bytes()
    page = page.replace("/*FONT*/", base64.b64encode(face).decode("ascii"))
    page = page.replace("/*SCRIPT*/", (web / "observer.js").read_text(encoding="utf-8"))
    # Even model text like </script> must stay inside the data element.
    encoded = canonical(data).decode().replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = page.replace("/*PAYLOAD*/", encoded)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8", newline="\n")
