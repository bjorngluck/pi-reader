"""Compose file matches the container contract. Docker build runs when docker is up."""

import os
import shutil
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
COMPOSE = os.path.join(ROOT, "gateway", "deploy", "compose.yaml")
DOCKERFILE = os.path.join(ROOT, "gateway", "Dockerfile")


class ContractTests(unittest.TestCase):
    def test_compose_and_image_contract(self):
        text = open(COMPOSE, encoding="utf-8").read()
        docker = open(DOCKERFILE, encoding="utf-8").read()
        self.assertIn("read_only: true", text)
        self.assertIn("cap_drop:", text)
        self.assertIn("- ALL", text)
        self.assertIn("no-new-privileges:true", text)
        self.assertIn('user: "10001:10001"', text)
        self.assertIn("unless-stopped", text)
        self.assertIn("/certs", text)
        self.assertIn("/releases", text)
        self.assertIn("gateway_data:/data", text)
        self.assertIn("read_only: true", text)
        self.assertNotIn("env_file", text)
        self.assertNotIn("GATEWAY_SECRET", text)
        self.assertNotIn("GATEWAY_HMAC_KEY", text)
        self.assertIn("/health", text)
        self.assertNotIn("/healthz", text)
        self.assertIn("python:3.12-slim", docker)
        self.assertIn("USER 10001:10001", docker)
        self.assertNotIn("tls.key", docker)
        self.assertIn("10443", text)

    def test_docker_health_when_available(self):
        if shutil.which("docker") is None:
            self.skipTest("docker is not available")
        probe = subprocess.run(["docker", "info"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if probe.returncode != 0:
            self.skipTest("docker is not available")
        script = os.path.join(ROOT, "gateway", "deploy", "health_check.sh")
        subprocess.check_call(["sh", script], cwd=ROOT)


if __name__ == "__main__":
    unittest.main()
