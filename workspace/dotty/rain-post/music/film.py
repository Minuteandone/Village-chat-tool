"""Render the small animated postal window. Requires Pillow and FFmpeg."""
import argparse
import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, FRAMES = 240, 144, 16, 220
DIR = Path(__file__).resolve().parent
FONT = ImageFont.load_default()
SUN = (238, 191, 117)
SKIES = [
    ((98, 156, 160), (250, 207, 144)),
    ((42, 74, 100), (123, 158, 171)),
    ((104, 128, 140), (197, 206, 194)),
    ((70, 116, 133), (231, 188, 135)),
    ((56, 83, 106), (191, 151, 111)),
]
rng = random.Random(26)
DROPS = [(rng.randrange(W+20), rng.randrange(112), rng.randrange(43,81)) for _ in range(46)]
GRASS = [(rng.randrange(4,W-4),rng.randrange(105,124),rng.randrange(2,5)) for _ in range(35)]
LABELS = ["SUN", "RAIN", "FOG", "SUN / RAIN / FOG", "ONE LAST DROP"]


def mix(color, other, amount):
    return tuple(round(a+(b-a)*amount) for a,b in zip(color,other))


def easing(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def frame(index):
    seconds = index/FPS
    panel = min(4, int(seconds//3))
    reveal = easing((seconds % 3)/.6)
    upper, lower = SKIES[panel]
    if panel:
        upper = mix(SKIES[panel-1][0],upper,reveal)
        lower = mix(SKIES[panel-1][1],lower,reveal)
    rain = (0,1,0,.53,0)[panel]
    fog = (0,.05,.85,.38,.18)[panel]
    light = (1,.16,.07,.70,.26)[panel]
    if panel:
        rain = (0,1,0,.53,0)[panel-1]*(1-reveal)+rain*reveal
        fog = (0,.05,.85,.38,.18)[panel-1]*(1-reveal)+fog*reveal
        light = (1,.16,.07,.70,.26)[panel-1]*(1-reveal)+light*reveal

    im = Image.new("RGB",(W,H))
    d = ImageDraw.Draw(im)
    for y in range(101):
        col = mix(upper,lower,y/100)
        d.line((0,y,W,y),fill=col)
    if light > .12:
        x,y = 51 + int(seconds/2),44
        for r, strength in [(26,.2),(21,.32),(15,.56),(11,1)]:
            d.ellipse((x-r,y-r,x+r,y+r),fill=mix(mix(upper,lower,.44),SUN,strength*light))
    far = mix((87,124,128),(159,180,181),fog)
    d.polygon([(0,82),(15,72),(43,67),(63,72),(82,78),(105,62),(119,57),(148,70),(176,68),(203,81),(225,72),(239,74),(239,113),(0,113)],fill=far)
    near = mix((58,98,102),(137,164,165),fog)
    d.polygon([(0,94),(30,84),(62,89),(83,81),(112,84),(136,91),(170,82),(209,85),(239,97),(239,126),(0,126)],fill=near)
    # Pines at the edge of the path.
    for x, y, h in ((15,99,24),(25,101,30),(36,102,18),(196,100,23),(211,104,25),(224,99,37),(234,100,22)):
        col = mix((44,83,88),(135,161,160),fog)
        d.rectangle((x,y-h+8,x+1,y),fill=col)
        for jj in range(3):
            tip = y-h+jj*5
            width = jj*2+h//9
            d.polygon([(x,tip),(x-width,tip+12),(x+width,tip+12)],fill=col)
    if fog > .08:
        haze = Image.new("RGBA",(W,H))
        hd = ImageDraw.Draw(haze)
        for i in range(6):
            x = int((seconds*(4+i/2)+i*49)%310)-54
            y = 76+3*i+int(2*math.sin(seconds+i))
            for offset in (0,310):
                hd.ellipse((x+offset-36,y,x+offset+56,y+8+i%3),fill=(206,223,216,int(fog*(62-i*4))))
        im = Image.alpha_composite(im.convert("RGBA"),haze).convert("RGB")
        d = ImageDraw.Draw(im)
    d.polygon([(0,104),(36,103),(57,100),(76,102),(107,101),(125,97),(144,101),(174,99),(209,104),(240,102),(240,126),(0,126)],fill=mix((42,76,71),(94,121,115),fog*.5))
    path = mix((181,156,116),(152,171,170),rain*.75+fog*.16)
    d.polygon([(118,102),(141,102),(152,108),(175,116),(196,126),(118,126),(104,117),(109,108)],fill=path)
    d.line([(118,102),(109,108),(104,117),(118,126)],fill=mix(path,(72,91,85),.25),width=2)
    for x,y,v in GRASS:
        if not 102 <= x <= 189:
            d.line((x,y,x+1,y-v),fill=mix((73,109,76),(149,174,150),fog*.4))
    # Office, roof shadow, carved sign and golden crossbar.
    d.rectangle((79,67,154,104),fill=(82,56,51))
    d.rectangle((81,71,152,102),fill=mix((175,115,76),(107,91,80),rain*.45))
    for x in range(84,152,6):
        d.line((x,72,x,102),fill=(140,94,68))
    d.rectangle((134,51,141,66),fill=(105,77,71))
    d.polygon([(69,71),(91,53),(145,53),(162,71),(156,75),(75,75)],fill=(51,57,70))
    d.line([(71,70),(92,54),(145,54),(160,70)],fill=(119,105,108),width=2)
    for y in (59,64,69):
        d.line((91-(y-56),y,145+(y-56),y),fill=(72,72,86))
    d.rectangle((115,82,135,102),fill=(58,62,69))
    d.rectangle((117,84,133,102),fill=(79,88,86))
    d.rectangle((125,89,130,95),fill=(61,72,73))
    d.point((130,97),fill=SUN)
    d.rectangle((87,79,108,96),fill=(70,52,49))
    glow = mix((196,110,61),(255,220,132),.55+.45*light)
    d.rectangle((89,81,106,94),fill=glow)
    d.line((96,81,96,94),fill=(111,76,59))
    d.line((89,87,106,87),fill=(111,76,59))
    d.rectangle((102,63,132,74),fill=(242,220,164))
    d.text((105,63),"POST",font=FONT,fill=(63,49,50))
    # Mailbox in the foreground and occasional wet highlights on the path.
    d.rectangle((177,107,179,123),fill=(96,70,59))
    d.rounded_rectangle((171,103,186,111),radius=3,fill=(142,67,61))
    d.line((174,106,183,106),fill=(250,205,128))
    for x,y,speed in DROPS[:round(len(DROPS)*rain)]:
        yy = int((y+speed*seconds)%119)
        xx = (x-yy//6)%(W+10)-4
        if 67<xx<161 and 54<=yy<104:
            continue
        d.line((xx,yy,xx-2,yy+5),fill=mix((109,153,178),(188,223,227),rain*.65))
    if rain > .22:
        for x,y,phase in [(118,112,1),(143,109,2),(164,120,4),(181,124,0)]:
            r = int((index+phase*3)%10/2)
            d.ellipse((x-r,y-1,x+r,y+1),outline=mix(path,(209,217,201),.52-r*.06))
    if panel==4 and seconds < 12.85:
        yy = 75 + int((seconds-12)*45)
        d.line((157,yy,156,yy+3),fill=(207,226,220))

    d.rectangle((0,127,W,H),fill=(41,51,59))
    d.line((0,127,W,127),fill=(180,162,113))
    d.text((8,130),"MILL LANE",font=FONT,fill=(226,212,162))
    label = LABELS[panel]
    d.text((W-8-d.textlength(label,font=FONT),130),label,font=FONT,fill=(238,237,221))
    return im


def render(dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
           "-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-","-i",str(DIR/"after-delivery.mp3"),
           "-map","0:v:0","-map","1:a:0","-vf","scale=480:288:flags=neighbor","-c:v","libx264",
           "-pix_fmt","yuv420p","-crf","24","-c:a","aac","-b:a","48k","-shortest",
           "-movflags","+faststart",str(dest)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        for i in range(FRAMES):
            process.stdin.write(frame(i).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg failed")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,nargs="?",default=Path("postal-window.mp4"))
    parser.add_argument("--poster",type=Path,help="also write a still from the combined cue")
    args=parser.parse_args()
    render(args.output)
    if args.poster:
        frame(155).resize((480,288),Image.Resampling.NEAREST).save(args.poster)
