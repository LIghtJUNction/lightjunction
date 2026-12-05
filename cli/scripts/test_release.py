"""Test validated ASMR version changes."""

import tempfile
import unittest
from pathlib import Path

import release

MANIFEST = """[package]
name = "lightjunction"
version = "0.1.0"

[build]
script = "./scripts/build-asmx"
"""


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.crate = Path(self.temporary.name)
        self.manifest = self.crate / "asmr.toml"
        self.manifest.write_text(MANIFEST)

    def test_bumps_have_semver_reset_behavior(self):
        for bump, expected in [
            ("none", "1.2.3"),
            ("patch", "1.2.4"),
            ("minor", "1.3.0"),
            ("major", "2.0.0"),
        ]:
            with self.subTest(bump=bump):
                self.assertEqual(release.next_version("1.2.3", bump, ""), expected)

    def test_custom_version_must_be_newer_stable_and_unambiguous(self):
        for custom in [
            "0.0.9",
            "0.1.0",
            "01.2.3",
            "0.2.0-rc.1",
            "v1.0.0",
            "1.2.3\n",
            "1.2.3;false",
        ]:
            with self.subTest(custom=custom), self.assertRaises(ValueError):
                release.next_version("0.1.0", "none", custom)
        with self.assertRaises(ValueError):
            release.next_version("0.1.0", "patch", "0.2.0")
        with self.assertRaises(ValueError):
            release.next_version(f"0.0.{2**64 - 1}", "patch", "")
        self.assertEqual(release.next_version("0.1.0", "none", "0.2.0"), "0.2.0")

    def test_manifest_version_changes_without_changing_build_configuration(self):
        self.assertEqual(release.prepare(self.crate, "minor"), ("0.2.0", True))
        self.assertEqual(self.manifest.read_text(), MANIFEST.replace('"0.1.0"', '"0.2.0"'))
        self.assertEqual(release.prepare(self.crate), ("0.2.0", False))

    def test_other_packages_are_rejected(self):
        other = MANIFEST.replace("lightjunction", "anything-else")
        self.manifest.write_text(other)
        with self.assertRaises(ValueError):
            release.prepare(self.crate, "patch")
        self.assertEqual(self.manifest.read_text(), other)


if __name__ == "__main__":
    unittest.main()
