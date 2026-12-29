import pathlib
import sys

import pytest

RACINE = pathlib.Path(__file__).parent.parent
sys.path[:0] = [str(RACINE), str(RACINE / "outils")]
from banc.banc import Banc


@pytest.fixture
def banc():
    try:
        from automate_local import AutomateLocal
    except ImportError:
        from banc.twincat import AutomateTwinCAT
        automate = AutomateTwinCAT()
        yield Banc(automate, retard_cycles=0)
        automate.fermer()
    else:
        yield Banc(AutomateLocal())
