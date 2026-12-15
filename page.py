"""Replace one marked section of the README."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
README = ROOT / "README.md"


def update(name, text):
    page = README.read_text(encoding="utf-8")
    start, end = f"<!-- {name} starts -->", f"<!-- {name} ends -->"
    page, found = re.subn(f"{start}.*?{end}", lambda _: f"{start}\n\n{text}\n\n{end}", page, flags=re.S)
    if found != 1:
        raise ValueError(f"README needs exactly one '{name}' section, found {found}")
    README.write_text(page, encoding="utf-8", newline="\n")
