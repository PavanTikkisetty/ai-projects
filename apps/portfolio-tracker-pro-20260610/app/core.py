"""Core application logic for portfolio-tracker-pro."""

from __future__ import annotations

APP_NAME = 'portfolio-tracker-pro'
TAGLINE = 'Personal portfolio tracker with UK tax reporting (CGT, ISA, dividends)'
TARGET_AUDIENCE = 'UK retail investors'
FEATURES = ['Multi-broker import (CSV, API where available)', 'Real-time UK stock prices (LSE)', 'Capital Gains Tax calculator (UK rates, bed & breakfasting)', 'ISA allowance tracker', 'Dividend tax calculator', 'Performance attribution']


def health() -> dict[str, str]:
    return {"status": "healthy", "app": APP_NAME, "version": "1.0.0"}


def feature_catalog() -> list[dict[str, str]]:
    return [{"id": f"feature-{idx}", "title": feature} for idx, feature in enumerate(FEATURES, start=1)]


def build_recommendation(input_text: str) -> dict[str, object]:
    """Return a deterministic recommendation packet for demos and tests."""
    cleaned = " ".join((input_text or "").split())
    risk = "low" if cleaned else "needs-input"
    return {
        "app": APP_NAME,
        "summary": cleaned or "Add real project data to generate recommendations.",
        "target": TARGET_AUDIENCE,
        "feature_count": len(FEATURES),
        "risk": risk,
        "next_steps": FEATURES[:3],
    }
