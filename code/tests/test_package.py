"""code.zip packaging: secrets never reach the archive. Fake keys are built at runtime so no
key-shaped literal lives in the repository."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from package_code import package  # noqa: E402

FAKE = {
    "anthropic": "sk-" + "ant-" + "x" * 40,
    "openai": "sk-" + "proj-" + "Ab1" * 10,
    "google": "AI" + "za" + "B" * 35,
    "studio": "AQ" + "." + "Ab8" * 12,
    "groq": "gs" + "k_" + "a1" * 20,
}


def make_code(tmp: Path) -> Path:
    code = tmp / "code"
    (code / "config").mkdir(parents=True)
    (code / "llm").mkdir()
    (code / "evaluation").mkdir()
    (code / "traces" / "runs" / "r1").mkdir(parents=True)
    (code / ".venv" / "lib").mkdir(parents=True)
    (code / "__pycache__").mkdir()
    (code / ".llm_cache" / "ab").mkdir(parents=True)
    files = {
        "README.md": "# solution\n", "main.py": "print('hi')\n", "requirements.txt": "pydantic\n",
        "config/models.yaml": "profiles: {}\n", ".env.example": "ANTHROPIC_API_KEY=\nGEMINI_API_KEY=\n",
        "evaluation/evaluation.md": "case_36: pass\n", "evaluation/usage_report.md": "tokens\n",
        "traces/runs/r1/case_36.jsonl": "{}\n", "llm/base.py": 'API_KEY_ENV = "ANTHROPIC_API_KEY"\napi_key = os.environ.get(env)\n',
        ".venv/lib/site.py": "x", "__pycache__/m.pyc": "x", ".llm_cache/ab/r.json": "{}",
    }
    for rel, text in files.items():
        (code / rel).write_text(text, encoding="utf-8")
    return code


def run(tmp, code, **kw):
    out = tmp / "code.zip"
    rc = package(code_dir=code, out_zip=out, stage_dir=tmp / "stage", **kw)
    return rc, out


def test_clean_tree_is_zipped_without_env_caches_or_venv(tmp_path, monkeypatch, capsys):
    code = make_code(tmp_path)
    (code / ".env").write_text("GEMINI_API_KEY=" + FAKE["studio"] + "\n", encoding="utf-8")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    rc, out = run(tmp_path, code)
    assert rc == 0, capsys.readouterr().out
    names = zipfile.ZipFile(out).namelist()
    assert ".env" not in names and ".env.example" in names
    assert not any(n.startswith((".venv/", "__pycache__/", ".llm_cache/")) for n in names)
    assert "traces/runs/r1/case_36.jsonl" in names and "evaluation/evaluation.md" in names
    assert "README.md" in names and not any("/" in n and n.startswith("code/") for n in names)  # files at zip root


@pytest.mark.parametrize("kind", sorted(FAKE))
def test_key_formats_abort_before_zipping(tmp_path, kind, capsys):
    code = make_code(tmp_path)
    (code / "llm" / "leak.py").write_text(f'KEY = "{FAKE[kind]}"\n', encoding="utf-8")
    rc, out = run(tmp_path, code)
    text = capsys.readouterr().out
    assert rc == 1 and not out.exists() and "ABORTED" in text and "llm/leak.py" in text
    assert FAKE[kind] not in text  # the report never prints the secret itself


def test_value_of_a_real_env_var_is_caught_even_without_a_known_format(tmp_path, monkeypatch, capsys):
    code = make_code(tmp_path)
    secret = "zz" + "-custom-gateway-" + "9" * 16
    monkeypatch.setenv("MY_GATEWAY_API_KEY", secret)
    (code / "traces" / "runs" / "r1" / "case_37.jsonl").write_text('{"note": "' + secret + '"}\n', encoding="utf-8")
    rc, _ = run(tmp_path, code)
    text = capsys.readouterr().out
    assert rc == 1 and "MY_GATEWAY_API_KEY" in text and secret not in text


def test_key_files_and_previous_zip(tmp_path, capsys):
    code = make_code(tmp_path)
    (code / "config" / "server.pem").write_text("x", encoding="utf-8")
    rc, _ = run(tmp_path, code)
    assert rc == 0 and "server.pem" not in zipfile.ZipFile(tmp_path / "code.zip").namelist()  # excluded by name
    rc, _ = run(tmp_path, code)  # second run moves the first zip aside
    assert rc == 0 and len(list(tmp_path.glob("code.previous-*.zip"))) == 1


def test_missing_reports_and_traces_are_warned(tmp_path, capsys):
    code = make_code(tmp_path)
    (code / "evaluation" / "evaluation.md").write_text("", encoding="utf-8")
    for p in (code / "traces" / "runs" / "r1").iterdir():
        p.unlink()
    rc, _ = run(tmp_path, code)
    text = capsys.readouterr().out
    assert rc == 0 and "evaluation/evaluation.md is missing or empty" in text and "no traces/runs" in text


def test_real_code_folder_has_no_secrets(capsys):
    """The repository's own code/ must pass the scan (dry run: nothing is written but the stage)."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        rc = package(out_zip=Path(tmp) / "code.zip", stage_dir=Path(tmp) / "stage", dry_run=True)
    assert rc == 0, capsys.readouterr().out


def test_manifest_matches_the_code_tree():
    """MANIFEST.sha256 must describe this tree (regenerate with: python scripts/check_install.py --write)."""
    from check_install import main as check
    assert check([]) == 0
