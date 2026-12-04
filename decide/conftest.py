import os

# Run Qt and matplotlib headless so the test-suite never opens (or focuses) a window.
# Must be set before a QApplication is created / pyplot is imported.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("MPLBACKEND", "Agg")

import pytest  # noqa: E402

from decide import input_folder  # noqa: E402
from decide.data.modelfactory import ModelFactory  # noqa: E402
from decide.data.reader import InputDataFile  # noqa: E402
from decide.model.equalgain import EqualGainModel  # noqa: E402


@pytest.fixture
def model():
    date_file = InputDataFile.open(input_folder / "sample_data.txt")

    factory = ModelFactory(date_file=date_file)

    return factory(EqualGainModel)


@pytest.fixture
def sample_model():
    date_file = InputDataFile.open(input_folder / "sample_data.txt")

    factory = ModelFactory(date_file=date_file)

    return factory(EqualGainModel)
