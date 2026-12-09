"""Load a single fixed static Skill prompt from disk."""
from __future__ import annotations

from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]


def _resolve_skill_path(path: str) -> Path:
    raw_path = str(path or "").strip()
    if not raw_path:
        raise ValueError("Skill path must be non-empty.")
    configured = Path(raw_path).expanduser()
    if configured.is_absolute():
        return configured.resolve()
    for base in (Path.cwd(), REPO_ROOT, SOURCE_ROOT):
        candidate = (base / configured).resolve()
        if candidate.is_file():
            return candidate
    return (REPO_ROOT / configured).resolve()


def load_skill(*, path: str) -> str:
    """Load one plain-text / Markdown Skill prompt for persistent context injection."""
    skill_path = _resolve_skill_path(path)
    if not skill_path.is_file():
        raise ValueError(f"Skill path must identify a file: {path}")
    try:
        text = skill_path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Skill must be UTF-8 text: {path}") from exc
    skill = text.strip()
    if not skill:
        raise ValueError(f"Skill must be non-empty: {path}")
    return skill


__all__ = ["load_skill"]
