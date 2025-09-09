import os
from pathlib import Path

APP_NAME = "i3Challenge"
p = Path(os.getenv("APPDATA") or Path.home()) / APP_NAME / "leaderboard.csv"
if p.exists():
    p.unlink()
    print("Leaderboard cleared:", p)
else:
    print("No leaderboard file found at:", p)