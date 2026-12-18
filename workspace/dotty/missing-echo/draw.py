"""Draw the landing plate for Work Order 84 with layered GPT Paint."""
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random
from hashlib import sha256
from studio import Canvas

W,H=384,256
OUT=Path(__file__).resolve().parent

def draw():
    c=Canvas(W,H,"#c89972")
    def box(x,y,w,h,k): c.rectangle((x,y,x+w,y+h),k,samples=1)
    def poly(pts,k): c.polygon(pts,k,samples=1)
    def oval(x,y,w,h,k): c.ellipse((x,y,x+w,y+h),k,samples=1)
    c.add_layer("Ochre stairwell")
    poly([(0,0),(79,28),(79,214),(0,256)],"#976d58")
    poly([(0,214),(79,164),(384,170),(384,256),(0,256)],"#84695e")
    rng=Random(84)
    for _ in range(170):
        x=rng.randrange(1,W-8); y=rng.randrange(2,171)
        if 93<x<312 and 26<y<143: continue
        box(x,y,rng.randrange(2,8),1,"#a87c5f" if x<80 else "#bc8b65")
    for i in range(6):
        x,y=79+i*29, 171+i*13
        poly([(0,y+22),(x,y),(384,y+4),(384,y+10),(x,y+6),(0,y+29)],"#51474a")
        poly([(0,y+19),(x,y-3),(384,y+1),(384,y+4),(x,y),(0,y+22)],"#c39875")
    c.add_layer("Window and cold sky")
    box(128,25,171,122,"#785648")
    box(126,23,166,116,"#463e42")
    box(134,29,151,102,"#7c9ba3")
    poly([(134,99),(159,89),(183,99),(206,89),(237,94),(269,79),(285,88),(285,131),(134,131)],"#566e77")
    poly([(134,109),(164,101),(184,110),(204,105),(222,110),(253,100),(285,107),(285,131),(134,131)],"#3e565f")
    for x,y,w in [(148,48,31),(177,42,18),(245,58,25),(251,53,19),(209,41,15)]:
        box(x,y,w,2,"#adbec0")
    box(206,29,6,103,"#463e42"); box(134,70,151,5,"#463e42")
    poly([(117,131),(291,131),(305,145),(102,145)],"#dfb98a")
    poly([(102,145),(305,145),(300,153),(109,153)],"#64494a")
    poly([(103,145),(305,145),(303,148),(106,148)],"#f0ca94")
    c.add_layer("Pear and unclaimed washer")
    oval(225,141,53,5,"#9a735c");oval(177,141,30,4,"#a47e60")
    oval(182,137,18,6,"#43424b");oval(183,136,17,5,"#b1b2a6")
    oval(188,137,7,3,"#99775f");box(184,137,3,1,"#eddec2")
    poly([(249,107),(253,96),(256,94),(257,98),(253,109)],"#553f44")
    poly([(254,101),(262,94),(271,95),(266,99),(263,101)],"#53614b")
    oval(230,122,33,21,"#647452")
    oval(237,106,20,25,"#647452")
    oval(232,120,28,19,"#a0a764")
    oval(239,108,15,20,"#a0a764")
    poly([(239,115),(245,111),(249,113),(248,121),(241,128),(236,126)],"#cdca7c")
    for x,y in [(252,119),(249,132),(244,137),(255,129),(259,132),(250,138)]:
        box(x,y,1,1,"#737b4e")
    c.add_layer("Foreground rail and ink edge")
    poly([(0,102),(117,213),(117,222),(0,115)],"#36343c")
    poly([(0,101),(117,210),(117,214),(0,105)],"#625060")
    for x,y in [(14,121),(43,151),(72,179),(101,209)]:
        poly([(x,y),(x+5,y+4),(x+5,256),(x,256)],"#3f3842")
    box(0,0,W,2,"#4b3d45");box(0,254,W,2,"#4b3d45")
    box(0,0,2,H,"#4b3d45");box(382,0,2,H,"#4b3d45")
    return c

if __name__=="__main__":
    c=draw()
    project=OUT/"landing.gpaint"
    png=OUT/"landing.png"
    c.save(project);c.export(png)
    with TemporaryDirectory() as temp:
        again=Path(temp)/"landing.png"
        loaded=Canvas.load(project)
        assert loaded.render()==c.render()
        loaded.export(again)
        assert again.read_bytes()==png.read_bytes()
    print(sha256(png.read_bytes()).hexdigest())

