"""Validate the exact generated artifacts before publishing."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

NAMES = ("metrics.svg", "pacman-contribution-graph.svg",
         "pacman-contribution-graph-dark.svg", "github-contribution-grid-snake.svg",
         "github-contribution-grid-snake-dark.svg")

def validate(directory):
    for name in NAMES:
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe asset: {path}")
        data = path.read_bytes()
        if not 0 < len(data) <= 15_000_000:
            raise ValueError(f"Invalid size: {path}")
        if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
            raise ValueError(f"Forbidden XML declaration: {path}")
        root = ET.fromstring(data)
        if root.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"Not SVG: {path}")
        for node in root.iter():
            if node.tag.rsplit("}", 1)[-1].lower() == "script":
                raise ValueError(f"Script in SVG: {path}")
            if any(key.rsplit("}", 1)[-1].lower().startswith("on") for key in node.attrib):
                raise ValueError(f"Event attribute: {path}")
    print(f"Validated {len(NAMES)} SVG assets")

if __name__ == "__main__":
    validate(Path(sys.argv[1]))
