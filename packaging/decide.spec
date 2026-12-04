# PyInstaller build of the Decide GUI and CLI, run from the repository root:
#
#   uv run --group packaging pyinstaller --noconfirm packaging/decide.spec
#
# The result is `dist/decide/` (and `dist/Decide.app` on macOS) with two executables that share
# their libraries: `decide-gui` and `decide-cli`. The GUI starts `decide-cli` for every model
# run, see `decide.qt.utils.cli_command`.
import sys
import tomllib
from pathlib import Path

ROOT = Path(SPECPATH).parent
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
# PyInstaller converts the PNG to .ico / .icns itself (with Pillow, a matplotlib dependency).
ICON = str(ROOT / "packaging" / "icons" / "decide.png")

# The example input files, found by `decide.input_folder`.
datas = [
    (str(ROOT / "data" / "input" / name), "decide/examples")
    for name in (
        "cop21.csv",
        "copenhagen_with_errors.csv",
        "NL_verkiezingen_2017.txt",
        "sample_data.txt",
    )
]

excludes = ["tkinter", "pytest", "IPython"]


def analysis(script):
    return Analysis(
        [str(ROOT / "decide" / script)],
        pathex=[str(ROOT)],
        datas=datas,
        excludes=excludes,
    )


gui = analysis("gui.py")
cli = analysis("cli.py")

gui_exe = EXE(
    PYZ(gui.pure),
    gui.scripts,
    [],
    exclude_binaries=True,
    name="decide-gui",
    console=False,
    icon=ICON,
)

cli_exe = EXE(
    PYZ(cli.pure),
    cli.scripts,
    # Unbuffered stdout, the GUI reads the progress from it while the model runs.
    [("u", None, "OPTION")],
    exclude_binaries=True,
    name="decide-cli",
    console=True,
    icon=ICON,
)

bundle = COLLECT(
    gui_exe,
    gui.binaries,
    gui.datas,
    cli_exe,
    cli.binaries,
    cli.datas,
    name="decide",
)

if sys.platform == "darwin":
    BUNDLE(
        bundle,
        name="Decide.app",
        icon=ICON,
        bundle_identifier="nl.jelmert.decide",
        version=VERSION,
        info_plist={"NSHighResolutionCapable": True},
    )
