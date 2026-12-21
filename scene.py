from copy import deepcopy
from model.sprite import Sprite, SpritePlacement
from model.pixel_buffer import PixelBuffer


class Scene:
    """
    Represent a graphical scene consisting of a background and positioned sprites.

    Maintains an up-to-date pixel buffer containing the composed image.
    """
    def __init__(
        self,
        background_pixel_buffer: PixelBuffer
    ) -> None:
        self._background_pixel_buffer: PixelBuffer = background_pixel_buffer
        self._sprite_placements_by_id: dict[int, SpritePlacement] = {}
        self._last_sprite_placement_id: int = -1

        self.pixel_buffer: PixelBuffer = deepcopy(self._background_pixel_buffer)

    def set_background(
        self,
        background_pixel_buffer: PixelBuffer
    ) -> None:
        self._background_pixel_buffer: PixelBuffer = background_pixel_buffer
        self._compose()

    def add_sprite(
        self,
        sprite: Sprite,
        x: int,
        y: int
    ) -> int:
        self._last_sprite_placement_id += 1
        sprite_placement = SpritePlacement(
            id=self._last_sprite_placement_id,
            sprite=sprite,
            x=x,
            y=y
        )
        self._sprite_placements_by_id[self._last_sprite_placement_id] = sprite_placement
        self._compose()
        return self._last_sprite_placement_id

    def remove_sprite(
        self,
        placement_id: int
    ) -> None:
        self._sprite_placements_by_id.pop(placement_id)
        self._compose()

    def move_sprite(
        self,
        placement_id: int,
        dx: int,
        dy: int
    ) -> None:
        sprite_placement = self._sprite_placements_by_id[placement_id]
        sprite_placement.x += dx
        sprite_placement.y += dy
        self._compose()

    def _compose(
        self
    ) -> None:
        self.pixel_buffer = deepcopy(self._background_pixel_buffer)

        for sprite_placement in self._sprite_placements_by_id.values():
            for coordinates, color in sprite_placement.sprite.pixel_dictionary.items():
                x = sprite_placement.x + coordinates[0]
                y = sprite_placement.y + coordinates[1]

                if 0 <= x < self.pixel_buffer.width and 0 <= y < self.pixel_buffer.height:
                    self.pixel_buffer.set(x, y, color)
