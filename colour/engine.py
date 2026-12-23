"""Colour & Mastering Engine — ACES / OpenColorIO pipeline metadata & master specs."""

from typing import Any


def build_colour_pipeline_spec(
    working_space: str = "ACEScg",
    output_transform: str = "Rec.709",
    hdr_enabled: bool = False,
) -> dict[str, Any]:
    return {
        "pipeline": "ACES 1.3 / OpenColorIO",
        "working_color_space": working_space,
        "output_display_transform": output_transform,
        "hdr_metadata": {"enabled": hdr_enabled, "standard": "SMPTE ST 2084 (PQ)" if hdr_enabled else "SDR"},
        "preserve_ungraded_source": True,
    }
