"""Check that a PyInstaller build starts: run a small model with the CLI and open the GUI.

python packaging/smoke_test.py <directory with the decide-gui and decide-cli executables>
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

GUI_SECONDS = 15


def main() -> None:
    directory = Path(sys.argv[1])
    suffix = ".exe" if os.name == "nt" else ""

    with tempfile.TemporaryDirectory() as output:
        # No --input-file, so this also checks that the example files are in the bundle.
        subprocess.run(
            [
                directory / f"decide-cli{suffix}",
                "--repetitions=1",
                "--iterations=2",
                f"--output-dir={output}",
            ],
            check=True,
            timeout=300,
        )
        if not (Path(output) / "sample_data" / "decide-data.sqlite.db").is_file():
            sys.exit("decide-cli did not write its results")

    gui = subprocess.Popen(
        [directory / f"decide-gui{suffix}"],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
    )
    try:
        code = gui.wait(timeout=GUI_SECONDS)
    except subprocess.TimeoutExpired:
        gui.kill()
    else:
        sys.exit(f"decide-gui stopped within {GUI_SECONDS} seconds, exit code {code}")

    print("ok")


if __name__ == "__main__":
    main()
