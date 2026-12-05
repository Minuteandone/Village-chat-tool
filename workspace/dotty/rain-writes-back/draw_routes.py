"""Draw the exact pre-drop surfaces and routes of drop 62."""
import argparse
from pathlib import Path
from random import Random
from rain import H, W, rain_once, run

SEED, DROP = 168, 62
CELL, TOP = 13, 130
INK, MUTED, MINT, GOLD = "#f1f7df", "#b9ccca", "#b4ffd6", "#ffc280"
SCALE = ("#283b4b", "#31495a", "#365b63", "#3f6b68",
         "#5a7b6c", "#788a70", "#94a17e", "#b5b88c")


def sample(strength):
    rng = Random(SEED ^ 0xa091)
    columns = [rng.randrange(W) for _ in range(DROP)]
    _, grid, _ = run(SEED, DROP-1, strength, drops=columns)
    surface = [row[:] for row in grid]
    return surface, rain_once(grid, columns[-1], strength)


def svg():
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 752 516" role="img" aria-labelledby="title desc">',
             '<title id="title">Drop 62: the last step disappears</title>',
             '<desc id="desc">Two maps show the same raindrop on the same hill. Without erosion it moves from height 33 to 25 and exits. With prior erosion the last move would be from 25 to 25, so it stops a row early.</desc>',
             '<rect width="752" height="516" rx="19" fill="#102730"/>']
    emit = lines.append

    def text(x,y,value,size,color=INK,font="sans-serif",weight=400):
        emit(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')

    text(24,31,"RAIN WRITES BACK / FIELD PLATE 01",13,GOLD,"monospace",700)
    text(24,67,"The last step disappears",35,INK,"serif",700)
    text(24,93,"Same hill. Same storm. The 62nd drop starts in the same place.",16,MUTED)
    for panel, x0 in enumerate((32,408)):
        g,d=sample(panel)
        color=(MINT,GOLD)[panel]
        emit(f'<rect x="{x0-8}" y="101" width="328" height="361" rx="13" fill="#172f37" stroke="#466164"/>')
        text(x0,120,("No erosion","After 61 eroding drops")[panel],15,INK,weight=700)
        for j,palette in enumerate(SCALE):
            cells=[(x0+x*CELL,TOP+y*CELL) for y,row in enumerate(g) for x,v in enumerate(row)
                   if min(len(SCALE)-1,v//31)==j]
            cmd="".join(f"M{x} {y}h{CELL}v{CELL}h-{CELL}Z" for x,y in cells)
            emit(f'<path fill="{palette}" d="{cmd}"/>')
        # A grid remains visible so each trace point can be tied to a cell.
        paths="".join(f"M{x0+i*CELL} {TOP}v{H*CELL}" for i in range(W+1))
        paths+="".join(f"M{x0} {TOP+i*CELL}h{W*CELL}" for i in range(H+1))
        emit(f'<path d="{paths}" stroke="#102730" stroke-opacity=".37" stroke-width=".7"/>')
        def center(x,y):
            return x0+(x+.5)*CELL, TOP+(y+.5)*CELL
        coords=" ".join(f"{x:g},{y:g}" for x,y in (center(*pt) for pt in d.route))
        for stroke, width in (("#14232e",7),(color,3.5)):
            emit(f'<polyline fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" points="{coords}"/>')
        start=center(*d.route[0])
        end=center(*d.route[-1])
        emit(f'<circle cx="{start[0]}" cy="{start[1]}" r="4.4" fill="{color}" stroke="#102730" stroke-width="1.3"/>')
        if d.outlet:
            emit(f'<circle cx="{end[0]}" cy="{end[1]}" r="4.9" fill="{color}" stroke="#102730" stroke-width="1.3"/>')
        else:
            emit(f'<rect x="{end[0]-4.2}" y="{end[1]-4.2}" width="8.4" height="8.4" rx="1" fill="{color}" stroke="#102730" stroke-width="1.2"/>')
        # Frame around the very last pair, including the unreachable outlet.
        a,b=center(19,16)
        emit(f'<rect x="{a-8}" y="{b-8}" width="16" height="29" rx="1" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="2 2"/>')
        text(x0,390,("33 → 25","25 = 25")[panel],23,color,"monospace",700)
        text(x0,413,("Downhill. The drop reaches the bottom.","Level. The drop stops one row short.")[panel],14)
        text(x0,438,f"{len(d.route)-1} moves",13,MUTED)
    text(24,485,"ELEVATION",12,MUTED,"monospace",700)
    for i,c in enumerate(SCALE):
        emit(f'<rect x="{108+i*11}" y="475" width="11" height="12" fill="{c}"/>')
    text(206,485,"Low → high (same scale in both maps)",12,MUTED)
    text(472,485,"Dashed box: last two cells",12,MUTED)
    lines.append("</svg>")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.write_text(svg(),encoding="utf-8")
