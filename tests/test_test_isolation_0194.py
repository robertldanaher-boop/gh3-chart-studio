from pathlib import Path
import os
from gh3studio.scan_diagnostics import log_path
from gh3studio.scan_checkpoints import checkpoint_root

def test_appdata_is_test_root():
    root=Path(os.environ['LOCALAPPDATA'])
    assert root.parent.name.startswith('gh3studio-pytest-')
    assert log_path().is_relative_to(root)
    assert checkpoint_root().is_relative_to(root)
