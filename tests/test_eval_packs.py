"""The evaluation runner accepts every pack in packs.json, not only the built-in three."""
import json
import tempfile
import unittest
from pathlib import Path

from evals.core import ROOT, pack_names, profile_path


class EvalPackTests(unittest.TestCase):
    def test_every_registered_pack_resolves_a_profile(self):
        registry = json.loads((ROOT / "packs.json").read_text(encoding="utf-8"))
        for pack in registry["packs"]:
            manifest = json.loads((ROOT / pack["manifest"]).read_text(encoding="utf-8"))
            name = manifest["profiles"][0]["name"]
            with self.subTest(pack=pack["name"], profile=name):
                self.assertEqual(profile_path(ROOT, name), (ROOT / pack["path"] / "profiles" / name).resolve())

    def test_unknown_prefix_and_path_tricks_are_refused(self):
        for bad in ("wear-assistant", "nopack-profile", "property-../agency-orchestrator", "agency-x/../../etc"):
            with self.subTest(name=bad), self.assertRaises(ValueError):
                profile_path(ROOT, bad)

    def test_without_a_registry_the_built_in_packs_remain(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(pack_names(Path(tmp)), {"agency", "council", "academy"})


if __name__ == "__main__":
    unittest.main()
