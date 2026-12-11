import unittest

from polyhaven8k.selection import select_files


class SelectionTests(unittest.TestCase):
    def test_prefers_8k_when_present(self):
        tree = {
            "hdri": {
                "4k": {"hdr": {"url": "https://example.test/4k.hdr"}},
                "8k": {"hdr": {"url": "https://example.test/8k.hdr"}},
                "16k": {"hdr": {"url": "https://example.test/16k.hdr"}},
            }
        }
        files, resolution = select_files(tree)
        self.assertEqual(resolution, "8K")
        self.assertEqual(files[0]["url"], "https://example.test/8k.hdr")

    def test_uses_highest_when_no_8k(self):
        tree = {
            "texture": {
                "2k": {"diffuse": {"url": "https://example.test/2k.png"}},
                "4k": {"diffuse": {"url": "https://example.test/4k.png"}},
            }
        }
        files, resolution = select_files(tree)
        self.assertEqual(resolution, "4K")
        self.assertEqual(len(files), 1)

    def test_unlabelled_files_are_kept(self):
        files, resolution = select_files({"blend": {"url": "https://example.test/a.blend"}})
        self.assertEqual(resolution, "not labelled")
        self.assertEqual(len(files), 1)


if __name__ == "__main__":
    unittest.main()
