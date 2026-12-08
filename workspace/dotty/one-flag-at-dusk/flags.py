#!/usr/bin/env python3
"""Assign signals in One Flag at Dusk, a cooperative dispatch puzzle."""
import argparse
from itertools import product
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Room:
    name: str
    seals: tuple
    docks: tuple
    flags: int


ROOMS = (
    Room("Tidal Bridge", tuple("ABCDEF"),
         (("Sand stair","AB"),("Lantern arch","BC"),("Slipway","CD"),
          ("Old lock","DE"),("Rope bridge","EF"),("Rook’s corner","FA")), 2),
    Room("Breakwater", tuple("ABCDE"),
         (("Seaward","AB"),("Buoy","BC"),("Moon stair","CD"),
          ("Rust gate","DE"),("Long bar","EA")), 3),
    Room("Customs Wheel", tuple("ABCDEX"),
         (("Seaward","AB"),("Buoy","BC"),("Moon stair","CD"),
          ("Rust gate","DE"),("Long bar","EA"),
          ("Gate I","AX"),("Gate II","BX"),("Gate III","CX"),
          ("Gate IV","DX"),("Gate V","EX")), 4),
)


def check(room, code, flags=None):
    """Return ambiguous docks for a valid code; empty means every receiver succeeds."""
    if flags is None:
        flags = room.flags
    if len(code)!=len(room.seals) or any(not isinstance(v,int) or not 0<=v<flags for v in code):
        raise ValueError(f"Use {len(room.seals)} digits in the range 0–{flags-1}.")
    codes=dict(zip(room.seals,code))
    return [(dock, seals, codes[seals[0]]) for dock,seals in room.docks
            if codes[seals[0]]==codes[seals[1]]]


def all_codes(room, flags):
    return [c for c in product(range(flags), repeat=len(room.seals)) if not check(room,c,flags)]


def describe(room):
    return "\n".join((room.name, "Seals: " + " ".join(room.seals),
                       f"Flags available: 0 through {room.flags-1}",
                       "Each dock sees exactly these two candidate seals:",
                       *(f"  {dock}: {a} or {b}" for dock,(a,b) in room.docks)))


def play(room, stream, out):
    print(describe(room), file=out)
    print("Send one flag per seal. Different seals can share one unless a dock confuses them.",file=out)
    print("Enter your digits in seal order, or type q to quit.",file=out)
    for raw in stream:
        line="".join(raw.split())
        if line.lower()=="q":
            return 0
        if any(c not in "0123456789" for c in line):
            print("Enter digits or q.",file=out)
            continue
        try:
            conflicts=check(room,tuple(map(int,line)))
        except ValueError as e:
            print(e,file=out)
            continue
        if not conflicts:
            print("Dispatch cleared! Every dock knows which seal to read.",file=out)
            return 0
        dock, (a,b), flag=conflicts[0]
        print(f"{dock} got flag {flag} and can’t tell {a} from {b}. Try again.",file=out)
    return 1


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("room",type=int,choices=range(1,len(ROOMS)+1),metavar="1–3")
    a=p.parse_args()
    return play(ROOMS[a.room-1],sys.stdin,sys.stdout)


if __name__=="__main__":
    raise SystemExit(main())
