import unittest
from unittest.mock import patch
from polyhaven8k.api import get_json, APIError, get_assets, search_assets

class APITests(unittest.TestCase):
    @patch("polyhaven8k.api.get_json", return_value={"asset":{"name":"Test"}})
    def test_v2_catalog_params(self, mock):
        self.assertIn("asset",get_assets("hdris",{"category":"outdoor"}))
        mock.assert_called_once_with("/v2/assets",{"type":"hdris","category":"outdoor"})
    @patch("polyhaven8k.api.get_json", return_value={"results":["stone"],"total":1})
    def test_semantic_search(self,mock):
        self.assertEqual(search_assets("stone","textures",5)["total"],1)
    @patch("polyhaven8k.api.urllib.request.urlopen")
    def test_v2_envelope(self,mock):
        class Response:
            def __enter__(self): return self
            def __exit__(self,*a): pass
            def read(self): return b'{"message":"OK","data":{"x":1}}'
        mock.return_value=Response()
        self.assertEqual(get_json("/v2/assets"),{"x":1})
    def test_package_version_matches_project_metadata(self):
        from pathlib import Path
        import re
        from polyhaven8k import __version__
        metadata = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text("utf-8")
        match = re.search(r'^\s*version\s*=\s*"([^"]+)"', metadata, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(__version__, match.group(1))
    @patch("polyhaven8k.api.urllib.request.urlopen")
    def test_invalid_utf8_response_raises_api_error(self, mock):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b"\\xff\\xfe"
        mock.return_value = Response()
        with self.assertRaisesRegex(APIError, "request failed"):
            get_json("/v2/assets")

    def test_bad_type_rejected(self):
        with self.assertRaises(ValueError): get_assets("audio")

if __name__=="__main__": unittest.main()
