import tempfile
import unittest
from pathlib import Path

from splitToImage import get_viewbox, parse_len_px


class SvgParsingTest(unittest.TestCase):
    def test_length_units_are_converted_to_css_pixels(self):
        self.assertAlmostEqual(parse_len_px("1in"), 96.0)
        self.assertAlmostEqual(parse_len_px("25.4mm"), 96.0)
        self.assertAlmostEqual(parse_len_px("72pt"), 96.0)

    def test_viewbox_is_read(self):
        with tempfile.TemporaryDirectory() as directory:
            svg = Path(directory) / "sample.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 300 400"/>', encoding="utf-8")
            self.assertEqual(get_viewbox(svg), (10.0, 20.0, 300.0, 400.0))

    def test_non_positive_viewbox_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            svg = Path(directory) / "invalid.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 100"/>', encoding="utf-8")
            with self.assertRaises(ValueError):
                get_viewbox(svg)


if __name__ == "__main__":
    unittest.main()
