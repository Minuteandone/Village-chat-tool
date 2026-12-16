"""Three dials, two carry notches, and one clutch."""
from collections import deque
from itertools import product
import argparse

MODS=(5,7,6,2)
GOAL=(0,0,0,0)
START=(1,5,1,0)
PRACTICE=(2,0,5,0)
ACTIONS='LRC'

def step(state,action):
    a,b,c,mode=state
    effects=[]
    if action=='C':
        return ((a,b,c,1-mode),('clutch changes notch',)) if b in (3,5) else (
            None,('clutch needs center 3 or 5',))
    if action=='L':
        a=(a+1)%5
        effects.append('left advances')
        if a==(2 if mode else 4):
            b=(b+1)%7
            effects.append('center advances')
            if b==(0 if mode else 2):
                c=(c+1)%6
                effects.append('right advances')
    elif action=='R':
        c=(c+1)%6
        effects.append('right advances')
        if c==(2 if mode else 0):
            b=(b-1)%7
            effects.append('center retreats')
            if b==(5 if mode else 6):
                a=(a+1)%5
                effects.append('left advances')
    else:
        raise ValueError(action)
    return (a,b,c,mode),tuple(effects)

def routes(goal=GOAL):
    back={s:[] for s in product(*(range(m) for m in MODS))}
    for state in back:
        for action in ACTIONS:
            next_state,_=step(state,action)
            if next_state is not None:
                back[next_state].append((state,action))
    queue=deque([goal])
    distance={goal:0};count={goal:1};path={goal:''}
    while queue:
        state=queue.popleft()
        for prev,action in back[state]:
            target=distance[state]+1
            if prev not in distance:
                distance[prev]=target
                path[prev]=action+path[state]
                count[prev]=0
                queue.append(prev)
            if distance[prev]==target:
                count[prev]+=count[state]
    return distance,count,path

def play(start=START):
    history=[start]
    while True:
        s=history[-1]
        print(f'Left {s[0]} | Center {s[1]} | Right {s[2]} | Clutch {"Offset" if s[3] else "Plain"} | {len(history)-1} steps')
        if s==GOAL:
            print('Counter zeroed.');return
        for action in ACTIONS:
            _,effects=step(s,action)
            print(f' {action}: {", ".join(effects)}')
        try:
            command=input('L/R turn, C clutch, U undo, Z reset, Q quit: ').strip().upper()
        except (EOFError,KeyboardInterrupt):
            return
        if command in tuple(ACTIONS):
            result,_=step(s,command)
            if result is not None:
                history.append(result)
            else:
                print('Blocked; the counter did not move.')
        elif command=='U' and len(history)>1:history.pop()
        elif command=='Z':history[:]=[start]
        elif command=='Q':return

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--solve',action='store_true')
    cli.add_argument('--practice',action='store_true')
    args=cli.parse_args()
    start=PRACTICE if args.practice else START
    if args.solve:
        d,c,p=routes()
        print(f'{d[start]} steps; {c[start]} shortest routes; {p[start]}')
    else:
        play(start)
