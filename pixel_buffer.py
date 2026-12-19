from dataclasses import dataclass


@dataclass
class PixelBuffer:
    """
    Stores a 2-dimensional array of RGB values and provides coordinate-based pixel access.

    The origin (0, 0) is at the top-left, with X increasing rightward and Y downward.
    """
    pixel_array: list[list[tuple[int, int, int]]]

    def __post_init__(
        self
    ) -> None:
        if not self.pixel_array or not self.pixel_array[0]:
            raise ValueError("PixelBuffer - validation failed: pixel array must not be empty")

        if any(len(row) != self.width for row in self.pixel_array):
            raise ValueError("PixelBuffer - validation failed: all rows must have the same width")

    @property
    def width(
        self
    ) -> int:
        return len(self.pixel_array[0])

    @property
    def height(
        self
    ) -> int:
        return len(self.pixel_array)

    @classmethod
    def from_dimensions(
        cls,
        width: int,
        height: int,
        color: tuple[int, int, int] = (0, 0, 0)
    ) -> "PixelBuffer":
        return cls([[color for _ in range(width)] for _ in range(height)])

    def set(
        self,
        x: int,
        y: int,
        color: tuple[int, int, int]
    ) -> None:
        self.pixel_array[y][x] = color

    def get(
        self,
        x: int,
        y: int
    ) -> tuple[int, int, int]:
        return self.pixel_array[y][x]

    def clear(
        self
    ) -> None:
        self.pixel_array = PixelBuffer.from_dimensions(self.width, self.height).pixel_array
