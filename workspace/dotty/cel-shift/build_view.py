"""Build the standalone Pocket Lamp comparison without external dependencies."""
import argparse
import base64
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render():
    sample=HERE/"sample"
    report=json.loads((sample/"report.json").read_text())
    masks=json.loads((sample/"masks.json").read_text())
    assert len(masks)==len(report["transitions"])==3
    assert report["canvas"]==[112,88]
    for e,m in zip(report["transitions"],masks):
        assert sum(n for _,_,n in m["canvas"])==e["changed_rgba_at_canvas"]
        assert (m["aligned"] is None)==(e["delta"] is None)
        if m["aligned"] is not None:
            assert sum(n for _,_,n in m["aligned"])==e["changed_rgb_after_alpha_alignment"]
    frames=[base64.b64encode((sample/f"{i:02}.png").read_bytes()).decode("ascii") for i in range(1,5)]
    data=json.dumps(dict(frames=frames,report=report,masks=masks),separators=(",",":"))
    source=(HERE/"compare.template").read_text()
    assert source.count("@DATA@")==1
    return source.replace("@DATA@",data).encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    out=HERE/"compare.html"
    if parser.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild the Pocket Lamp comparison.")
        print("Pocket Lamp comparison reproduced exactly.")
    else:
        out.write_bytes(render())
