"""Fetch chosen Pearl Abyss board items (detail page + attachments) politely, reusing get_pearlabyss.py.
Run: .venv/Scripts/python -I studies/f_steam_players/get_pearlabyss_one.py 15285 15108 ..."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import get_pearlabyss as g
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for no in sys.argv[1:]:
    print(no, g.detail(no), flush=True)
