from pathlib import Path

from typer.testing import CliRunner

from decide.cli import app
from decide.cli import p_values_param

runner = CliRunner()


def test_p_values_param_prefers_explicit_values():
    # the range options always carry their defaults, so --p has to win
    assert p_values_param(["0.00", "1.00"], "0.0", "0.00", "0.00") == ["0.00", "1.00"]


def test_p_values_param_falls_back_to_range():
    assert p_values_param(None, "0.0", "0.00", "0.00") == ["0"]
    assert p_values_param([], "0.0", "0.5", "1.0") == ["0.0", "0.5", "1.0"]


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

    # one run directory per --p value
    run_dirs = {path.name for path in (tmp_path / "sample_data").iterdir() if path.is_dir()}
    assert {"0.00", "1.00"} <= run_dirs
