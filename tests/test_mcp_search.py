import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polyhaven8k.mcp_server import _search_assets_impl


class MCPSearchTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = {
            "stone_wall": {"name": "Stone Wall", "type": "textures", "category": "stone",
                           "tags": ["wall", "rough"], "download_count": 12},
            "wood_floor": {"name": "Wood Floor", "type": "textures", "category": "wood",
                           "tags": ["floor", "oak"], "download_count": 30},
            "forest": {"name": "Forest", "type": "hdris", "category": "outdoor",
                       "tags": ["trees"], "download_count": 5},
        }

    @patch("polyhaven8k.mcp_server.get_assets")
    @patch("polyhaven8k.mcp_server.api_search")
    def test_semantic_search_keeps_ranked_matches(self, search, assets):
        assets.return_value = self.catalogue
        search.return_value = {"results": ["wood_floor", "stone_wall"]}
        result = _search_assets_impl("wood", asset_type="textures")
        self.assertEqual([item["id"] for item in result], ["wood_floor", "stone_wall"])

    @patch("polyhaven8k.mcp_server.get_assets")
    @patch("polyhaven8k.mcp_server.api_search")
    def test_semantic_search_does_not_return_entire_catalogue_on_empty_results(self, search, assets):
        assets.return_value = self.catalogue
        search.return_value = {"results": []}
        self.assertEqual(_search_assets_impl("unmatched"), [])

    @patch("polyhaven8k.mcp_server.get_assets")
    def test_category_and_tag_filters_apply_without_query(self, assets):
        assets.return_value = self.catalogue
        result = _search_assets_impl(category="wood", tag="oak")
        self.assertEqual([item["id"] for item in result], ["wood_floor"])

    @patch("polyhaven8k.mcp_server.get_assets")
    def test_popular_sort(self, assets):
        assets.return_value = self.catalogue
        result = _search_assets_impl(sort="popular")
        self.assertEqual([item["id"] for item in result], ["wood_floor", "stone_wall", "forest"])

    @patch("polyhaven8k.mcp_server.get_assets")
    def test_bulk_download_rejects_negative_limit_before_catalog_fetch(self, assets):
        from polyhaven8k.mcp_server import bulk_download_assets
        with self.assertRaisesRegex(ValueError, "limit must be zero or greater"):
            bulk_download_assets(limit=-1)
        assets.assert_not_called()

    @patch("polyhaven8k.mcp_server.download_asset_cli", return_value=(2, 4096))
    @patch("polyhaven8k.mcp_server.get_assets", return_value={"asset_a": {"name": "Asset A"}})
    def test_bulk_download_clears_old_failure_after_success(self, assets, download):
        from polyhaven8k.mcp_server import bulk_download_assets
        with tempfile.TemporaryDirectory() as directory:
            manifest_path = Path(directory) / "polyhaven-download-manifest.json"
            manifest_path.write_text(
                '{"completed": {}, "failed": {"asset_a": "temporary network error"}}',
                encoding="utf-8",
            )
            result = bulk_download_assets(
                output_directory=directory, confirm_large_download=True
            )
            self.assertEqual(result["completed"], 1)
            self.assertEqual(result["failed"], 0)
            download.assert_called_once_with("asset_a", directory, False)

    def test_invalid_arguments_rejected(self):
        with self.assertRaises(ValueError):
            _search_assets_impl(asset_type="audio")
        with self.assertRaises(ValueError):
            _search_assets_impl(limit=0)
        with self.assertRaises(ValueError):
            _search_assets_impl(sort="random")


if __name__ == "__main__":
    unittest.main()
