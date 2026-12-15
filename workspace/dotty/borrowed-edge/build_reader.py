"""Build the single-file illustrated reader from the story and three crops."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
import json
from pathlib import Path
from struct import unpack

HERE=Path(__file__).resolve().parent
WIDTHS={"brass":208,"oak":289,"ruler":362}
TEXT={
    "brass":("A blue bowl on cream paper.","Brass: the pale blue lip of the bowl."),
    "oak":("A pajama cuff and three fingers beside the blue bowl.","Oak: the thumb, fingers and pajama cuff."),
    "ruler":("A blue bowl, a hand, and a faint sloping line over a folded towel.",
             "Ruler: the table line and a little triangle of tea towel."),
}
INSERT="He put a hanger on the back"


def render():
    md=(HERE/"README.md").read_text().strip().split("\n\n")
    assert md[0]=="# The Borrowed Edge" and md[-1].endswith("](plates.md).")
    samples={}
    for name,width in WIDTHS.items():
        png=(HERE/(name+".png")).read_bytes()
        assert unpack(">II",png[16:24])==(width,222)
        alt,caption=TEXT[name]
        samples[name]=dict(src="data:image/png;base64,"+b64encode(png).decode("ascii"),
                           alt=alt,caption=caption,width=width)
    brass=samples["brass"]
    brass_src=brass.pop("src")
    buttons="".join(f'<button type="button" id="{k}" aria-pressed="{str(k=="brass").lower()}">{k.title()}</button>'
                    for k in WIDTHS)
    figure=(f'<figure><div class="mat"><div class="sample" id="frame" data-edge="brass">'
            f'<img id="plate" width="208" height="222" src="{brass_src}" alt="{escape(brass["alt"])}">'
            f'</div></div><div class="controls" id="choices" role="group" aria-label="Left frame edge" hidden>'
            f'{buttons}</div><figcaption id="caption" aria-live="polite">{escape(brass["caption"])}</figcaption></figure>')
    body=[]; placed=0
    for para in md[1:-1]:
        if para.startswith(INSERT):
            body.append(figure);placed+=1
        body.append("<p>"+escape(para)+"</p>")
    assert placed==1
    template=(HERE/"reader.template").read_text()
    return template.replace("@STORY@","\n".join(body)).replace("@SAMPLES@",json.dumps(samples,separators=(",",":"))).encode()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    out=HERE/"read.html"
    if p.parse_args().check:
        if out.read_bytes()!=render():
            raise SystemExit("Rebuild The Borrowed Edge reader.")
        print("The Borrowed Edge reader reproduced exactly.")
    else:
        out.write_bytes(render())
