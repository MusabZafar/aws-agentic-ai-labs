"""Load each lab independently, even though all entry points are named main.py."""

from importlib.util import module_from_spec, spec_from_file_location

import pytest

from labkit.model import Model


@pytest.fixture
def lab(request, monkeypatch):
    folder = request.path.parent
    monkeypatch.syspath_prepend(str(folder))
    spec = spec_from_file_location("lab_" + folder.name[:2], folder / "main.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def demo():
    return Model()
