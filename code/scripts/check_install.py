"""Check that code/ matches the delivered version (catches partial unzips and stale files).

    python scripts/check_install.py           # compare code/ with MANIFEST.sha256
    python scripts/check_install.py --write   # regenerate the manifest (after changing code)

Exit code 0 when every listed file is present with the expected content.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
MANIFEST = CODE / "MANIFEST.sha256"
INCLUDE = ("*.py", "*.yaml", "*.yml", "*.md", "*.json", "*.ini", "*.txt", ".env.example", ".gitignore")
SKIP_DIRS = {".venv", "venv", "__pycache__", ".pytest_cache", ".llm_cache", "runs", "reports", "submission-stage"}
SKIP_FILES = {"MANIFEST.sha256", "smoke_live_output.json", "evaluation.md", "usage_report.md"}


def tracked() -> list[Path]:
    files = set()
    for pat in INCLUDE:
        for p in CODE.rglob(pat):
            rel = p.relative_to(CODE)
            if p.is_file() and not (set(rel.parts[:-1]) & SKIP_DIRS) and p.name not in SKIP_FILES:
                files.add(rel)
    return sorted(files, key=lambda r: r.as_posix())


def digest(path: Path) -> str:
    # normalise line endings so a Windows checkout (CRLF) matches
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    if args.write:
        lines = [f"{digest(CODE / r)}  {r.as_posix()}" for r in tracked()]
        MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {MANIFEST.name} ({len(lines)} files)")
        return 0
    if not MANIFEST.exists():
        print(f"{MANIFEST.name} not found: unzip the full code package")
        return 1
    missing, changed = [], []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        want, rel = line.split("  ", 1)
        p = CODE / rel
        if not p.exists():
            missing.append(rel)
        elif digest(p) != want:
            changed.append(rel)
    for rel in missing:
        print(f"MISSING  {rel}")
    for rel in changed:
        print(f"DIFFERS  {rel}")
    if missing or changed:
        print(f"\n{len(missing)} missing, {len(changed)} different: extract the full zip again with overwrite "
              "(PowerShell: Expand-Archive -Path <zip> -DestinationPath <repo root> -Force)")
        return 1
    print(f"OK: all {len(MANIFEST.read_text().splitlines())} files match the delivered version")
    return 0


if __name__ == "__main__":
    sys.exit(main())
