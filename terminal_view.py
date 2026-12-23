from enum import Enum, auto
from model.pixel_buffer import PixelBuffer

ANSI_RESET_SEQUENCE = "\033[49m" + "\033[39m"   #bg and fg reset sequence

def rgb_ansi_bg(
    r: int,
    g: int,
    b: int
) -> str:
    """Return the ANSI escape sequence to set the terminal background to the given RGB color."""
    return f"\033[48;2;{r};{g};{b}m"

def rgb_ansi_fg(
    r: int,
    g: int,
    b: int
) -> str:
    """Return the ANSI escape sequence to set the terminal foreground to the given RGB color."""
    return f"\033[38;2;{r};{g};{b}m"


class RenderingMode(Enum):
    HALF_BLOCK = auto()
    DOUBLE_WIDTH = auto()


class TerminalView:
    """Renders pixel buffers in the terminal using a configurable rendering mode."""
    def __init__(
        self
    ) -> None:
        self._rendering_mode = RenderingMode.HALF_BLOCK

    def set_mode(
        self,
        rendering_mode: RenderingMode
    ) -> None:
        """Set the rendering mode used for subsequent frames."""
        self._rendering_mode = rendering_mode

    def render(
        self,
        pixel_buffer: PixelBuffer
    ) -> None:
        """Render the given pixel buffer using the currently selected mode."""
        match self._rendering_mode:
            case RenderingMode.HALF_BLOCK:
                self._render_half_block(pixel_buffer)
            case RenderingMode.DOUBLE_WIDTH:
                self._render_double_character(pixel_buffer)

    @staticmethod
    def _render_half_block(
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
                    character = rgb_ansi_bg(*color) + character
                    current_bg = color
                if color_below != current_fg:
                    character = rgb_ansi_fg(*color_below) + character
                    current_fg = color_below

                characters.append(character)
            rows.append("".join(characters) + ANSI_RESET_SEQUENCE)
        print("\n".join(rows))

    @staticmethod
    def _render_double_character(
        pixel_buffer: PixelBuffer
    ) -> None:
        """
        Convert the RGB values of the pixel buffer into colored characters that get printed to the terminal.

        Each pixels in the buffer is combined into two whitespace characters to preserve the aspect ratio.
        """
        width = pixel_buffer.width
        height = pixel_buffer.height
        rows = []
        for y in range(height):
            current_bg = None
            characters = []
            for x in range(width):
                color = pixel_buffer.get(x, y)

                character = "  "
                if color != current_bg:
                    character = rgb_ansi_bg(*color) + character
                    current_bg = color

                characters.append(rgb_ansi_bg(*color) + "  ")
            rows.append("".join(characters) + ANSI_RESET_SEQUENCE)
        print("\n".join(rows))
