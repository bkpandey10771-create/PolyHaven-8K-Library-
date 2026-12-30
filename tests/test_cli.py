import argparse
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polyhaven8k.cli import bulk_download, build_parser, load_download_manifest, save_download_manifest


class BulkDownloadValidationTests(unittest.TestCase):
    def test_negative_limit_is_rejected_before_catalog_fetch(self):
        args = argparse.Namespace(limit=-1)
        with patch("polyhaven8k.cli.get_assets") as get_assets:
            with self.assertRaisesRegex(ValueError, "--limit must be zero or greater"):
                bulk_download(args)
            get_assets.assert_not_called()

    def test_bulk_download_requires_confirmation_before_catalog_fetch(self):
        args = argparse.Namespace(limit=0, dry_run=False, confirm=False, type="all")
        with patch("polyhaven8k.cli.get_assets") as get_assets:
            with self.assertRaisesRegex(ValueError, "explicit confirmation"):
                bulk_download(args)
            get_assets.assert_not_called()

    def test_cli_parser_exposes_explicit_bulk_confirmation_flag(self):
        args = build_parser().parse_args(["bulk-download", "--dry-run"])
        self.assertFalse(args.confirm)
        confirmed = build_parser().parse_args(["bulk-download", "--confirm"])
        self.assertTrue(confirmed.confirm)

    def test_manifest_missing_returns_empty_structure(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = load_download_manifest(Path(directory) / "manifest.json")
        self.assertEqual(manifest, {"completed": {}, "failed": {}})

    def test_manifest_rejects_invalid_json_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Cannot read download manifest"):
                load_download_manifest(path)

    def test_manifest_rejects_invalid_utf8_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_bytes(b"\\xff\\xfe")
            with self.assertRaisesRegex(RuntimeError, "Cannot read download manifest"):
                load_download_manifest(path)

    def test_manifest_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Invalid download manifest"):
                load_download_manifest(path)

    def test_manifest_rejects_wrong_structure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text('{"completed": []}', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Invalid download manifest"):
                load_download_manifest(path)

    def test_manifest_save_is_readable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            expected = {"completed": {"asset": {"files": 1}}, "failed": {}}
            save_download_manifest(path, expected)
            self.assertEqual(load_download_manifest(path), expected)
            self.assertFalse(path.with_name(path.name + ".tmp").exists())


if __name__ == "__main__":
    unittest.main()
