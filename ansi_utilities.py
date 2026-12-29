ANSI_RESET_BG_COLOR = "\033[49m"
ANSI_RESET_FG_COLOR = "\033[39m"
ANSI_RESET_COLOR = ANSI_RESET_BG_COLOR + ANSI_RESET_FG_COLOR

ANSI_RESET_CURSOR = "\033[H"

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
