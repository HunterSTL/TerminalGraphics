from bitmap_image import BitmapImage
from pixel_buffer import PixelBuffer
from terminal_view import TerminalView

def draw_spectrum(
    width: int,
    height: int
) -> None:
    buffer = PixelBuffer.from_dimensions(width, height)

    start_r, start_g, start_b = (255, 0, 0)
    end_r, end_g, end_b = (0, 0, 255)
    r3, g3, b3 = (0, 255, 0)

    for y in range(height):
        y_ratio = y / height
        for x in range(width):
            x_ratio = x / width
            r = int(end_r * x_ratio + start_r * (1 - x_ratio) + r3 * y_ratio)
            g = int(end_g * x_ratio + start_g * (1 - x_ratio) + g3 * y_ratio)
            b = int(end_b * x_ratio + start_b * (1 - x_ratio) + b3 * y_ratio)
            buffer.set(x, y, (r, g, b))

    view = TerminalView(buffer)
    view.render()

def draw_bitmap(
    file_path: str
) -> None:
    bitmap = BitmapImage.from_file(file_path)
    buffer = PixelBuffer(pixel_array=bitmap.to_pixel_array())
    view = TerminalView(buffer)
    view.render()

if __name__ == "__main__":
    #draw_spectrum(100, 100)
    draw_bitmap(file_path="assets/snail.bmp")
