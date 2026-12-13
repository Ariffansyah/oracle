import pytest
from io import BytesIO
from PIL import Image

# Import the ImagesPipeline class directly without invoking its complex initializer.
# The convert_image method does not depend on any instance attributes, so a plain
# instance created via __new__ is sufficient for testing.
from scrapy.pipelines.images import ImagesPipeline


def _make_pipeline():
    """Create a minimal ImagesPipeline instance without running its __init__.

    The real ImagesPipeline expects a Scrapy crawler and settings, but the
    ``convert_image`` method only uses the ``self`` reference for no state.
    ``__new__`` bypasses the constructor, giving us a lightweight object.
    """
    return ImagesPipeline.__new__(ImagesPipeline)


def test_convert_image_png_rgba_branch():
    """Exercise the branch that handles PNG images with an RGBA mode.

    The original code created a white background and converted the image to
    RGB. The test verifies that the returned image is indeed in RGB mode and
    that a JPEG buffer is produced.
    """
    # Create a transparent RGBA image and pretend it came from a PNG file.
    img = Image.new('RGBA', (10, 10), (0, 0, 0, 0))
    img.format = 'PNG'

    pipeline = _make_pipeline()
    result_img, buf = pipeline.convert_image(img)

    # The conversion should have produced an RGB image.
    assert result_img.mode == 'RGB'
    # The buffer should contain JPEG data (starts with the JPEG magic bytes).
    assert isinstance(buf, BytesIO)
    buf.seek(0)
    assert buf.read(2) == b'\xff\xd8'


def test_convert_image_palette_mode_branch():
    """Exercise the ``elif image.mode != 'RGB'`` branch (previously handled ``'P'``).

    A palette‑based image (mode ``'P'``) should be converted to RGB.
    """
    # Create a simple palette image.
    img = Image.new('P', (8, 8))
    img.putpalette([0, 0, 0, 255, 255, 255] * 128)  # black and white palette
    img.format = 'GIF'

    pipeline = _make_pipeline()
    result_img, buf = pipeline.convert_image(img)

    assert result_img.mode == 'RGB'
    buf.seek(0)
    assert buf.read(2) == b'\xff\xd8'


def test_convert_image_thumbnail_resizing():
    """Exercise the optional ``size`` argument that triggers thumbnail creation.

    The image should be resized to fit within the requested dimensions while
    preserving aspect ratio.
    """
    original_size = (100, 80)
    target_size = (50, 50)
    img = Image.new('RGB', original_size, (123, 222, 111))
    img.format = 'JPEG'

    pipeline = _make_pipeline()
    result_img, buf = pipeline.convert_image(img, size=target_size)

    # The resulting image must not exceed the target dimensions.
    assert result_img.size[0] <= target_size[0]
    assert result_img.size[1] <= target_size[1]
    # Verify that a JPEG buffer was produced.
    buf.seek(0)
    assert buf.read(2) == b'\xff\xd8'
