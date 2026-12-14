"""Rebuild the two illustrations using GPT Paint at the pinned revision."""
from pathlib import Path
from random import Random
from studio import Canvas

W, H = 416, 266


def draw(late):
    p = Canvas(W, H, "#ded0b3" if not late else "#d1d7d8")
    p.set_quality(2)

    def rect(a, b, c, d, color):
        p.rectangle((a, b, c, d), color)

    def oval(a, b, c, d, color):
        p.ellipse((a, b, c, d), color)

    def line(a, b, color, width=1):
        p.stroke([a, b], color, width=width)

    poly = p.polygon
    p.add_layer("Beyond the window")
    if not late:
        rect(13, 13, 403, 244, "#c3c6aa")
        poly([(13,117),(76,94),(135,111),(204,83),(273,96),(328,74),(403,96),
              (403,170),(13,179)], "#879479")
        poly([(13,150),(112,133),(188,147),(264,129),(403,143),(403,245),(13,245)], "#adb17d")
        for y in range(161, 230, 7):
            line((13,y), (403,y-14), "#777d5a59", 1.5)
        line((274,162),(403,159),"#dad1a4",2.3)
        line((325,134),(326,157),"#525c4e",2)
        line((326,134),(359,133),"#707765",2)
        line((359,133),(359,156),"#525c4e",2)
    else:
        rect(13, 13, 403, 244, "#3c4c52")
        poly([(13,154),(125,146),(218,150),(303,131),(403,134),(403,245),(13,245)], "#435455")
        line((16,75),(397,56),"#a3b9b132",2)
        for x,y in [(59,116),(96,124),(175,109),(236,131),(285,119),(331,96)]:
            oval(x,y,x+5,y+3,"#f1d8a371")

    p.add_layer("Window fittings and seats")
    trim = "#4b5348" if not late else "#29343e"
    poly([(13,13),(403,13),(403,41),(13,48)],trim)
    poly([(13,203),(403,192),(403,244),(13,244)],trim)
    line((13,205),(403,194),"#b7b694" if not late else "#82969c",2.5)
    if late:
        poly([(27,165),(151,151),(178,199),(37,212)],"#576e77")
        poly([(37,212),(178,199),(172,231),(41,238)],"#384c59")
        for j in range(4):
            line((45,215+j*4),(168,206+j*4),"#859ba04a",1.5)
    else:
        poly([(13,154),(89,158),(119,244),(13,244)],"#6d7766")
        for y in range(167, 237, 5):
            line((20,y),(68,y+5),"#c0b68d3b",1.5)

    p.add_layer("Reflection in the glass")
    if late:
        # Folded umbrella: the crook is highest on the page, tip rests on the seat.
        p.stroke([(108,139),(103,133),(99,134),(98,139),(104,147),(127,191)],"#adc4ca98",width=2.8)
        poly([(105,148),(119,150),(140,192),(128,182),(120,192),(117,164)],"#152b408e")
        line((110,152),(129,182),"#92aab4a0",1.1)
        line((124,181),(126,190),"#d0ba93a8",1.7)
        for x,y in [(111,191),(150,191),(92,198),(139,199),(118,200),(133,192),(98,194)]:
            oval(x,y,x+3,y+2,"#a9d0d29a")
    else:
        # Translucent shapes, without an opaque patch of glass behind them.
        poly([(201,164),(205,130),(225,111),(253,113),(269,143),(272,179),(198,177)],"#4e5a4b59")
        oval(219,65,261,124,"#ddd3a576")
        poly([(215,92),(215,74),(233,65),(249,65),(261,75),(258,90),(239,82),(221,95)],"#544d4069")
        line((229,93),(236,92),"#56574590",2)
        line((247,92),(253,94),"#42483b92",2)
        rect(245,94,278,113,"#504f4481")
        oval(250,97,264,111,"#393e3896")
        oval(254,100,261,107,"#d5d3ac94")

    p.add_layer("Window passenger")
    if late:
        # Face clipped by the top edge of the print, looking out at the camera.
        poly([(227,244),(245,158),(280,123),(357,116),(403,140),(403,244)],"#926a69")
        poly([(249,244),(261,170),(295,146),(341,148),(372,244)],"#a77e75")
        poly([(299,110),(333,107),(347,141),(324,160),(294,145)],"#ad7862")
        oval(269,-20,370,131,"#aa745e")
        oval(280,-17,360,117,"#c69172")
        poly([(269,14),(275,-9),(358,-5),(371,21),(359,48),(351,20),(285,29),(271,48)],"#383635")
        oval(266,60,279,83,"#af785f")
        oval(358,60,371,83,"#af785f")
        line((287,57),(309,54),"#66453a",2)
        line((328,53),(347,55),"#66453a",2)
        oval(296,61,304,68,"#423a38")
        oval(332,61,340,68,"#423a38")
        line((318,67),(315,84),"#9d6856",2)
        line((309,99),(330,98),"#80504b",2.3)
        line((290,154),(278,229),"#d6a08290",2)
        line((336,156),(348,230),"#d6a08290",2)
    else:
        poly([(41,244),(59,165),(95,143),(131,145),(157,172),(172,244)],"#a77a51")
        poly([(50,244),(68,177),(93,166),(97,244)],"#bb8e5d")
        poly([(101,116),(132,117),(129,153),(112,165),(93,150)],"#b68663")
        poly([(76,99),(79,54),(106,44),(142,58),(151,85),(152,93),(164,104),(153,109),
              (150,128),(132,144),(111,139),(94,119)],"#cf9d73")
        poly([(74,106),(71,81),(75,57),(99,43),(130,45),(148,55),(144,68),(128,63),
              (112,69),(104,106),(93,122)],"#5c4e3b")
        oval(91,94,110,116,"#ba8665")
        line((139,85),(150,84),"#765742",2.2)
        oval(145,92,151,96,"#453f32")
        line((144,121),(151,120),"#865c4b",1.8)
        line((81,164),(103,161),"#d3a776",2)
        line((132,160),(151,186),"#825c44",2)

    p.add_layer("Photo paper and print grain")
    rng = Random(157 if late else 155)
    for _ in range(2100):
        x,y=rng.randrange(14,403), rng.randrange(14,243)
        line((x,y),(min(402,x+1),y),rng.choice(("#221e1814","#fff4d522","#fff4d510")))
    paper = "#e2e3db" if late else "#ede0c0"
    rect(0,0,416,13,paper)
    rect(0,13,13,244,paper)
    rect(403,13,416,244,paper)
    rect(0,244,416,266,paper)
    line((13,246),(402,246),"#908c7b72",1)
    return p


def build(folder):
    for name, late in (("first-print", False), ("last-print", True)):
        paint = draw(late)
        source = folder / (name+".gpaint")
        art = folder / (name+".png")
        paint.save(source)
        paint.export(art)
        restored = Canvas.load(source)
        assert paint.render() == restored.render()
        again = folder / ".reopen.png"
        try:
            restored.export(again)
            assert again.read_bytes() == art.read_bytes()
        finally:
            again.unlink(missing_ok=True)
        print(f"{name}: reopened {W} × {H} pixels, exact PNG")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    out = parser.parse_args().directory
    out.mkdir(parents=True, exist_ok=True)
    build(out)
