"""Regression checks for the Android-friendly persistent cloud deployment."""
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CloudDeploymentTests(unittest.TestCase):
    def test_tailscale_shell_scripts_parse(self):
        scripts = [
            ROOT / "cloud/install-tailscale-funnel.sh",
            ROOT / "cloud/systemd/blender-health-watchdog-tailscale.sh",
            ROOT / "cloud/systemd/blender-backup.sh",
        ]
        for script in scripts:
            with self.subTest(script=script.name):
                result = subprocess.run(
                    ["bash", "-n", str(script)], capture_output=True, text=True
                )
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_tailscale_compose_binds_mcp_to_loopback_only(self):
        compose = (ROOT / "docker-compose.tailscale.yml").read_text(encoding="utf-8")
        self.assertIn('"127.0.0.1:8000:8000"', compose)
        self.assertIn("restart: unless-stopped", compose)
        self.assertIn("./persistent-data:/data", compose)

    def test_installer_uses_private_random_bearer_token(self):
        installer = (ROOT / "cloud/install-tailscale-funnel.sh").read_text(encoding="utf-8")
        funnel_service = (ROOT / "cloud/systemd/blender-tailscale-funnel.service").read_text(encoding="utf-8")
        self.assertIn("openssl rand -hex 32", installer)
        self.assertIn("chmod 600 .env", installer)
        self.assertIn("tailscale funnel", funnel_service)
        self.assertIn("blender-tailscale-funnel.service", installer)
        self.assertIn("BLENDER_MCP_TOKEN", installer)


if __name__ == "__main__":
    unittest.main()
