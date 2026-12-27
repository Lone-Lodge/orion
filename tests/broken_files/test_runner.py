"""Orbit writes the .exe suffix on every host, including Linux."""
import unittest
from runner import EXE, ROOT


class ProbePathTest(unittest.TestCase):
    def test_orbit_output(self):
        self.assertEqual(EXE, ROOT / "build" / "broken_files_cli.exe")


if __name__ == "__main__":
    unittest.main()
