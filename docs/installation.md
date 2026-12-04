# Installation

## Installers

Download the installer for your system from the [latest release](https://github.com/foarsitter/decide-exchange-model/releases/latest). Nothing else has to be installed, Python is included.

| System | File |
|---|---|
| Windows | `Decide-<version>-win64-setup.exe` |
| macOS, Apple Silicon (M1 and newer) | `Decide-<version>-macos-arm64.dmg` |
| macOS, Intel | `Decide-<version>-macos-x86_64.dmg` |
| Linux | `Decide-<version>-x86_64.AppImage` |

The installers are not code signed, so Windows and macOS show a warning the first time.

### Windows

Run the setup file. When "Windows protected your PC" appears, click **More info** and then **Run anyway**. Decide is installed for your user account only, administrator rights are not needed. Start it from the Start menu.

### macOS

Open the `.dmg` and drag Decide onto the Applications folder. The first time you open Decide, macOS refuses to start it. Go to **System Settings > Privacy & Security**, scroll down and click **Open Anyway** next to the message about Decide.

### Linux

Make the file executable and run it:

```bash
chmod +x Decide-*-x86_64.AppImage
./Decide-*-x86_64.AppImage
```

### Where Decide keeps its files

| | Settings and downloaded examples | Log file |
|---|---|---|
| Windows | `%LOCALAPPDATA%\decide` | `%LOCALAPPDATA%\decide\Logs` |
| macOS | `~/Library/Application Support/decide` | `~/Library/Logs/decide` |
| Linux | `~/.local/share/decide` | `~/.local/state/decide/log` |

## PyPI

For Python users there is a package on pypi.org: https://pypi.org/project/decide-exchange-model/. It needs Python 3.13.

```
pip install decide-exchange-model
```

After installation `decide-gui` and `decide-cli` are available on your path. Type `decide-cli --help` for instructions for usage of the commandline tool.

## Building the installers

The installers are built by the `installers` workflow on GitHub Actions for every release. It can also be started by hand from the Actions tab, the installers are then available as artifacts of the workflow run.

To build locally, for the system you are working on:

```bash
uv sync --group packaging
uv run pyinstaller --noconfirm packaging/decide.spec
uv run python packaging/smoke_test.py dist/decide
```

This gives `dist/decide/` with the `decide-gui` and `decide-cli` executables. The scripts in `packaging/` wrap that directory in the installer for each system.
