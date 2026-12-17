"""Simple, explainable SEO checks. Each check returns (passed, message)."""

import json


def _check(ok, good, bad):
    return {"ok": bool(ok), "message": good if ok else bad}


def audit(p):
    """Run checks against a parsed PageParser and return (score, checks)."""
    desc = p.meta.get("description", "")
    h1 = [t for lvl, t in p.headings if lvl == 1]
    missing_alt = [src for src, alt in p.images if not alt]
    canonical = next((h for rel, h in p.links if rel == "canonical"), None)

    checks = {
        "title": _check(
            p.title and 10 <= len(p.title) <= 60,
            f"Title length is good ({len(p.title)} chars)",
            "Title is missing" if not p.title
            else f"Title is {len(p.title)} chars; aim for 10-60",
        ),
        "description": _check(
            desc and 50 <= len(desc) <= 160,
            f"Meta description length is good ({len(desc)} chars)",
            "Meta description is missing" if not desc
            else f"Meta description is {len(desc)} chars; aim for 50-160",
        ),
        "h1": _check(
            len(h1) == 1,
            "Exactly one <h1>",
            f"Found {len(h1)} <h1> elements; use exactly one",
        ),
        "lang": _check(p.lang, f"Language declared ({p.lang})", "<html lang> is missing"),
        "viewport": _check(p.has_viewport, "Viewport meta tag present", "Viewport meta tag is missing (not mobile-friendly)"),
        "canonical": _check(canonical, "Canonical URL present", "No canonical URL"),
        "open_graph": _check(
            {"og:title", "og:description", "og:image"} <= set(p.og),
            "Open Graph title, description and image present",
            "Open Graph is incomplete (need og:title, og:description, og:image)",
        ),
        "image_alt": _check(
            not missing_alt,
            "All images have alt text",
            f"{len(missing_alt)} image(s) are missing alt text",
        ),
        "structured_data": _check(
            bool(p.json_ld), "JSON-LD structured data present", "No JSON-LD structured data"
        ),
    }
    score = round(100 * sum(c["ok"] for c in checks.values()) / len(checks))
    return score, checks


def parse_json_ld(raw_blocks):
    out = []
    for raw in raw_blocks:
        try:
            out.append(json.loads(raw))
        except ValueError:
            continue
    return out
