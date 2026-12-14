import copy

import pytest

from calc.common import load_config


@pytest.fixture
def cfg():
    return copy.deepcopy(load_config())
