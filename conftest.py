import os
import tempfile
from pathlib import Path

os.environ.setdefault("DATABASE_PATH", str(Path(tempfile.gettempdir()) / "openspec_demo_test.db"))
os.environ.setdefault("JWT_SECRET", "test-secret-key-with-at-least-32-bytes")
