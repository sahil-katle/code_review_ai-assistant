import re
from pathlib import Path

def run_heuristics(root: str) -> list[dict]:
    findings = []
    for path in Path(root).rglob("*"):
        if path.is_dir():
            continue
        # limit to text-like files
        if path.suffix.lower() not in {".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".yaml", ".yml"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        # 1) Large file
        if len(text.splitlines()) > 1000:
            findings.append(_mk(path, None, "warn", "LARGE_FILE", "File exceeds 1000 lines; consider refactoring."))

        # 2) Suspicious secrets (very naive)
        if re.search(r"(api[_-]?key|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}", text, re.I):
            findings.append(_mk(path, None, "error", "PLAINTEXT_SECRET", "Potential plaintext secret detected — use env vars / secret manager."))

        # 3) Bare except
        if re.search(r"except\s*:\s*\n", text):
            findings.append(_mk(path, None, "warn", "BARE_EXCEPT", "Bare 'except:' found — catch specific exceptions to avoid masking errors."))

        # 4) TODO accumulation
        todo_count = text.lower().count("todo")
        if todo_count >= 10:
            findings.append(_mk(path, None, "info", "MANY_TODOS", f"{todo_count} TODOs; consider triaging issues."))

        # 5) Missing docstrings (simple heuristic for Python)
        if path.suffix == ".py":
            if "def " in text and '"""' not in text:
                findings.append(_mk(path, None, "info", "MISSING_DOCSTRINGS", "Functions present but missing docstrings — add brief docs for clarity."))

    return findings

def _mk(path, line, severity, rule, message):
    return {
        "file_path": str(path),
        "line": line,
        "severity": severity,
        "rule": rule,
        "message": message,
    }
