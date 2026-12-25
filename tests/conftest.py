import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from create_example_db import create
from src.config import DEFAULTS


@pytest.fixture
def config(tmp_path):
    path = tmp_path / "test veri.db"
    create(path)
    return {**DEFAULTS, "database": str(path), "api_key": "test"}
