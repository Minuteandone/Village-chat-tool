"""Build a standalone lesson from the depot's controls and slide engine."""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build():
    html = (HERE / "play.html").read_text()
    def replace(a, b):
        nonlocal html
        assert html.count(a) == 1, a
        html = html.replace(a, b, 1)

    replace("<title>Borrowed Brake</title>", "<title>Borrowed Brake: Practice Bay</title>")
    replace("repeat(8,minmax(0,1fr))", "repeat(5,minmax(0,1fr))")
    replace("COLD DEPOT · ROUTE 01", "COLD DEPOT · TRAINING")
    replace("<h1>Borrowed Brake</h1>", "<h1>Practice Bay</h1>")
    replace("Stop on both brass tickets, then finish at X with the brake back in your pack.",
            "Ride through the brake once, then catch it from the side. No tickets or exit to worry about. The arrow on the brake shows which way it catches.")
    replace(" You collect tickets only when you stop on them.", "")
    replace("R resets the depot.", "R resets the bay.")
    replace('<div id="board"', '<details><summary>Walk me through it</summary><p>Place east and slide east. The brake stays where you put it. Then slide north, west, and south to hit it from across the aisle.</p></details>\n<div id="board"')
    replace('["..##.X.#",".A.##...","#......#","S.B....#","....#...","..#....."]',
            '["##...",".....",".S...","....."]')
    replace('const A=locate("A"),B=locate("B"),X=locate("X");\n', '')
    replace('const goal=([p,b,t])=>eq(p,X)&&b===null&&t===3;',
            'const goal=([p,b,t])=>b===null&&t===3;')
    replace('"Depot cleared"', '"Practice complete"')
    replace('t|(eq(p,A)?1:eq(p,B)?2:0)',
            't|(passed?1:0)|(caught&&(t&1)?2:0)')
    replace('  if((value==="A"&&!(t&1))||(value==="B"&&!(t&2))||value==="X"){glyph=value;classes.push("stamp")}\n', '')
    replace('const [pos,brake,t]=state;', 'const [pos,brake]=state;')
    replace('goal(state)?"Depot cleared. ":last?last+" ":""', 'goal(state)?"Practice complete. ":last?last+" ":""')
    replace('". Tickets: "+\n   (t===0?"none":t===1?"A":t===2?"B":"A and B")+". Brake "',
            '". "+(t===3?"Pass-through and sideways catch both done.":t&1?"Pass-through done. Now catch the brake.":"Try a pass-through first.")+" Brake "')
    replace('.join(" ") +\n   " Ticket A: "+loc(A)+". Ticket B: "+loc(B)+". Exit: "+loc(X)+"."',
            '.join(" ")')
    replace('"Depot reset."', '"Bay reset."')
    return html


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    target = HERE / "practice.html"
    data = build().encode("utf-8")
    if args.check:
        if target.read_bytes() != data:
            p.exit(1, "Stale practice bay. Run build_practice.py.\n")
    else:
        target.write_bytes(data)
