import unittest
from unittest.mock import patch, MagicMock

from sphinxcontrib.docx.writer import get_image_size


class ImageTests(unittest.TestCase):
    def image(self, dpi):
        image = MagicMock()
        image.__enter__.return_value = image
        image.info = {'dpi': dpi}
        image.size = (100, 200)
        return image

    def test_scalar_dpi(self):
        with patch('sphinxcontrib.docx.writer.Image.open', return_value=self.image(100)):
            self.assertEqual(get_image_size('image'), (2.54, 5.08))

    def test_invalid_dpi_is_rejected(self):
        for dpi in [(0, 72), (-1, 72), (72, 0)]:
            with patch('sphinxcontrib.docx.writer.Image.open', return_value=self.image(dpi)):
                with self.assertRaisesRegex(RuntimeError, 'DPI'):
                    get_image_size('image')
