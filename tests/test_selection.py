import unittest
from polyhaven8k.selection import select_files

class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.tree={"hdri":{"4k":{"hdr":{"url":"https://example.test/4k.hdr"}},
                           "8k":{"hdr":{"url":"https://example.test/8k.hdr"}},
                           "16k":{"hdr":{"url":"https://example.test/16k.hdr"}}},
                   "tonemapped":{"url":"https://example.test/preview.jpg"}}
    def test_prefers_8k_when_present(self):
        files,resolution=select_files(self.tree)
        self.assertEqual(resolution,"8K")
        self.assertEqual(files[0]["url"],"https://example.test/8k.hdr")
    def test_uses_highest_when_no_8k(self):
        files,resolution=select_files({"texture":{"2k":{"diffuse":{"url":"https://x/2k.png"}},"4k":{"diffuse":{"url":"https://x/4k.png"}}}})
        self.assertEqual(resolution,"4K"); self.assertEqual(len(files),1)
    def test_unlabelled_files_are_kept(self):
        files,resolution=select_files({"blend":{"url":"https://x/a.blend"}})
        self.assertEqual(resolution,"not labelled"); self.assertEqual(len(files),1)
    def test_all_variants_includes_every_resolution_and_extras(self):
        files,resolution=select_files(self.tree,all_variants=True)
        self.assertEqual(resolution,"all available variants")
        self.assertEqual(len(files),4)
    def test_collect_nested_model_dependencies_metadata(self):
        tree={"blend":{"url":"https://x/a.blend","includes":{"texture.png":{"url":"https://x/t.png"}}}}
        files,_=select_files(tree)
        self.assertEqual(files[0]["includes"]["texture.png"]["url"],"https://x/t.png")

if __name__=="__main__": unittest.main()
