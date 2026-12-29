import argparse
import unittest
from unittest.mock import patch

from polyhaven8k.cli import bulk_download, build_parser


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


if __name__ == "__main__":
    unittest.main()
