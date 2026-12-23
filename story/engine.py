"""Story and Screenplay Engine — Fountain & Final Draft (.fdx) generation, parsing, and validation."""

import re
from typing import Any
from xml.etree import ElementTree as ET


SCENE_HEADING_RE = re.compile(r"^(INT\.|EXT\.|INT\./EXT\.|I/E\.)\s+.+$", re.MULTILINE)


def generate_fountain_screenplay(
    title: str,
    author: str = "Filmmaker",
    premise: str = "",
    scenes: list[dict[str, Any]] | None = None,
) -> str:
    """Generate a properly formatted Fountain screenplay."""
    header = (
        f"Title: {title}\n"
        f"Credit: Written by\n"
        f"Author: {author}\n"
        f"Draft date: 2026-12-23\n\n"
    )
    if not scenes:
        scenes = [
            {
                "heading": "INT. FILM ARCHIVE - NIGHT",
                "action": premise or "A single projector beam cuts through dust. ARJUN (32) threads a 35mm reel.",
                "dialogue": [
                    ("ARJUN", "(whispering)", "If this reel survives till dawn, the story lives."),
                ],
            },
            {
                "heading": "EXT. CITY ROOFTOP - DAWN",
                "action": "Golden light breaks over the skyline as Arjun holds the master canister.",
                "dialogue": [
                    ("MEERA", "", "We made it. Picture lock."),
                ],
            },
        ]

    body_parts: list[str] = []
    for sc in scenes:
        body_parts.append(sc["heading"].upper())
        body_parts.append("")
        body_parts.append(sc.get("action", ""))
        body_parts.append("")
        for char, paren, line in sc.get("dialogue", []):
            body_parts.append(char.upper())
            if paren:
                body_parts.append(paren)
            body_parts.append(line)
            body_parts.append("")
    return header + "\n".join(body_parts).strip() + "\n"


def validate_fountain_screenplay(fountain_text: str) -> dict[str, Any]:
    """Validate Fountain screenplay structure, scene headings, and estimated page count."""
    headings = SCENE_HEADING_RE.findall(fountain_text)
    lines = [ln for ln in fountain_text.splitlines() if ln.strip()]
    estimated_pages = max(1, round(len(lines) / 45))
    valid = len(headings) >= 1
    return {
        "valid": valid,
        "scene_count": len(headings),
        "line_count": len(lines),
        "estimated_pages": estimated_pages,
        "issues": [] if valid else ["No valid INT./EXT. scene headings found."],
    }


def export_fdx_xml(fountain_text: str) -> str:
    """Convert Fountain screenplay text to Final Draft (.fdx) compatible XML."""
    root = ET.Element("FinalDraft", DocumentType="Script", Template="No", Version="5")
    content = ET.SubElement(root, "Content")

    for raw_line in fountain_text.splitlines():
        line = raw_line.strip()
        if not line or ":" in line and line.split(":", 1)[0] in {"Title", "Credit", "Author", "Draft date"}:
            continue
        if SCENE_HEADING_RE.match(line):
            p_type = "Scene Heading"
        elif line.isupper() and len(line) < 40:
            p_type = "Character"
        elif line.startswith("(") and line.endswith(")"):
            p_type = "Parenthetical"
        else:
            p_type = "Action"
        para = ET.SubElement(content, "Paragraph", Type=p_type)
        txt = ET.SubElement(para, "Text")
        txt.text = line

    return ET.tostring(root, encoding="unicode")
