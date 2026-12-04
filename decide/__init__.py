from pathlib import Path

from platformdirs import user_data_path
from platformdirs import user_log_path

decide_base_path = Path(__file__).parent

# Everything the program writes goes to the per-user directories, because the package directory
# is read-only once the program is installed (Program Files, a .app bundle, an AppImage).
user_data_folder = user_data_path("decide", appauthor=False, ensure_exists=True)

log_filename = user_log_path("decide", appauthor=False, ensure_exists=True) / "decide.log"
settings_filename = user_data_folder / "decide-settings.xml"
downloads_folder = user_data_folder / "downloads"

data_folder = user_data_folder

# The example files are shipped as `decide/examples` in the wheel and in the installers. In a
# source checkout they live in `data/input`.
_bundled_examples = decide_base_path / "examples"
input_folder = (
    _bundled_examples if _bundled_examples.is_dir() else decide_base_path.parent / "data" / "input"
)
