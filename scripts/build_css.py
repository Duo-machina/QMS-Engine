"""Build static/css/app.css using the standalone Tailwind CSS 4 CLI."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "static" / "css" / "input.css"
OUTPUT = ROOT / "static" / "css" / "app.css"


def main() -> int:
    binary = shutil.which("tailwindcss")
    if not binary:
        local = ROOT / ".bin" / ("tailwindcss.exe" if sys.platform == "win32" else "tailwindcss")
        if local.exists():
            binary = str(local)
    if not binary:
        print(
            "tailwindcss standalone CLI not found in PATH or .bin/. "
            "Download from https://github.com/tailwindlabs/tailwindcss/releases",
            file=sys.stderr,
        )
        return 1

    cmd = [binary, "-i", str(INPUT), "-o", str(OUTPUT)]
    if "--watch" in sys.argv:
        cmd.append("--watch")
    else:
        cmd.append("--minify")

    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
