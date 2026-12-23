"""Deep computational skill implementations across cinematography, sound, editing, and finance."""

import math
from typing import Any


def compute_skill_domain_result(skill_slug: str, inputs: dict[str, Any]) -> dict[str, Any] | None:
    """Return specialized deterministic calculations for computational filmmaking skills."""
    # Optics: Depth of Field, Focal Length, Hyperfocal Distance
    if skill_slug in {"depth-of-field-planning", "focal-length-planning", "lens-selection"}:
        focal_mm = float(inputs.get("focal_mm", 50.0))
        aperture = float(inputs.get("f_stop", 2.8))
        distance_m = float(inputs.get("subject_distance_m", 3.0))
        coc_mm = float(inputs.get("coc_mm", 0.03))  # Super35 / Full-frame approx
        sensor_w_mm = float(inputs.get("sensor_width_mm", 36.0))

        hyperfocal_m = ((focal_mm ** 2) / (aperture * coc_mm) + focal_mm) / 1000.0
        dist_mm = distance_m * 1000.0
        h_mm = hyperfocal_m * 1000.0
        near_mm = (dist_mm * (h_mm - focal_mm)) / (h_mm + dist_mm - 2 * focal_mm)
        far_denom = h_mm - dist_mm
        far_m = round((dist_mm * (h_mm - focal_mm)) / (far_denom * 1000.0), 3) if far_denom > 0 else float("inf")
        hfov_deg = round(2.0 * math.degrees(math.atan(sensor_w_mm / (2.0 * focal_mm))), 2)

        return {
            "status": "completed",
            "skill_slug": skill_slug,
            "computational_engine": "optics_v1",
            "result": {
                "focal_mm": focal_mm,
                "f_stop": aperture,
                "subject_distance_m": distance_m,
                "hyperfocal_m": round(hyperfocal_m, 3),
                "near_focus_m": round(near_mm / 1000.0, 3),
                "far_focus_m": far_m,
                "horizontal_fov_deg": hfov_deg,
            },
        }

    # Screenwriting: Pacing & Runtime Estimation
    if skill_slug in {"narrative-pacing", "screenplay-formatting", "runtime-verification"}:
        pages = float(inputs.get("pages", 12.0))
        words = int(inputs.get("words", int(pages * 180)))
        est_minutes = round(pages * 1.0, 1)
        return {
            "status": "completed",
            "skill_slug": skill_slug,
            "computational_engine": "script_timing_v1",
            "result": {
                "pages": pages,
                "words": words,
                "estimated_runtime_min": est_minutes,
                "pacing_words_per_page": round(words / max(1.0, pages), 1),
            },
        }

    # Finance: Tax Incentive & Co-Production Estimation
    if skill_slug in {"film-tax-incentive-research", "revenue-projection-modelling"}:
        spend = float(inputs.get("qualified_spend", 1000000.0))
        rebate_pct = float(inputs.get("rebate_pct", 25.0))
        currency = str(inputs.get("currency", "INR"))
        rebate = round(spend * (rebate_pct / 100.0), 2)
        return {
            "status": "completed",
            "skill_slug": skill_slug,
            "is_estimate": True,
            "computational_engine": "finance_model_v1",
            "result": {
                "currency": currency,
                "qualified_spend": spend,
                "rebate_pct": rebate_pct,
                "estimated_rebate": rebate,
                "net_cost_after_rebate": round(spend - rebate, 2),
            },
        }

    return None
