import unittest

from blender_scripts.edit_video import validate_edit_spec


class EditSpecValidationTests(unittest.TestCase):
    def test_accepts_minimal_valid_spec(self):
        self.assertEqual(validate_edit_spec({"video": "clip.mp4"}), [])

    def test_accepts_valid_multitrack_spec(self):
        spec = {
            "clips": [{"path": "a.mp4", "start": 0.5, "duration": 2.0}],
            "resolution": [1920, 1080],
            "fps": 30,
            "voiceover": {"path": "voice.wav", "volume": 1.2},
            "music": "music.wav",
            "sfx": [{"path": "hit.wav", "start": 1.0, "volume": 0.5}],
            "subtitles": "captions.srt",
            "preset": "medium",
            "crf": 18,
        }
        self.assertEqual(validate_edit_spec(spec), [])

    def test_rejects_malformed_types_and_ranges(self):
        cases = [
            [],
            {},
            {"video": ""},
            {"clips": [{"path": "a.mp4", "start": -1}]},
            {"clips": [{"path": "a.mp4", "duration": 0}]},
            {"resolution": [True, 1080], "video": "a.mp4"},
            {"fps": 0, "video": "a.mp4"},
            {"fade_seconds": float("nan"), "video": "a.mp4"},
            {"preset": "not-a-preset", "video": "a.mp4"},
            {"crf": 99, "video": "a.mp4"},
            {"video": "a.mp4", "music": {"path": "m.wav", "volume": 11}},
            {"video": "a.mp4", "sfx": "not-a-list"},
            {"video": "a.mp4", "subtitles": ""},
        ]
        for spec in cases:
            with self.subTest(spec=spec):
                self.assertTrue(validate_edit_spec(spec))


if __name__ == "__main__":
    unittest.main()
