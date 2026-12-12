import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from arithmos.core import load_profile


class Limit(unittest.TestCase):
    def test_reject_unsafe_limits(self):
        with TemporaryDirectory() as d:
            for value in ("true", "0", "10001", "-1"):
                p = Path(d) / "test.toml"
                p.write_text('profile="LOW"\ncases=' + value)
                with self.assertRaises(ValueError):
                    load_profile(p)
