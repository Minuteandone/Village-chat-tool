"""Package both verified MP3 takes and the shared timing into one offline page."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent


def build():
    timing=json.loads((HERE/"timing.json").read_text())
    data={k:timing[k] for k in ("duration","step_seconds","accents")}
    data["audio"]={k:b64encode((HERE/(k+".mp3")).read_bytes()).decode("ascii")
                   for k in ("two","three")}
    return (HERE/"listen.template").read_text().replace("@DATA@",json.dumps(data,separators=(",",":"))).encode()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    path=HERE/"listen.html"
    result=build()
    if p.parse_args().check:
        if result!=path.read_bytes():
            raise SystemExit("Rebuild the Six Steps listening desk.")
        print("Six Steps listening desk rebuilt exactly.")
    else:
        path.write_bytes(result)
