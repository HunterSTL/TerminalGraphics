ANSI_RESET_BG_COLOR = "\033[49m"
ANSI_RESET_FG_COLOR = "\033[39m"
ANSI_RESET_COLOR = ANSI_RESET_BG_COLOR + ANSI_RESET_FG_COLOR

ANSI_RESET_CURSOR = "\033[H"
ANSI_ENABLE_CURSOR = "\033[?25h"
ANSI_DISABLE_CURSOR = "\033[?25l"

ANSI_ENABLE_ALTERNATIVE_SCREEN = "\033[?1049h"
ANSI_DISABLE_ALTERNATIVE_SCREEN = "\033[?1049l"

ANSI_RESET_FORMATTING = "\033[0m"

def ansi_set_bg(
    r: int,
    g: int,
    b: int
) -> str:
    """Return the ANSI escape sequence to set the terminal background to the given RGB color."""
    return f"\033[48;2;{r};{g};{b}m"

def ansi_set_fg(
    r: int,
    g: int,
    b: int
) -> str:
    """Return the ANSI escape sequence to set the terminal foreground to the given RGB color."""
    return f"\033[38;2;{r};{g};{b}m"

def ansi_move_cursor_to(
    row: int,
    column: int
) -> str:
    """Return the ANSI escape sequence to move the cursor to the specified position in screen-coordinates (0-based)."""
    return f"\033[{row + 1};{column + 1}H"
