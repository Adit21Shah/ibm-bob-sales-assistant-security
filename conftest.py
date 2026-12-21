"""Root conftest.py.

When tests/ has an __init__.py (making it a package so that
`from tests.obedient import ...` works in extra_tests/), pytest no longer
adds tests/ to sys.path automatically. This conftest restores that path so
the existing tests can still use the bare `from obedient import ...` form.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "tests"))
