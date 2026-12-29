import unittest
from polyhaven8k.production import validate_scene_spec

class ProductionSpecTests(unittest.TestCase):
    def test_valid_scene(self):
        result = validate_scene_spec({"scene":{"fps":30,"frames":90,"resolution":[1920,1080]},
            "objects":[{"primitive":"sphere","location":[0,0,0],"material":{"textures":{"basecolor":"wood.jpg"}}}],
            "camera":{"location":[4,-6,3]},"render":{"output":"//out/shot"}})
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["summary"]["object_count"],1)
    def test_rejects_unsupported_primitive_and_bad_resolution(self):
        result=validate_scene_spec({"scene":{"resolution":[0,1080]},"objects":[{"primitive":"spaceship"}]})
        self.assertFalse(result["valid"])
        self.assertGreaterEqual(len(result["errors"]),2)
    def test_rejects_bad_animation_frame(self):
        result=validate_scene_spec({"objects":[{"animation":[{"frame":"ten"}]}]})
        self.assertFalse(result["valid"])
    def test_character_rig_and_face_plan(self):
        result=validate_scene_spec({"scene":{"frames":90},"objects":[{"model_path":"hero.glb",
            "rig":{"pose_keys":[{"frame":1,"bones":{"spine":{"rotation":[0,0,0]}}}]},
            "face":{"rhubarb_json":"mouth.json"}}]})
        self.assertTrue(result["valid"],result["errors"])
    def test_rejects_bad_face_plan(self):
        result=validate_scene_spec({"objects":[{"face":{"visemes":"not-a-list"}}]})
        self.assertFalse(result["valid"])
    def test_non_object(self):
        self.assertFalse(validate_scene_spec([])["valid"])

    def test_malformed_types_return_errors_instead_of_raising(self):
        cases = [{"scene": {"engine": []}}, {"scene": {"fps": True}},
                 {"scene": {"frames": True}}, {"scene": {"resolution": [True, 1080]}},
                 {"objects": [{"primitive": []}]}, {"render": {"device": []}},
                 {"render": {"samples": True}}]
        for spec in cases:
            with self.subTest(spec=spec):
                result = validate_scene_spec(spec)
                self.assertFalse(result["valid"])
                self.assertTrue(result["errors"])

    def test_face_fields_are_validated_independently(self):
        result = validate_scene_spec({"objects": [{"face": {"visemes": "bad", "rhubarb_json": ""}}]})
        self.assertFalse(result["valid"])
        self.assertTrue(any("visemes" in error for error in result["errors"]))
        self.assertTrue(any("rhubarb_json" in error for error in result["errors"]))

    def test_rejects_non_finite_transform_values(self):
        result = validate_scene_spec({"objects": [{"location": [float("nan"), 0, 0]}]})
        self.assertFalse(result["valid"])

    def test_rejects_malformed_nested_animation_and_camera_fields(self):
        cases = [
            {"objects": [{"rig": {"pose_keys": ["bad"]}}]},
            {"objects": [{"rig": {"pose_keys": [{"frame": 1, "bones": {"spine": {"rotation": [0, float("inf"), 0]}}}]}}]},
            {"objects": [{"face": {"visemes": ["bad"]}}]},
            {"objects": [{"face": {"visemes": [{"frame": 1, "weights": {"mouth": 2}}]}}]},
            {"camera": {"animation": ["bad"]}},
            {"camera": {"location": [0, float("nan"), 1]}},
            {"lighting": {"key_location": "bad"}},
            {"objects": [{"material": {"textures": {"normal": ""}}}]},
            {"scene": {"frame_start": 20, "frames": 10}},
        ]
        for spec in cases:
            with self.subTest(spec=spec):
                result = validate_scene_spec(spec)
                self.assertFalse(result["valid"])
                self.assertTrue(result["errors"])

    def test_rejects_invalid_material_ranges_and_render_flags(self):
        cases = [
            {"objects": [{"material": {"base_color": [0.2, 0.3, 0.4]}}]},
            {"objects": [{"material": {"base_color": [0.2, 0.3, 0.4, float("nan")]}}]},
            {"objects": [{"material": {"metallic": 1.5}}]},
            {"objects": [{"material": {"roughness": -0.1}}]},
            {"objects": [{"rig": {"generate_rigify": "yes"}}]},
            {"camera": {"dof": {"enabled": "true"}}},
            {"lighting": {"add_key_light": 1}},
            {"render": {"denoise": "yes"}},
            {"render": {"save_blend": 0}},
            {"render": {"blend_output": ""}},
        ]
        for spec in cases:
            with self.subTest(spec=spec):
                result = validate_scene_spec(spec)
                self.assertFalse(result["valid"])
                self.assertTrue(result["errors"])

if __name__ == "__main__": unittest.main()
