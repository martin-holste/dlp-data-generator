import yaml
from pathlib import Path

from src.models import Scene


def load_scene(path: Path) -> Scene:
    """Load a single scene YAML file."""
    with open(path) as f:
        data = yaml.safe_load(f)
    return Scene(**data)


def load_scenes_for_category(scenes_dir: str, category: str) -> list[Scene]:
    """Load all scenes for a given category."""
    category_dir = Path(scenes_dir) / category
    if not category_dir.exists():
        return []
    scenes = []
    for path in sorted(category_dir.glob("*.yaml")):
        scenes.append(load_scene(path))
    return scenes


def load_all_scenes(scenes_dir: str) -> dict[str, list[Scene]]:
    """Load all scenes, organized by category."""
    result = {}
    scenes_path = Path(scenes_dir)
    for category_dir in sorted(scenes_path.iterdir()):
        if category_dir.is_dir():
            scenes = load_scenes_for_category(scenes_dir, category_dir.name)
            if scenes:
                result[category_dir.name] = scenes
    return result
