"""Build code.zip for the submission and prove it carries no secrets.

    python scripts/package_code.py            # stage code/ -> submission-stage/, scan, zip to ../code.zip, verify
    python scripts/package_code.py --dry-run  # stage and scan only

Excluded: .env (and .env.* except .env.example), virtualenvs, caches (__pycache__, .pytest_cache,
.llm_cache), editor folders, archives and local outputs. Included: source, config, tests, README,
evaluation/ reports and traces/runs/ (the scored agent traces).

Secret scan (staged files, then again inside the finished zip):
  * file names: .env, *.pem, *.key, id_rsa*, credentials*.json
  * key formats: Anthropic, OpenAI/OpenRouter (sk-...), Google (AIza..., AQ....), Groq (gsk_...),
    GitHub tokens, private-key blocks, and KEY/SECRET/TOKEN assignments with a literal value
  * the literal values of every *_KEY / *_TOKEN / *_SECRET variable in the environment and in code/.env
Any finding aborts before the zip is written (exit 1). An earlier code.zip is moved aside, not overwritten.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
REPO = CODE.parent

EXCLUDE_DIRS = {".venv", "venv", "env", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".llm_cache",
                "node_modules", ".idea", ".vscode", ".git", "submission-stage"}
EXCLUDE_FILES = ["*.pyc", "*.pyo", ".DS_Store", "Thumbs.db", "*.zip", "smoke_live_output.json", "*.log"]
FORBIDDEN_NAMES = [".env", ".env.*", "*.pem", "*.key", "id_rsa*", "credentials*.json", "*.p12", "*.pfx"]
ALLOWED_NAMES = {".env.example"}
REQUIRED = ["README.md", "main.py", "requirements.txt", "config/models.yaml", ".env.example"]
REPORTS = ["evaluation/evaluation.md", "evaluation/usage_report.md"]

KEY_PATTERNS = {
    "anthropic key": r"sk-ant-[A-Za-z0-9_\-]{20,}",
    "openai-style key": r"\bsk-(?:proj-|or-v1-)?[A-Za-z0-9_\-]{24,}",
    "google api key": r"\bAIza[0-9A-Za-z_\-]{30,}",
    "google ai studio key": r"\bAQ\.[A-Za-z0-9_\-]{30,}",
    "groq key": r"\bgsk_[A-Za-z0-9]{30,}",
    "github token": r"\bgh[pousr]_[A-Za-z0-9]{30,}",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "secret assignment": r"(?i)\b[A-Z0-9_]*(?:API_KEY|SECRET|TOKEN)\b\s*[=:]\s*['\"]?(?![A-Z0-9_]+['\"]?\s*$)"
                         r"(?=[A-Za-z0-9_\-\.]*[a-z0-9])[A-Za-z0-9_\-\.]{20,}",
}
SECRET_VAR = re.compile(r"(?:API_KEY|_KEY|_TOKEN|_SECRET|PASSWORD)$")


def excluded(rel: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in rel.parts[:-1]):
        return True
    name = rel.name
    if name in ALLOWED_NAMES:
        return False
    return any(fnmatch.fnmatch(name, p) for p in EXCLUDE_FILES + FORBIDDEN_NAMES)


def forbidden_name(name: str) -> bool:
    return name not in ALLOWED_NAMES and any(fnmatch.fnmatch(name, p) for p in FORBIDDEN_NAMES)


def secret_values(code_dir: Path) -> dict[str, str]:
    """Literal secret values to look for: from the environment and from code/.env (never printed)."""
    vals = {k: v for k, v in os.environ.items() if SECRET_VAR.search(k) and len(v) >= 12}
    env_file = code_dir / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            k, sep, v = line.strip().removeprefix("export ").partition("=")
            v = v.strip().strip("'\"")
            if sep and SECRET_VAR.search(k.strip()) and len(v) >= 12:
                vals[k.strip()] = v
    return vals


def scan_text(label: str, text: str, values: dict[str, str]) -> list[str]:
    found = []
    for name, pat in KEY_PATTERNS.items():
        for m in re.finditer(pat, text):
            line = text.count("\n", 0, m.start()) + 1
            found.append(f"{label}:{line}: looks like a {name} ({m.group(0)[:6]}…)")
    for var, val in values.items():
        if val in text:
            found.append(f"{label}: contains the value of ${var}")
    return found


def stage(code_dir: Path, stage_dir: Path) -> list[Path]:
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    files = []
    for src in sorted(code_dir.rglob("*")):
        rel = src.relative_to(code_dir)
        if src.is_dir() or excluded(rel):
            continue
        dst = stage_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        files.append(rel)
    return files


def scan_tree(root: Path, values: dict[str, str]) -> list[str]:
    findings = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()  # same labels on Windows and POSIX
        if forbidden_name(p.name):
            findings.append(f"{rel}: forbidden file name")
            continue
        if p.stat().st_size > 20_000_000:
            continue
        findings += scan_text(rel, p.read_bytes().decode("utf-8", errors="ignore"), values)
    return findings


def verify_zip(zip_path: Path, values: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    findings, warnings = [], []
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        bad = zf.testzip()
        if bad:
            findings.append(f"corrupt member: {bad}")
        for n in names:
            base = n.rstrip("/").split("/")[-1]
            if forbidden_name(base):
                findings.append(f"{n}: forbidden file name inside the zip")
            if n.endswith(".zip"):
                findings.append(f"{n}: nested archive")
            if not n.endswith("/"):
                findings += scan_text(f"zip:{n}", zf.read(n).decode("utf-8", errors="ignore"), values)
        for req in REQUIRED:
            if req not in names:
                findings.append(f"missing required file {req}")
        for rep in REPORTS:
            if rep not in names or not zf.read(rep).strip():
                warnings.append(f"{rep} is missing or empty (generate it from the full run before submitting)")
        if not any(n.startswith("traces/runs/") and n.endswith(".jsonl") for n in names):
            warnings.append("no traces/runs/*.jsonl: run main.py so the scored agent traces are included")
    return names, findings, warnings


def package(code_dir: Path = CODE, out_zip: Path = REPO / "code.zip", stage_dir: Path = REPO / "submission-stage",
            dry_run: bool = False) -> int:
    values = secret_values(code_dir)
    files = stage(code_dir, stage_dir)
    print(f"staged {len(files)} files in {stage_dir}")
    findings = scan_tree(stage_dir, values)
    if findings:
        print("ABORTED: possible secrets in staged files (nothing was zipped):")
        for f in findings:
            print(f"  - {f}")
        return 1
    print(f"secret scan of staged files: clean ({len(values)} secret values from env/.env checked)")
    if dry_run:
        return 0
    if out_zip.exists():
        aside = out_zip.with_name(f"{out_zip.stem}.previous-{time.strftime('%Y%m%d-%H%M%S')}.zip")
        out_zip.rename(aside)
        print(f"moved earlier {out_zip.name} to {aside.name}")
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in files:
            zf.write(stage_dir / rel, rel.as_posix())
    names, findings, warnings = verify_zip(out_zip, values)
    for w in warnings:
        print(f"warning: {w}")
    if findings:
        out_zip.unlink()
        print("ABORTED: the finished zip failed verification and was deleted:")
        for f in findings:
            print(f"  - {f}")
        return 1
    print(f"OK: {out_zip} ({len(names)} files, {out_zip.stat().st_size / 1024:.0f} KiB); "
          "no .env, no key files, no key-like strings, no secret values")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=REPO / "code.zip")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    return package(out_zip=args.out, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
