import pytest

from decide.qt.inputwindow.gui import InputWindow


@pytest.mark.usefixtures("qtbot")
def test_load_copenhagen() -> None:
    """Load settings from ProgramSettings."""
    x = InputWindow()

    p = x.load_copenhagen()

    assert p
    assert len(x.actor_issue_widget.actors) == 11
    assert len(x.actor_issue_widget.issues) == 7
    assert len(x.actor_issue_widget.actor_issues.values()) == 11, "are store nested"

    p.unlink()
