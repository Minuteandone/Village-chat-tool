"""Draw an editable GPT Paint cabinet with one icon for each project."""
import argparse
from pathlib import Path
from gpt_paint import Canvas

W, H = 220, 128


def cabinet():
    c = Canvas(W, H, "#233138")
    c.set_quality(1)

    def poly(points, color):
        c.polygon(points, color)

    def rect(x, y, w, h, color):
        poly([(x,y), (x+w,y), (x+w,y+h), (x,y+h)], color)

    def line(points, color, width=1):
        c.stroke(points, color, width=width)

    def oval(x,y,w,h,color):
        c.ellipse((x,y,x+w,y+h),color)

    c.add_layer("Window and counter")
    poly([(0,4),(61,0),(102,95),(11,103)],"#32454a")
    poly([(1,17),(45,0),(74,91),(21,103)],"#3c5554")
    rect(0,96,W,32,"#3e3434")
    rect(0,96,W,3,"#6a5150")
    for y,x in [(109,26),(116,44),(124,5)]:
        line([(x,y),(W,y-5)],"#513e3c")
    oval(26,94,170,18,"#27272b")
    for x,y in [(18,24),(25,45),(48,13),(14,67),(95,9),(190,32),(179,18),(205,64),(9,52)]:
        rect(x,y,1,1,"#af9e80")

    c.add_layer("Oak cabinet")
    poly([(34,29),(55,15),(168,15),(189,29),(189,88),(168,100),(34,100)],"#2c292b")
    poly([(34,29),(55,15),(168,15),(189,29),(169,34)],"#c39165")
    poly([(168,34),(189,29),(189,88),(168,100)],"#694333")
    rect(34,29,135,70,"#b17751")
    line([(35,31),(168,31)],"#e4b880",2)
    line([(168,30),(168,98)],"#f1c992")
    rect(38,34,125,59,"#623c34")
    rect(42,95,15,8,"#704c3c")
    rect(147,95,15,8,"#704c3c")
    line([(173,38),(186,34),(186,85),(173,93)],"#98664e")
    for y in (18,21,25):
        line([(60-y+18,y),(162+y-18,y)],"#d7a572")

    c.add_layer("Five enamel faces")
    for x,y,back in [(42,38,"#604142"),(82,38,"#465b58"),(122,38,"#39575c"),
                     (42,66,"#444a58"),(82,66,"#69583e")]:
        rect(x+1,y+2,38,25,"#302c31")
        rect(x,y,37,24,"#a06b4e")
        rect(x+2,y+2,33,18,back)
        line([(x+2,y+2),(x+35,y+2)],"#dca77c")
        rect(x+15,y+20,7,2,"#daad69")
    rect(123,68,33,18,"#b69773")
    rect(125,70,29,14,"#dac19a")
    for x in (127,150):
        oval(x,75,2,2,"#694333")

    c.add_layer("Capsule, tag, letter, reel and bell")
    cream="#f5d79d"; gold="#e4a85b"; cool="#8ac7b0"; dusk="#26303d"
    # Half-shadow on the capsule.
    oval(48,45,9,9,gold)
    oval(64,45,9,9,gold)
    rect(52,45,17,9,gold)
    rect(55,46,10,7,"#744840")
    line([(49,50),(72,50)],cream)
    # Lost-property tag and loop.
    poly([(89,50),(101,44),(111,46),(112,52),(99,56),(90,54)],cream)
    oval(105,47,3,3,dusk)
    line([(107,49),(114,43),(117,45),(113,48)],cool)
    line([(93,51),(101,49)],"#9a674c")
    # Rain slipping off an envelope.
    rect(130,46,21,10,cream)
    line([(130,46),(140,52),(151,46)],"#80554c")
    line([(127,42),(125,45)],cool); line([(137,42),(135,45)],cool); line([(147,42),(145,45)],cool)
    # Two reels, each with an openly different hand.
    for x,color in [(49,gold),(64,cool)]:
        oval(x,70,12,12,color)
        oval(x+2,72,8,8,dusk)
    line([(55,76),(57,73)],gold); line([(70,76),(73,79)],cool)
    # Bell and clapper.
    poly([(94,80),(98,77),(99,73),(101,71),(106,71),(109,73),(110,77),(113,80)],gold)
    line([(95,80),(112,80)],cream)
    oval(102,81,4,3,"#eac885")
    # Three little engraved rules on the plate.
    for i,w in enumerate((14,11,7)):
        rect(132+((14-w)//2),74+i*2,w,1,"#835b47")
    return c


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    artwork = cabinet()
    project, png = args.out / "cabinet-cover.gpaint", args.out / "cabinet-cover.png"
    artwork.save(str(project))
    artwork.export(str(png))
    reopened = args.out / "cabinet-reopened.png"
    Canvas.load(str(project)).export(str(reopened))
    assert png.read_bytes() == reopened.read_bytes(), "Reopened project exports differently"
    reopened.unlink()
    print("One cabinet, four named layers; reopened PNG matches byte for byte.")


if __name__ == "__main__":
    main()
