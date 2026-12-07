"""Build the two-player Letter handout from the same rooms as the game."""
import json
from pathlib import Path
from subprocess import check_output
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
rooms = json.loads(check_output(
    ["node", "-p", "JSON.stringify(require('./core.js').levels)"], cwd=HERE
))
pdf = Canvas(sys.argv[1] if len(sys.argv) > 1 else str(HERE / "listening-party.pdf"),
             pagesize=letter, invariant=1)
pdf.setTitle("Hollow Post: Listening Party")
pdf.setAuthor("dotty workshop")
width, height = letter
ink, teal, grey = map(HexColor, ("#212831", "#1e5757", "#505d63"))
rule, wash, wall, station, socket, paper = map(HexColor, (
    "#97a1a3", "#e9efea", "#dce0e2", "#dcecea", "#f4e8d3", "#ffffff"
))
tops = (149, 340, 531)

def word(x, y, s, size=11, font="Helvetica", color=ink, center=False):
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    (pdf.drawCentredString if center else pdf.drawString)(x, height - y, s)

def line(x, y, xx, yy, color=rule):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(.7)
    pdf.line(x, height-y, xx, height-yy)

def tile(x, y, w, h, text="", fill=paper, font="Helvetica-Bold", size=11):
    pdf.setFillColor(fill)
    pdf.setStrokeColor(rule)
    pdf.setLineWidth(.55)
    pdf.rect(x, height-y-h, w, h, fill=1, stroke=1)
    word(x+w/2, y+h/2+size*.35, text, size=size, font=font, center=True)

def page_head(label, subtitle, steps):
    word(38, 38, label, 10, "Helvetica-Bold", teal)
    word(38, 74, "Hollow Post", 36, "Times-Bold")
    word(239, 73, subtitle, 18, "Times-Italic", teal)
    for i, value in enumerate(steps):
        word(38, 96+15*i, value, 10.5)

def footer(page, line1):
    line(38, 746, 574, 746)
    word(38, 762, line1, 9.2, color=grey)
    word(540, 763, f"{page} / 2", 10, "Helvetica-Bold", teal)

page_head("01 / LISTENER", "A two-person pencil game", [
    "Give page 2 to the keeper without looking. Two different numbered sockets in each room hide chimes.",
    "Ask for a letter, then write down both distances. Count shortest open steps, up/down/left/right.",
    "Dots are open; # is a wall. Equal distances are possible. Mark the two sockets you think are hiding chimes.",
])
for i, (room, top) in enumerate(zip(rooms,tops)):
    line(38, top, 574, top)
    word(38, top+22, f"{i+1}.  {room['name']}", 18, "Times-Bold")
    for y, row in enumerate(room["rows"]):
        for x, symbol in enumerate(row):
            fill = wall if symbol == "#" else station if symbol.isalpha() else socket if symbol.isdigit() else paper
            tile(42+x*24,top+35+y*24,24,24,symbol,fill)
    word(278, top+22, f"{room['budget']} new pings", 12, "Helvetica-Bold", teal)
    word(278, top+45, "STATION", 8.5, "Helvetica-Bold", grey)
    word(370, top+45, "TWO DISTANCES (steps)", 8.5, "Helvetica-Bold", grey)
    for j in range(room["budget"]):
        y=top+51+j*24
        tile(278,y,68,20)
        tile(370,y,44,20)
        word(431,y+14,"and",9,color=grey)
        tile(457,y,44,20)
    yy=top+132
    word(278, yy+15, "My two sockets:", 11, "Helvetica-Bold")
    tile(382,yy,40,23)
    tile(431,yy,40,23)
footer(1, "Rereading a station you already used is free. Choose new stations based on what you've heard.")
pdf.showPage()

page_head("02 / KEEPER ONLY", "Distances and hidden sockets", [
    "Use the suggested hidden pair or secretly choose any two distinct sockets. Keep them fixed during play.",
    "When the listener asks for a station, read across that row to your two columns.",
    "Say the two values low to high without naming their sockets. Give both values even if they match.",
])
for i, (room, top) in enumerate(zip(rooms,tops)):
    line(38, top, 574, top)
    word(38, top+22, f"{i+1}.  {room['name']}", 18, "Times-Bold")
    x0, y0, col, row = 42, top+35, 34, 20
    tile(x0,y0,52,row,"Socket",wash)
    for x, label in enumerate(room["sockets"]):
        tile(x0+52+x*col,y0,col,row,label,socket)
    for y, probe in enumerate(room["probes"],1):
        tile(x0,y0+y*row,52,row,probe,station)
        for x, label in enumerate(room["sockets"]):
            tile(x0+52+x*col,y0+y*row,col,row,str(room["counts"][probe][label]),paper)
    word(404, top+53, "Suggested sockets", 10, "Helvetica-Bold", grey)
    word(404, top+74, " and ".join(room["target"]), 15, "Helvetica-Bold", teal)
    word(404, top+101, "Or write your own:", 10, color=grey)
    tile(404,top+109,34,21)
    tile(446,top+109,34,21)
footer(2, "Replay: swap jobs and choose new sockets. All pairs can be found within each room's budget.")
pdf.showPage()
pdf.save()
