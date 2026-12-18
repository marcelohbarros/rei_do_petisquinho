from pathlib import Path
from config import LEVELS_DIR, SLIDES_DIR, WORLDS
from slides import get_slide_paths


def get_world_dir(world_id: int) -> Path:
    for world in WORLDS:
        if world["id"] == world_id:
            return LEVELS_DIR / world["folder"]
    return LEVELS_DIR / str(world_id)


def get_world_slides_dir(world_id: int) -> Path:
    for world in WORLDS:
        if world["id"] == world_id:
            return SLIDES_DIR / world["folder"]
    return SLIDES_DIR / str(world_id)


def get_world_levels(world_id: int) -> list[int]:
    world_dir = get_world_dir(world_id)
    if not world_dir.is_dir():
        return []
    levels = [int(p.stem) for p in world_dir.glob("*.txt") if p.stem.isdigit()]
    return sorted(levels)


def get_worlds() -> list[dict]:
    """Return configured worlds plus any extra numeric levels/<N> folders on disk."""
    by_id: dict[int, dict] = {w["id"]: dict(w) for w in WORLDS}
    if LEVELS_DIR.is_dir():
        for entry in LEVELS_DIR.iterdir():
            if entry.is_dir() and entry.name.isdigit():
                wid = int(entry.name)
                if wid not in by_id:
                    by_id[wid] = {
                        "id": wid,
                        "name": f"World {wid}",
                        "folder": entry.name,
                    }
    return [by_id[wid] for wid in sorted(by_id)]


def get_world(world_id: int) -> dict:
    for world in get_worlds():
        if world["id"] == world_id:
            return world
    return {"id": world_id, "name": f"World {world_id}", "folder": str(world_id)}


def get_level_path(world_id: int, level_number: int) -> Path:
    return get_world_dir(world_id) / f"{level_number}.txt"


def get_all_world_levels() -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    for world in get_worlds():
        wid = world["id"]
        for lvl in get_world_levels(wid):
            pairs.append((wid, lvl))
    return pairs


def get_next_world_level(world_id: int, level_number: int) -> tuple[int, int] | None:
    """Return the next (world_id, level_number), advancing to the next world when a world ends."""
    current_levels = get_world_levels(world_id)
    for lvl in current_levels:
        if lvl > level_number:
            return (world_id, lvl)

    for world in get_worlds():
        wid = world["id"]
        if wid > world_id:
            next_levels = get_world_levels(wid)
            if next_levels:
                return (wid, next_levels[0])
    return None


def get_world_slides(world_id: int) -> list[Path]:
    """Return intro slides for a world from assets/slides/<N>/."""
    world_slides_dir = get_world_slides_dir(world_id)
    slides = get_slide_paths(world_slides_dir)
    if slides:
        return slides
    if world_id == 1:
        return get_slide_paths(SLIDES_DIR)
    return []
