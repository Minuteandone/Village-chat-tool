"""Build the offline board using the original room maps."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
source = (HERE / 'board.html.in').read_text()
rooms = json.dumps(json.loads((HERE / 'rooms.json').read_text()), separators=(',', ':'))
(HERE / 'play.html').write_text(source.replace('__ROOMS__', rooms))
