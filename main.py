from model.bitmap_image import BitmapImage
from model.scene import Scene
from model.sprite import Sprite
from model.pixel_buffer import PixelBuffer
from terminal_view import TerminalView, RenderingMode

def draw_spectrum(
    width: int,
    height: int
) -> None:
    pixel_buffer = PixelBuffer.from_dimensions(width, height)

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
            pixel_buffer.set(x, y, (r, g, b))

    with TerminalView() as view:
        view.render(pixel_buffer)
        input("\nPress Enter to continue...")

def draw_bitmap(
    file_path: str
) -> None:
    bitmap_image = BitmapImage.from_file(file_path)
    pixel_buffer = PixelBuffer(pixel_array=bitmap_image.to_pixel_array())

    with TerminalView() as view:
        view.render(pixel_buffer)
        input("\nPress Enter to continue...")

def draw_scaled_bitmap(
    file_path: str,
    scale_factor: float,
    rendering_mode: RenderingMode = RenderingMode.HALF_BLOCK
) -> None:
    bitmap_image = BitmapImage.from_file(file_path)
    pixel_buffer = PixelBuffer(pixel_array=bitmap_image.to_pixel_array())

    with TerminalView() as view:
        view.set_mode(rendering_mode)
        view.render(pixel_buffer.scale(scale_factor))
        input("\nPress Enter to continue...")

def draw_sprite(
) -> None:
    background_image = BitmapImage.from_file("assets/10x10_grid.bmp")
    sprite_image = BitmapImage.from_file("assets/triangle.bmp")
    sprite = Sprite(sprite_image.to_pixel_dictionary(key_color=(255, 255, 255)))

    pixel_buffer = PixelBuffer(pixel_array=background_image.to_pixel_array())
    scene = Scene(background_pixel_buffer=pixel_buffer)
    placement_id = scene.add_sprite(sprite, 0, 0)

    with TerminalView() as view:
        view.render(scene.pixel_buffer)
        scene.move_sprite(placement_id, 1, 0)
        view.render(scene.pixel_buffer)
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    draw_spectrum(50, 50)
    draw_bitmap(file_path="assets/snail.bmp")
    draw_scaled_bitmap(file_path="assets/snail.bmp", scale_factor=0.5, rendering_mode=RenderingMode.DOUBLE_WIDTH)
    draw_sprite()
