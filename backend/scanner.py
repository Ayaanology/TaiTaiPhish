import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DETECTOR = ROOT / "fraudurl_standalone.py"


def scan_url(url: str):
    if not DETECTOR.exists():
        raise FileNotFoundError("FraudURL detector file not found")

    result = subprocess.run(
        [
            sys.executable,
            str(DETECTOR),
            "--url",
            url,
            "--quiet"
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=60
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr or "Detection failed")

    lines = [line for line in result.stdout.splitlines() if line.strip()]

    if not lines:
        raise RuntimeError("Detector returned no result")

    return json.loads(lines[-1])
