from pathlib import Path

from typer.testing import CliRunner

from decide.cli import app

runner = CliRunner()


def test_app(tmp_path: Path):
    result = runner.invoke(
        app,
        [
            "--iterations",
            10,
            "--repetitions",
            2,
            "--p",
            "0.00",
            "--p",
            "1.00",
            "--output-dir",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 0, result.output
