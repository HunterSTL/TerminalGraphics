from dataclasses import dataclass


@dataclass
class BitmapImage:
    """
    BMP Format:

    File header identifies the file and records the offset of the pixel array:

        Bytes		Description
        0-1		    header field, must be "BM" (42 4d)
        2-5		    size of the bmp file in bytes
        6-7		    reserved; must be zero
        8-9		    reserved; must be zero
        10-13		hexadecimal byte offset (i.e. starting address of the image data)

    DIB header records the image's dimensions, color depth, compression method and related properties:

        Bytes		Description
        14-17		size of the header in bytes
        18-21		bitmap width in pixels (signed integer, required to be positive)
        22-25		bitmap height in pixels (signed integer, must not be 0)
        26-27		number of color planes (must be 1)
        28-29		number of bits per pixel (i.e color depth)
        30-33		compression method
        34-37		image data size (size of raw bitmap data)
        38-41		intended horizontal resolution in pixels per meter (signed integer)
        42-45		intended vertical resolution in pixels per meter (signed integer)
        46-49		number of color table entries used by the bitmap
        50-53		number of color table entries considered important for display (or 0 if all are)

    Pixel array contains bytes in BGR order, padded to a multiple of four bytes for each image row, rows stored bottom-up (last image row first).
    """
    raw_bytes: bytes
    image_data: bytes

    file_size_bytes: int
    image_data_start_address: int
    header_size_bytes: int
    bitmap_width_px: int
    bitmap_height_px: int
    bits_per_pixel: int
    compression_method: int
    image_data_size_bytes: int
    intended_horizontal_resolution_px_per_m: int
    intended_vertical_resolution_px_per_m: int
    color_table_entries_count: int
    important_color_table_entries_count: int

    @classmethod
    def from_file(
        cls,
        file_path: str
    ) -> "BitmapImage":
        _file_extension = file_path.rsplit(".", maxsplit=1)[-1].lower()
        if _file_extension != "bmp":
            raise ValueError(f"BitmapImage - file read failed: unsupported file type (expected: \".bmp\", got: \".{_file_extension}\")")

        with open(file_path, "rb") as file:
            raw_bytes: bytes = file.read()

        #bytes 0-1 must contain "BM"
        _file_identifier = raw_bytes[0:2]
        if _file_identifier != b"BM":
            raise ValueError(f"BitmapImage - header decoding failed: invalid file identifier (expected: b\"BM\", got: \"{_file_identifier}\")")

        #bytes 2-5 contain the size of the bmp file in bytes
        file_size_bytes = int.from_bytes(raw_bytes[2:6], "little")

        #bytes 6-7 are reserved (must be 0)
        _reserved = int.from_bytes(raw_bytes[6:8], "little")
        if _reserved != 0:
            raise ValueError(f"BitmapImage - header decoding failed: invalid value in reserved bytes (expected: 0, got: {_reserved})")

        #bytes 8-9 are reserved (must be 0)
        _reserved = int.from_bytes(raw_bytes[8:10], "little")
        if _reserved != 0:
            raise ValueError(f"BitmapImage - header decoding failed: invalid value in reserved bytes (expected: 0, got: {_reserved})")

        #bytes 10-13 contain the starting address of the bitmap image data
        image_data_start_address = int.from_bytes(raw_bytes[10:14], "little")

        #bytes 14-17 contain the header size in bytes
        header_size_bytes = int.from_bytes(raw_bytes[14:18], "little")
        if header_size_bytes != 40:
            raise ValueError(f"BitmapImage - header decoding failed: unsupported header size (expected: 40, got: {header_size_bytes})")

        #bytes 18-21 contain the bitmap width in pixels (signed integer, must be positive)
        bitmap_width_px = int.from_bytes(raw_bytes[18:22], "little", signed=True)
        if bitmap_width_px <= 0:
            raise ValueError(f"BitmapImage - header decoding failed: invalid bitmap width (must be positive)")

        #bytes 22-25 contain the bitmap height in pixels (signed integer, must not be 0)
        bitmap_height_px = int.from_bytes(raw_bytes[22:26], "little", signed=True)
        if bitmap_height_px == 0:
            raise ValueError(f"BitmapImage - header decoding failed: invalid bitmap height (must not be 0)")
        elif bitmap_height_px < 0:
            raise ValueError(f"BitmapImage - header decoding failed: unsupported bitmap height (must be positive)")

        #bytes 26-27 contain the number of color planes (must be 1)
        _color_plane_count = int.from_bytes(raw_bytes[26:28], "little")
        if _color_plane_count != 1:
            raise ValueError(f"BitmapImage - header decoding failed: invalid number of color planes (expected: 1, got {_color_plane_count})")

        #bytes 28-29 contain the number of bits per pixel (color depth)
        bits_per_pixel = int.from_bytes(raw_bytes[28:30], "little")
        if bits_per_pixel != 24:
            raise ValueError(f"BitmapImage - header decoding failed: unsupported color depth (expected: 24 bits per pixel, got: {bits_per_pixel} bits per pixel)")

        #bytes 30-33 contain the compression method
        compression_method = int.from_bytes(raw_bytes[30:34], "little")
        if compression_method != 0:
            raise ValueError(f"BitmapImage - header decoding failed: compression is not supported")

        #bytes 34-37 contain the bitmap data size in bytes
        image_data_size_bytes = int.from_bytes(raw_bytes[34:38], "little")

        #bytes 38-41 contain the intended horizontal resolution in pixels per meter (signed integer)
        intended_horizontal_resolution_px_per_m = int.from_bytes(raw_bytes[38:42], "little", signed=True)

        #bytes 42-45 contain the intended vertical resolution in pixels per meter (signed integer)
        intended_vertical_resolution_px_per_m = int.from_bytes(raw_bytes[42:46], "little", signed=True)

        #bytes 46-49 contain the number of color table entries used by the bitmap
        color_table_entries_count = int.from_bytes(raw_bytes[46:50], "little")

        #bytes 50-53 contain the number of color table entries considered important for display (0 if all are)
        important_color_table_entries_count = int.from_bytes(raw_bytes[50:54], "little")

        image_data = raw_bytes[image_data_start_address:image_data_start_address + image_data_size_bytes]

        return cls(
            raw_bytes=raw_bytes,
            image_data=image_data,
            file_size_bytes=file_size_bytes,
            image_data_start_address=image_data_start_address,
            header_size_bytes=header_size_bytes,
            bitmap_width_px=bitmap_width_px,
            bitmap_height_px=bitmap_height_px,
            bits_per_pixel=bits_per_pixel,
            compression_method=compression_method,
            image_data_size_bytes=image_data_size_bytes,
            intended_horizontal_resolution_px_per_m=intended_horizontal_resolution_px_per_m,
            intended_vertical_resolution_px_per_m=intended_vertical_resolution_px_per_m,
            color_table_entries_count=color_table_entries_count,
            important_color_table_entries_count=important_color_table_entries_count
        )

    def to_pixel_array(
        self
    ) -> list[list[tuple[int, int, int]]]:
        """Convert the image into a 2-dimensional array of RGB values."""
        pixel_array = []
        for row_index in range(self.bitmap_height_px):
            pixel_row = []
            for column_index in range(self.bitmap_width_px):
                color = self._color_at(column_index, row_index)
                pixel_row.append(color)
            pixel_array.insert(0, pixel_row)    #image rows are stored bottom-up
        return pixel_array

    def to_pixel_dictionary(
        self,
        key_color: tuple[int, int, int] | None = None
    ) -> dict[tuple[int, int], tuple[int, int, int]]:
        """
        Convert the image into a dictionary of relative pixel coordinates and RGB colors.

        The top-leftmost pixel of the resulting sprite serves as the origin (0, 0). All coordinates are relative to this origin.
        If a key color is specified, pixels matching that color are excluded from the resulting dictionary, allowing transparency.
        """
        #identify visible pixels
        visible_pixels = {}
        for row_index in range(self.bitmap_height_px):
            for column_index in range(self.bitmap_width_px):
                color = self._color_at(column_index, row_index)

                if key_color and color == key_color:
                    continue

                visible_pixels[column_index, row_index] = color

        #determine bounding box of visible pixels
        min_column_index = self.bitmap_width_px - 1
        max_row_index = 0
        for column_index, row_index in visible_pixels.keys():
            min_column_index = min(min_column_index, column_index)
            max_row_index = max(max_row_index, row_index)

        #normalize coordinates (relative to the origin)
        pixel_dictionary = {}
        for indices, color in visible_pixels.items():
            relative_x = indices[0] - min_column_index
            relative_y = max_row_index - indices[1]
            pixel_dictionary[relative_x, relative_y] = color
        return pixel_dictionary

    def _color_at(
        self,
        column_index: int,
        row_index: int
    ) -> tuple[int, int, int]:
        bytes_per_pixel = self.bits_per_pixel // 8
        bytes_per_row = self.bitmap_width_px * bytes_per_pixel

        if bytes_per_row % 4 != 0:
            bytes_per_row += 4 - bytes_per_row % 4  #each image row is padded to a multiple of four bytes

        column_byte_offset = bytes_per_pixel * column_index
        row_byte_offset = bytes_per_row * row_index
        byte_offset = column_byte_offset + row_byte_offset

        b = self.image_data[byte_offset]
        g = self.image_data[byte_offset + 1]
        r = self.image_data[byte_offset + 2]
        return r, g, b
