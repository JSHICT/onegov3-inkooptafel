import sys
from pathlib import Path

# Zodat 'import motor' werkt, ook als pytest vanuit een andere map wordt gestart.
TEAM_DIR = str(Path(__file__).resolve().parents[1])
if TEAM_DIR not in sys.path:
    sys.path.insert(0, TEAM_DIR)
