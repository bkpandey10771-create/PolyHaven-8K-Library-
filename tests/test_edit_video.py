import unittest

from blender_scripts.edit_video import build_audio_output_filter, resolve_clip_duration, validate_edit_spec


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


    def test_audio_mix_is_padded_and_trimmed_to_video_duration(self):
        result = build_audio_output_filter(["voice", "music"], 12.5)
        self.assertIn("amix=inputs=2", result)
        self.assertIn("apad,atrim=duration=12.5[aout]", result)

    def test_audio_filter_is_omitted_without_tracks(self):
        self.assertIsNone(build_audio_output_filter([], 12.5))

    def test_clip_duration_uses_remaining_source_time(self):
        self.assertEqual(resolve_clip_duration({"start": 2}, "clip.mp4", 8), 6)
        self.assertEqual(resolve_clip_duration({"start": 1, "duration": 3}, "clip.mp4", 8), 3)

    def test_rejects_trim_outside_source_duration(self):
        cases = [
            ({"start": 8}, 8),
            ({"start": 2, "duration": 7}, 8),
            ({"start": 0, "duration": 0}, 8),
            ({"start": 0}, float("inf")),
        ]
        for clip, source_duration in cases:
            with self.subTest(clip=clip, source_duration=source_duration):
                with self.assertRaises(ValueError):
                    resolve_clip_duration(clip, "clip.mp4", source_duration)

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
