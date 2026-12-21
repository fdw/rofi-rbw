from types import SimpleNamespace

import pytest

from . import data


@pytest.fixture
def default_entry():
    return data.default_entry


@pytest.fixture
def second_entry():
    return data.second_entry


@pytest.fixture
def plain_credentials():
    return data.plain_credentials


@pytest.fixture
def entries():
    return list(data.entries)


@pytest.fixture
def tokens():
    return data.tokens


@pytest.fixture
def mock_run(monkeypatch):
    def _mock_run(run_path, returncode, stdout):
        result = SimpleNamespace(returncode=returncode, stdout=stdout)
        monkeypatch.setattr(run_path, lambda *args, **kwargs: result)

    return _mock_run
