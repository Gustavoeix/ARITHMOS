import importlib
import pkgutil
import unittest
from pathlib import Path
from arithmos import modules, core


class Layout(unittest.TestCase):
    def test_interfaces(self):
        found = list(pkgutil.iter_modules(modules.__path__))
        self.assertEqual(len(found), 20)
        for item in found:
            module = importlib.import_module("arithmos.modules." + item.name)
            for name in module.__all__:
                self.assertTrue(callable(getattr(module, name)))

    def test_config(self):
        for file in (Path(__file__).resolve().parents[2] / "configs").glob("*.toml"):
            self.assertEqual(
                file.read_bytes(), Path(core.__file__).with_name(file.name).read_bytes()
            )
        self.assertEqual(core.PROFILES[core.DEFAULT_PROFILE], 32)
