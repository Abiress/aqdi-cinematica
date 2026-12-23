"""Multi-Platform Release Connectors — YouTube, Vimeo, Instagram Reels, TikTok, OTT/Streaming, FilmFreeway."""

import os
from typing import Any


RELEASE_PLATFORMS: dict[str, dict[str, Any]] = {
    "youtube": {
        "name": "YouTube",
        "auth_env": "YOUTUBE_ACCESS_TOKEN",
        "video_spec": "H.264/H.265 MP4, 16:9 (1080p/4K), AAC Stereo 48kHz, -14 LUFS",
        "supports_chapters": True,
        "supports_captions": ["srt", "vtt"],
    },
    "vimeo": {
        "name": "Vimeo",
        "auth_env": "VIMEO_ACCESS_TOKEN",
        "video_spec": "H.264/ProRes 422, 1080p/4K, AAC/PCM 48kHz",
        "supports_chapters": True,
        "supports_captions": ["vtt", "srt"],
    },
    "instagram_reels": {
        "name": "Instagram Reels",
        "auth_env": "INSTAGRAM_ACCESS_TOKEN",
        "video_spec": "H.264 MP4, 9:16 Vertical (1080x1920), max 90s/15m, AAC Stereo",
        "supports_chapters": False,
        "supports_captions": ["srt"],
    },
    "tiktok": {
        "name": "TikTok",
        "auth_env": "TIKTOK_ACCESS_TOKEN",
        "video_spec": "H.264 MP4, 9:16 Vertical (1080x1920), AAC Stereo",
        "supports_chapters": False,
        "supports_captions": ["srt"],
    },
    "ott_streaming": {
        "name": "OTT / Streaming (MUBI, Prime, Netflix Specs)",
        "auth_env": "",
        "video_spec": "IMF Package / Apple ProRes 422 HQ, 24fps, 5.1 + Stereo, EBU R128 -23/-24 LUFS",
        "supports_chapters": False,
        "supports_captions": ["ttml", "srt"],
    },
    "filmfreeway": {
        "name": "FilmFreeway / Festival Circuit",
        "auth_env": "",
        "video_spec": "2K/4K Unencrypted SMPTE DCP + H.264 Screener",
        "supports_chapters": False,
        "supports_captions": ["srt"],
    },
}


def list_release_platforms() -> list[dict[str, Any]]:
    """Return all supported release platforms and whether OAuth/API credentials are configured in env."""
    items: list[dict[str, Any]] = []
    for pid, spec in RELEASE_PLATFORMS.items():
        env_var = spec["auth_env"]
        items.append({
            "platform_id": pid,
            "name": spec["name"],
            "video_spec": spec["video_spec"],
            "credentials_configured": bool(os.environ.get(env_var, "").strip()) if env_var else False,
            "auth_env_var": env_var or None,
        })
    return items


def prepare_platform_release(
    platform_id: str,
    title: str,
    description: str,
    tags: list[str] | None = None,
    qc_passed: bool = False,
    human_approved: bool = False,
    privacy_status: str = "private",
) -> dict[str, Any]:
    """Build a platform-specific release payload (e.g. YouTube Data API v3 snippet/status) with human approval gating."""
    if platform_id not in RELEASE_PLATFORMS:
        raise ValueError(f"Unsupported release platform '{platform_id}'")

    spec = RELEASE_PLATFORMS[platform_id]
    env_var = spec["auth_env"]
    has_creds = bool(os.environ.get(env_var, "").strip()) if env_var else False
    can_publish = qc_passed and human_approved and has_creds

    payload: dict[str, Any] = {
        "platform_id": platform_id,
        "platform_name": spec["name"],
        "required_spec": spec["video_spec"],
        "qc_passed": qc_passed,
        "human_approved": human_approved,
        "credentials_configured": has_creds,
        "ready_to_publish": can_publish,
        "published": False,
        "status": "READY_TO_PUBLISH" if can_publish else "PREPARED_PENDING_APPROVAL_OR_QC",
    }

    if platform_id == "youtube":
        payload["youtube_api_payload"] = {
            "snippet": {
                "title": title[:100],
                "description": description,
                "tags": tags or ["AQDI CINEMATICA", "Short Film", "Cinema"],
                "categoryId": "1",  # Film & Animation
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": False,
            },
        }
    else:
        payload["release_metadata"] = {
            "title": title,
            "description": description,
            "tags": tags or [],
        }

    return payload
