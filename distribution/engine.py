"""Distribution Engine — Festivals, theatrical, streaming, and delivery specifications."""

from typing import Any


def build_distribution_plan(title: str, format_type: str = "short_film") -> dict[str, Any]:
    return {
        "title": title,
        "format": format_type,
        "channels": [
            {"channel": "Film Festivals", "deliverable": "2K/4K DCP + H.264 Screener", "status": "planned"},
            {"channel": "Streaming / OTT", "deliverable": "ProRes 422 HQ Mezzanine + SRT/VTT Captions", "status": "planned"},
            {"channel": "Web / Digital", "deliverable": "H.264 MP4 1080p/4K + AAC Stereo", "status": "planned"},
        ],
        "external_acceptance_confirmed": False,
    }
