from enum import Enum, auto
from shutil import get_terminal_size

from ansi_utilities import (
    ANSI_RESET_COLOR,
    ANSI_RESET_CURSOR,
    ANSI_ENABLE_CURSOR,
    ANSI_DISABLE_CURSOR,
    ANSI_ENABLE_ALTERNATIVE_SCREEN,
    ANSI_DISABLE_ALTERNATIVE_SCREEN,
    ANSI_RESET_FORMATTING,
    ansi_set_bg,
    ansi_set_fg,
    ansi_move_cursor_to
)
from model.pixel_buffer import PixelBuffer


class RenderingMode(Enum):
    """Defines supported rendering modes for TerminalView."""
    HALF_BLOCK = auto()
    DOUBLE_WIDTH = auto()


class TerminalView:
    """Renders pixel buffers in the terminal using a configurable rendering mode."""
    def __init__(
        self
    ) -> None:
        self._rendering_mode: RenderingMode = RenderingMode.HALF_BLOCK
        self._old_pixel_buffer: PixelBuffer | None = None

    def __enter__(
        self
    ) -> "TerminalView":
        self.open()
        return self

    def __exit__(
        self,
        exc_type: object | None,
        exc_val: object | None,
        exc_tb: object | None
    ) -> bool:
        self.close()
        return False

    def open(
        self
    ) -> None:
        """Enable the alternative screen buffer for terminal output and disable the cursor."""
        self._old_pixel_buffer = None
        print(ANSI_ENABLE_ALTERNATIVE_SCREEN + ANSI_DISABLE_CURSOR, end="", flush=True)

    def close(
        self
    ) -> None:
        """Reset terminal formatting, disable the alternative screen buffer and enable the cursor."""
        self._old_pixel_buffer = None
        print(ANSI_RESET_FORMATTING + ANSI_ENABLE_CURSOR + ANSI_DISABLE_ALTERNATIVE_SCREEN, end="", flush=True)

    def set_mode(
        self,
        rendering_mode: RenderingMode
    ) -> None:
        """Set the rendering mode used for subsequent frames."""
        if rendering_mode == self._rendering_mode:
            return

        self._rendering_mode = rendering_mode
        self._old_pixel_buffer = None

    def render(
        self,
        pixel_buffer: PixelBuffer
    ) -> None:
        """Render the given pixel buffer using the current rendering mode."""
        if self._old_pixel_buffer is not None:
            if pixel_buffer.width != self._old_pixel_buffer.width or pixel_buffer.height != self._old_pixel_buffer.height:
                self._old_pixel_buffer = None

        self._validate_terminal_size(pixel_buffer)

        match self._rendering_mode:
            case RenderingMode.HALF_BLOCK:
                self._render_half_block(pixel_buffer)
            case RenderingMode.DOUBLE_WIDTH:
                self._render_double_character(pixel_buffer)

        self._old_pixel_buffer = pixel_buffer

    def _render_half_block(
        self,
        pixel_buffer: PixelBuffer
    ) -> None:
        """
        Convert the RGB values of the pixel buffer into colored characters that get printed to the terminal.

        Two vertical pixels in the buffer are combined into one half block (below) character to double the vertical resolution.
        The background of the character uses the top pixels color.
        The foreground of the character uses the color of the pixel below.
        """
        width = pixel_buffer.width
        height = pixel_buffer.height

        if self._old_pixel_buffer is None:
            rows = []
            for y in range(0, height, 2):
                current_bg = None
                current_fg = None

                characters = []
                for x in range(width):
                    color = pixel_buffer.get(x, y)

                    if y + 1 < height:
                        color_below = pixel_buffer.get(x, y + 1)
                    else:
                        color_below = color

                    character = "▄"
                    if color != current_bg:
                        character = ansi_set_bg(*color) + character
                        current_bg = color
                    if color_below != current_fg:
                        character = ansi_set_fg(*color_below) + character
                        current_fg = color_below

                    characters.append(character)
                rows.append("".join(characters) + ANSI_RESET_COLOR)
            print(ANSI_RESET_CURSOR + "\n".join(rows), end="", flush=True)
        else:
            changed_pixels = self._get_changed_pixels(pixel_buffer)
            updates = []
            for coordinates, color in changed_pixels.items():
                column, row = coordinates

                if row % 2 == 0:
                    color_below = pixel_buffer.get(column, row + 1) if row + 1 < height else color
                    character = ansi_set_bg(*color) + ansi_set_fg(*color_below) + "▄"
                elif (column, row - 1) in changed_pixels:
                    continue    #prevents redundant updates if the pixel above also changed
                else:
                    color_above = pixel_buffer.get(column, row - 1)
                    character = ansi_set_bg(*color_above) + ansi_set_fg(*color) + "▄"

                updates.append(ansi_move_cursor_to(row // 2, column) + character)
            print("".join(updates) + ANSI_RESET_COLOR, end="", flush=True)

    def _render_double_character(
        self,
        pixel_buffer: PixelBuffer
    ) -> None:
        """
        Convert the RGB values of the pixel buffer into colored characters that get printed to the terminal.

        Each pixel in the buffer is combined into two whitespace characters to preserve the aspect ratio.
        """
        width = pixel_buffer.width
        height = pixel_buffer.height

        if self._old_pixel_buffer is None:
            rows = []
            for y in range(height):
                current_bg = None
                characters = []
                for x in range(width):
                    color = pixel_buffer.get(x, y)

                    character = "  "
                    if color != current_bg:
                        character = ansi_set_bg(*color) + character
                        current_bg = color

                    characters.append(character)
                rows.append("".join(characters) + ANSI_RESET_COLOR)
            print(ANSI_RESET_CURSOR + "\n".join(rows), end="", flush=True)
        else:
            changed_pixels = self._get_changed_pixels(pixel_buffer)
            updates = []
            for coordinates, color in changed_pixels.items():
                column, row = coordinates
                character = ansi_set_bg(*color) + "  "
                updates.append(ansi_move_cursor_to(row, column * 2) + character)
            print("".join(updates) + ANSI_RESET_COLOR, end="", flush=True)

    def _get_changed_pixels(
        self,
        pixel_buffer: PixelBuffer
    ) -> dict[tuple[int, int], tuple[int, int, int]]:
        """Compare the current frame with the previous one and return a dictionary of pixel coordinates and their new color for every changed pixel."""
        width = pixel_buffer.width
        height = pixel_buffer.height

        changed_pixels = {}
        for y in range(height):
            for x in range(width):
                color = pixel_buffer.get(x, y)
                old_color = self._old_pixel_buffer.get(x, y)

                if color != old_color:
                    changed_pixels[(x, y)] = color
        return changed_pixels

    def _validate_terminal_size(
        self,
        pixel_buffer: PixelBuffer
    ) -> None:
        """Ensure the terminal viewport is large enough to render the given pixel buffer."""
        columns, rows = get_terminal_size()

        match self._rendering_mode:
            case RenderingMode.HALF_BLOCK:
                required_columns = pixel_buffer.width
                required_rows = (pixel_buffer.height + 1) // 2
            case RenderingMode.DOUBLE_WIDTH:
                required_columns = pixel_buffer.width * 2
                required_rows = pixel_buffer.height

        if required_columns > columns or required_rows > rows:
            raise ValueError(f"TerminalView - terminal size validation failed: Terminal viewport too small (required: {required_columns}x{required_rows}, available: {columns}x{rows})")
