"""Core application logic for azure-cost-optimizer."""

from __future__ import annotations

APP_NAME = 'azure-cost-optimizer'
TAGLINE = 'Scan Azure subscriptions for idle resources and right-size recommendations'
TARGET_AUDIENCE = 'UK Azure consultants & SMEs'
FEATURES = ['Scan subscription for idle/underutilized VMs', 'Right-size VM recommendations with cost savings', 'Reserved Instance / Savings Plan calculator', 'Export PDF report for clients', 'Tag-based resource grouping']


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
