import subprocess
import sys


def test_public_prior_passes_privacy_audit():
    result = subprocess.run(
        [sys.executable, "tools/audit_public_prior.py", "models/public-prior-v1.json"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
