# tests/test_python_path_headers.py
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRECTORY_NAMES = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache", "build", "dist",
    "node_modules", "site-packages",
}
SHEBANG_EXCEPTIONS = set()


def first_party_python_files():
    for path in ROOT.rglob("*.py"):
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRECTORY_NAMES or part.endswith(".egg-info") for part in relative.parts):
            continue
        yield path, relative.as_posix()


def test_first_physical_line_is_exact_repository_relative_path_header():
    problems = []
    for path, relative in first_party_python_files():
        try:
            lines = path.read_bytes().decode("utf-8-sig").splitlines()
        except UnicodeDecodeError as exc:
            problems.append(f"{relative}: not UTF-8 ({exc})")
            continue
        expected = f"# {relative}"
        for line_number, line in enumerate(lines, start=1):
            if "coding" in line and line.lstrip().startswith("#") and line_number > 2:
                problems.append(f"{relative}: encoding declaration is on line {line_number}, not line 1 or 2")
        if lines and lines[0].startswith("#!"):
            header_line = 1
            if relative not in SHEBANG_EXCEPTIONS:
                problems.append(f"{relative}: has an undocumented shebang exception")
        else:
            header_line = 0
        if len(lines) <= header_line or lines[header_line] != expected:
            actual = "<empty>" if len(lines) <= header_line else lines[header_line]
            problems.append(f"{relative}: expected {expected!r}, found {actual!r}")
    assert not problems, "Python path header violations:\n" + "\n".join(problems)
