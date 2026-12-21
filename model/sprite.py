from dataclasses import dataclass


@dataclass
class Sprite:
    """Store RGB colors keyed by coordinates relative to the sprite's top-leftmost pixel."""
    pixel_dictionary: dict[tuple[int, int], tuple[int, int, int]]


@dataclass
class SpritePlacement:
    """Assosciates a sprite with a unique placement ID and screenposition."""
    id: int
    sprite: Sprite
    x: int
    y: int
