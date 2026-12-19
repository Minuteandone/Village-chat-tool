"""Three layered GPT Paint plates for The Ramp for One."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from studio import Canvas

W, H = 320, 176
OUT = Path(__file__).resolve().parent
NAMES = ("ledge", "fold", "arrival")


def draw(stage):
    c = Canvas(W, H, "#172a38")

    def rect(x0, y0, x1, y1, color):
        c.rectangle((x0, y0, x1, y1), color, samples=1)

    def poly(color, *points):
        c.polygon(points, color, samples=1)

    def oval(x0, y0, x1, y1, color):
        c.ellipse((x0, y0, x1, y1), color, samples=1)

    c.add_layer("Night desk and amber lamp")
    for h, color in ((0,"#1c303f"),(28,"#203747"),(56,"#233c49"),(84,"#2a4450"),(112,"#2e4a54")):
        rect(0, h, W, H, color)
    poly("#385663", (35,0),(114,0),(276,176),(56,176))
    poly("#43616b", (60,0),(102,0),(209,176),(78,176))
    poly("#526972", (71,0),(89,0),(153,176),(97,176))
    rng=Random(417)
    for _ in range(105):
        x,y=rng.randrange(320),rng.randrange(176)
        rect(x,y,x+1+(x%3==0),y+1,"#5a6d6c" if 88<x<151 else "#324b56")

    c.add_layer("Wooden rails and empty slot")
    poly("#192923",(17,98),(110,78),(158,92),(158,117),(133,135),(27,153),(11,130))
    poly("#493122",(13,91),(109,68),(154,83),(154,112),(127,127),(13,146))
    poly("#85563a",(13,91),(109,68),(154,83),(125,105),(13,128))
    poly("#c38b54",(17,93),(108,72),(148,84),(124,101),(17,124))
    poly("#e0ac70",(17,93),(108,72),(119,75),(30,98))
    poly("#93613f",(27,116),(125,93),(137,91),(124,101),(27,121))
    poly("#6f4631",(13,129),(125,105),(154,84),(153,93),(125,113),(13,137))
    poly("#4e3125",(117,105),(126,105),(145,93),(146,104),(127,117),(117,120))
    poly("#182a30",(155,92),(176,90),(173,104),(148,125),(130,128),(155,109))
    for x,y in ((23,103),(81,94),(104,86),(31,121)):
        oval(x,y,x+4,y+3,"#775038")
        rect(x+1,y+1,x+3,y+2,"#ecc17a")
    poly("#20383a",(173,94),(287,71),(310,93),(306,122),(186,143),(172,127))
    poly("#396462",(173,94),(286,70),(308,90),(298,113),(186,137),(174,125))
    poly("#6e9a8d",(173,94),(286,70),(308,90),(294,108),(184,132),(174,122))
    poly("#a6b8a0",(175,97),(285,74),(303,91),(292,104),(186,127),(177,120))
    poly("#274842",(191,104),(281,84),(292,93),(283,101),(191,121),(185,116))
    poly("#3b6058",(195,106),(280,89),(287,94),(282,98),(194,117),(190,114))
    for x,y in ((183,98),(294,88),(187,123),(288,103)):
        oval(x,y,x+4,y+3,"#3a5d58")
        rect(x+1,y+1,x+3,y+2,"#d4cfad")

    c.add_layer("Folded library card")
    if stage:
        poly("#253c3a",(122,92),(145,81),(185,91),(199,106),(186,114),(155,116),(136,107))
        poly("#b79567",(120,88),(149,78),(182,87),(196,103),(178,113),(151,111),(131,102))
        poly("#ead1a0",(120,88),(149,78),(181,86),(192,98),(176,106),(153,104),(132,99))
        poly("#fbebc2",(120,88),(149,78),(164,83),(140,93))
        poly("#c6a775",(141,92),(164,83),(172,85),(146,95))
        poly("#f5dcae",(146,95),(172,85),(181,86),(192,98),(176,106))
        poly("#af8b61",(151,107),(177,109),(194,101),(196,103),(178,113),(151,111))
        for y in (92,95,98):
            poly("#8e7e6d",(163,y),(179,y+1),(180,y+2),(165,y+1))

    c.add_layer("Blue marble")
    x,y=(108,83) if stage<2 else (219,102)
    oval(x-10,y+4,x+13,y+11,"#4b5151" if stage<2 else "#27423f")
    oval(x-9,y-9,x+10,y+10,"#143455")
    oval(x-8,y-8,x+8,y+7,"#287197")
    oval(x-7,y-7,x+6,y+4,"#60aeae")
    poly("#255b84",(x-7,y+2),(x-3,y+3),(x+6,y-5),(x+8,y-3),(x+5,y+4),(x+1,y+6))
    oval(x-5,y-6,x-1,y-3,"#c9f5d5")
    rect(x+5,y+4,x+7,y+5,"#8dcbd1")
    return c


def main():
    from PIL import Image, ImageChops
    import json
    plates=[]
    with TemporaryDirectory() as temp:
        for stage, name in enumerate(NAMES):
            layer=draw(stage)
            project,image=OUT/(name+".gpaint"),OUT/(name+".png")
            layer.save(project)
            layer.export(image)
            reopened=Canvas.load(project)
            assert reopened.render()==layer.render()
            proof=Path(temp)/image.name
            reopened.export(proof)
            assert proof.read_bytes()==image.read_bytes()
            plates.append(Image.open(image).convert("RGB"))

    report={}
    regions=([(120,78,200,117)], [(98,74,122,95),(209,92,233,114)])
    for i,(a,b) in enumerate(zip(plates,plates[1:])):
        diff=ImageChops.difference(a,b)
        pixels=diff.tobytes()
        changed=[(j%W,j//W) for j in range(W*H) if any(pixels[3*j:3*j+3])]
        assert changed and all(any(x0<=x<x1 and y0<=y<y1 for x0,y0,x1,y1 in regions[i]) for x,y in changed)
        report[NAMES[i]+"_to_"+NAMES[i+1]]={"changed_pixels":len(changed),"bounds":diff.getbbox(),"allowed_regions":regions[i]}
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
