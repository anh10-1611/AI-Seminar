"""Make the flat modules in Source/ importable as `import gcn`, exactly as the notebooks do."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Source"))
