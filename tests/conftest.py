import os
import sys
import tempfile
from pathlib import Path

# Isolate every test run from the real %APPDATA% data before ghclient is imported.
os.environ["GHC_DATA_DIR"] = tempfile.mkdtemp(prefix="ghc-test-")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from ghclient.config import Config  # noqa: E402


@pytest.fixture
def config(tmp_path):
    return Config(tmp_path / "config.json")
