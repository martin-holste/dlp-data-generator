"""Shared utilities for format templates."""

import hashlib
from datetime import date, timedelta

from src.models import Scene


def date_from_scene(scene: Scene) -> str:
    """Generate a deterministic date string based on the scene_id.

    Produces dates spread across 2023-2024 so documents don't all share
    the same hardcoded date. The result is reproducible for a given scene_id.
    """
    h = hashlib.sha256(scene.scene_id.encode()).hexdigest()
    day_offset = int(h[:8], 16) % 365
    base = date(2024, 1, 1)
    d = base - timedelta(days=day_offset)
    return d.strftime("%B %d, %Y")


def date_iso_from_scene(scene: Scene) -> str:
    """Generate a deterministic ISO date string (YYYY-MM-DD) from scene_id."""
    h = hashlib.sha256(scene.scene_id.encode()).hexdigest()
    day_offset = int(h[:8], 16) % 365
    base = date(2024, 1, 1)
    d = base - timedelta(days=day_offset)
    return d.isoformat()


def datetime_from_scene(scene: Scene) -> str:
    """Generate a deterministic ISO datetime string from scene_id."""
    h = hashlib.sha256(scene.scene_id.encode()).hexdigest()
    day_offset = int(h[:8], 16) % 365
    hour = int(h[8:10], 16) % 24
    minute = int(h[10:12], 16) % 60
    second = int(h[12:14], 16) % 60
    base = date(2024, 1, 1)
    d = base - timedelta(days=day_offset)
    return f"{d.isoformat()}T{hour:02d}:{minute:02d}:{second:02d}.000Z"


def strip_trailing_period(text: str) -> str:
    """Remove trailing period from text to avoid double-periods in templates."""
    return text.rstrip(".")
