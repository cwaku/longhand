#!/usr/bin/env python3
"""Build longhand.skill, the file claude.ai accepts as a skill upload.

Usage: package.py [OUTPUT_FOLDER]   (default: dist)
"""

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugin" / "skills" / "longhand"


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / "longhand.skill"
    with zipfile.ZipFile(str(out), "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SKILL.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(str(path), "longhand/" + path.relative_to(SKILL).as_posix())
    print(out)


if __name__ == "__main__":
    main()
