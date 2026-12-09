"""Pure Markdown heading rebasing for injected static Skill prompts."""
from __future__ import annotations

import re


def render_skill_text(text: str, *, minimum_level: int = 3) -> str:
    """Preserve prose/code; rebase ATX headings to H3 or deeper, idempotently."""
    lines = str(text or "").strip().splitlines(keepends=True)
    headings = []
    fence = None
    for index, line in enumerate(lines):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\r\n"))
        if fence:
            if (
                marker
                and marker[1][0] == fence[0]
                and len(marker[1]) >= len(fence)
                and not marker[2].strip()
            ):
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        heading = re.match(r"^( {0,3})(#{1,6})(?=[ \t]|\r?$)", line)
        if heading:
            headings.append((index, heading))
    if fence:
        raise ValueError(
            "Skill has an unclosed code fence; it would consume the outer prompt"
        )
    shift = max(
        0,
        minimum_level - min((len(h[2]) for _, h in headings), default=minimum_level),
    )
    for index, heading in headings:
        lines[index] = (
            heading[1]
            + "#" * min(6, len(heading[2]) + shift)
            + lines[index][heading.end() :]
        )
    return "".join(lines)


__all__ = ["render_skill_text"]
