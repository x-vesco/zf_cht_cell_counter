import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "create_zenodo_zip.py"
SPEC = importlib.util.spec_from_file_location("create_zenodo_zip", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class CreateZenodoZipTests(unittest.TestCase):
    def test_copies_only_triplets_into_configured_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            for name, content in (
                ("fish.tif", b"image"),
                ("fish.json", b"{}"),
                ("fish_seg.npy", b"mask"),
                ("ignore.txt", b"not published"),
            ):
                (source / name).write_bytes(content)
            config = root / "sources.json"
            config.write_text(
                json.dumps({"keyence": {split: [str(source)] for split in MODULE.SPLITS}}),
                encoding="utf-8",
            )
            output = root / "dataset.zip"

            count, digest = MODULE.create_archive(config, output)

            self.assertEqual(count, 3)
            self.assertEqual(len(digest), 64)
            self.assertTrue(output.with_suffix(".zip.sha256").is_file())
            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
            self.assertNotIn(f"{MODULE.ARCHIVE_ROOT}/keyence/train/ignore.txt", names)
            for split in MODULE.SPLITS:
                prefix = f"{MODULE.ARCHIVE_ROOT}/keyence/{split}/fish"
                self.assertIn(f"{prefix}.tif", names)
                self.assertIn(f"{prefix}.json", names)
                self.assertIn(f"{prefix}_seg.npy", names)

    def test_missing_companion_file_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            (source / "fish.png").write_bytes(b"image")
            config = root / "sources.json"
            config.write_text(
                json.dumps({"keyence": {"train": [str(source)]}}),
                encoding="utf-8",
            )

            with self.assertRaises(FileNotFoundError):
                MODULE.create_archive(config, root / "dataset.zip")


if __name__ == "__main__":
    unittest.main()
