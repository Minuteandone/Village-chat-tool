"""Generate the offline illustrated story from the written edition and GPT Paint."""
import argparse
import base64
from html import escape
from pathlib import Path
import tempfile

from studio import Canvas

HERE=Path(__file__).resolve().parent

def story():
    md=(HERE/"README.md").read_text().split("\n## Inside the case",1)[0]
    title,body=md.split("\n\n",1)
    assert title=="# Please Do Not Touch the Gap"
    parts=[]
    for stanza in body.strip().split("\n\n"):
        if stanza.startswith("> "):
            lines=[]
            for line in stanza.splitlines():
                assert line.startswith("> ")
                line=line[2:].strip()
                if line.startswith("**") and line.endswith("**"):
                    lines.append("<strong>"+escape(line[2:-2])+"</strong>")
                else:
                    lines.append(escape(line))
            parts.append("<blockquote>"+"<br>".join(lines)+"</blockquote>")
        else:
            parts.append("<p>"+escape(stanza)+"</p>")
    return "\n".join(parts)

def art():
    p=Canvas.load(HERE/"the-gap.gpaint")
    closing=bytes(p.render())
    for name in ("Desk lamp shadow","Replacement spoon"):
        p.active=next(i for i,layer in enumerate(p.layers) if layer["name"]==name)
        p.configure(visible=False)
    opening=bytes(p.render())
    changed=[(i%p.width,i//p.width) for i in range(p.width*p.height)
             if opening[i*4:i*4+4]!=closing[i*4:i*4+4]]
    assert changed and all(50<x<330 and 58<y<175 for x,y in changed)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"opening.png"
        p.export(path)
        return path.read_bytes(),(HERE/"the-gap.png").read_bytes()

def build():
    form=(HERE/"read.template").read_text()
    opening,closing=art()
    for key,value in (("STORY",story()),("OPENING",base64.b64encode(opening).decode()),
                      ("CLOSING",base64.b64encode(closing).decode())):
        marker="@@"+key+"@@"
        assert form.count(marker)==1
        form=form.replace(marker,value)
    return form

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true")
    out=HERE/"read.html"
    text=build()
    if cli.parse_args().check:
        assert out.read_text()==text,"reader is stale"
    else:
        out.write_text(text)
