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

def render_to_terminal(
    pixel_buffer: PixelBuffer
) -> None:
    """
    Converts the RGB values of the pixel buffer into colored characters that get printed to the terminal.

    Two vertical pixels in the buffer are combined into one half block (below) character to double the vertical resolution.
    The background of the character uses the top pixels color.
    The foreground of the character uses the color of the pixel below.
    """
    rows = []
    for y in range(0, pixel_buffer.height, 2):
        row = ""
        for x in range(pixel_buffer.width):
            color = pixel_buffer.get(x, y)

            if y + 1 < pixel_buffer.height:
                color_below = pixel_buffer.get(x, y + 1)
            else:
                color_below = color

            row += rgb_ansi_bg(*color) + rgb_ansi_fg(*color_below) + "▄" + ANSI_RESET_SEQUENCE
        rows.append(row)
    print("\n".join(rows))
