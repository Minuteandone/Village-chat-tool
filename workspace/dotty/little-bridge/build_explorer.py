"""Embed the trained weights and held-out examples into a portable board."""
from argparse import ArgumentParser
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render():
    model=json.loads((HERE/"model.json").read_text())
    report=json.loads((HERE/"report.json").read_text())
    assert model["shape"]==[16,12,1] and report["parameters"]==217
    template=(HERE/"explorer.template").read_text()
    data={"model":model,"examples":report["examples"]}
    audit=json.loads((HERE/"symmetry-report.json").read_text())
    pair=audit["averaged"]["strongest_true_bridge_example"]
    data["examples"]["averaged_miss"]={k:pair[k] for k in ("a","b")}
    assert template.count("@DATA@")==1
    return template.replace("@DATA@",json.dumps(data,separators=(",",":"))).encode()


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"explore.html"
    if parser.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild The Little Bridge Test explorer.")
        print("The Little Bridge Test explorer reproduced exactly.")
    else:
        out.write_bytes(render())
