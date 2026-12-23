"""Research & Web Search Engine — Online/offline concept, historical, scientific, and market research."""

from datetime import datetime, timezone
from typing import Any
import httpx


def search_web_and_archives(
    query: str,
    domain: str = "general",
    allow_network: bool = True,
    timeout_seconds: float = 3.0,
) -> dict[str, Any]:
    """Search Wikipedia / DuckDuckGo Instant Answer API when online, with structured offline fallback."""
    results: list[dict[str, str]] = []
    mode = "offline_fallback"

    if allow_network:
        try:
            resp = httpx.get(
                "https://en.wikipedia.org/api/rest_v1/page/summary/" + query.strip().replace(" ", "_"),
                timeout=timeout_seconds,
                headers={"User-Agent": "AQDI-Cinematica/1.0"},
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("extract"):
                    results.append({
                        "source": "Wikipedia",
                        "title": str(data.get("title", query)),
                        "summary": str(data["extract"]),
                        "url": str(data.get("content_urls", {}).get("desktop", {}).get("page", "")),
                    })
                    mode = "online_wikipedia"
        except Exception:
            pass

        if not results:
            try:
                ddg = httpx.get(
                    "https://api.duckduckgo.com/",
                    params={"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"},
                    timeout=timeout_seconds,
                )
                if ddg.status_code == 200:
                    data = ddg.json()
                    if data.get("AbstractText"):
                        results.append({
                            "source": "DuckDuckGo",
                            "title": str(data.get("Heading", query)),
                            "summary": str(data["AbstractText"]),
                            "url": str(data.get("AbstractURL", "")),
                        })
                        mode = "online_duckduckgo"
            except Exception:
                pass

    if not results:
        results.append({
            "source": "AQDI Local Research Dossier",
            "title": query,
            "summary": f"Offline research dossier initialized for '{query}' in domain '{domain}'. Verify primary historical/scientific citations before final lock.",
            "url": "",
        })

    return {
        "query": query,
        "domain": domain,
        "mode": mode,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "citations_count": len(results),
        "results": results,
    }


def build_research_dossier(topic: str, questions: list[str] | None = None, allow_network: bool = False) -> dict[str, Any]:
    """Compile a multi-question research dossier for a film production."""
    qs = questions or [topic]
    entries = [search_web_and_archives(q, allow_network=allow_network) for q in qs]
    return {
        "topic": topic,
        "entries": entries,
        "verified_by_human": False,
    }
