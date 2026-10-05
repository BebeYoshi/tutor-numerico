from pathlib import Path

ROOT_DIR = Path(__file__).parent
LOG_DIR = ROOT_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

VERSION = "0.1.0"
DEFAULT_TOLERANCE = 0.001
MAX_DECIMAL_PLACES = 6