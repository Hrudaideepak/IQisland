"""Pytest configuration shared by the whole test suite."""

import sys
from pathlib import Path

# Make the repository root importable no matter where pytest is invoked from.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
