import subprocess
import sys
from pathlib import Path
from textwrap import dedent


def cold_start(tmp_path, script):
    # Settings reads .env from cwd, while load_dotenv() searches near the module.
    return subprocess.run(
        [sys.executable, "-c", dedent(script)],
        check=False,
        cwd=tmp_path,
        env={
            "PYTHONPATH": str(Path(__file__).resolve().parents[3]),
            "PYTHON_DOTENV_DISABLED": "1",
            "OPENAI_API_KEY": "synthetic-openai-key",
            "OPENAI_MODEL": "synthetic-model",
            "RUN_OPENAI_INTEGRATION": "0",
        },
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_worker_reports_all_missing_credentials_before_running_cli(tmp_path):
    result = cold_start(
        tmp_path,
        """
        import runpy
        from unittest.mock import patch

        with patch("livekit.agents.cli.run_app", side_effect=SystemExit("CLI invoked")):
            runpy.run_module("src.voice.worker", run_name="__main__")
        """,
    )
    assert result.returncode != 0 and result.stderr
    assert "CLI invoked" not in result.stderr
    message = result.stderr.strip().splitlines()[-1]
    for name in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"):
        assert name in message
    assert "synthetic-openai-key" not in result.stderr


def test_fastapi_serves_http_without_livekit_settings(tmp_path):
    result = cold_start(
        tmp_path,
        """
        from fastapi.testclient import TestClient
        from src.main import app

        with TestClient(app) as client:
            response = client.get("/openapi.json")
            assert response.status_code == 200
            assert "post" in response.json()["paths"]["/api/v1/chat"]
        """,
    )
    assert result.returncode == 0, result.stderr
