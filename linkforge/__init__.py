"""LinkForge - website intelligence for any URL."""

__version__ = "0.1.0"

from .analyzer import analyze_html, analyze_url  # noqa: E402

__all__ = ["analyze_html", "analyze_url"]
