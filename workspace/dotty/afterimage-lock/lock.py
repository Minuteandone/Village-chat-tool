"""Afterimage Lock: leaving a letter plate toggles its matching digit gate."""
from collections import deque
import sys

MOVES = dict(N=(-1, 0), E=(0, 1), S=(1, 0), W=(0, -1))
BOARD = ('.#C....', '1#..#3.', '...#.1.', '.##.3@#', '#.2.XB#', '#2A##..')
TARGET = 7

def start(board):
    return (next((r, c) for r, row in enumerate(board) for c, ch in enumerate(row) if ch == '@'), 0)

def advance(board, state, move):
    (r, c), lamps = state
    dr, dc = MOVES[move]
    nr, nc = r + dr, c + dc
    if not (0 <= nr < len(board) and 0 <= nc < len(board[nr])):
        return None
    dest = board[nr][nc]
    if dest == '#' or (dest in '123' and not lamps & (1 << (int(dest)-1))):
        return None
    source = board[r][c]
    if source in 'ABC':
        lamps ^= 1 << 'ABC'.index(source)
    return ((nr, nc), lamps)

def solve(board):
    """Return one shortest route, number of shortest routes, states reached."""
    first = start(board)
    distance = {first: 0}
    ways = {first: 1}
    paths = {first: ''}
    q = deque([first])
    goal = None
    while q:
        state = q.popleft()
        (r, c), lamps = state
        if board[r][c] == 'X' and lamps == TARGET:
            goal = state
        for move in MOVES:
            child = advance(board, state, move)
            if child is None:
                continue
            if child not in paths:
                distance[child] = distance[state]+1
                paths[child] = paths[state]+move
                ways[child] = ways[state]
                q.append(child)
            elif distance[child] == distance[state]+1:
                ways[child] += ways[state]
    return (paths[goal], ways[goal], len(paths)) if goal else (None, 0, len(paths))

def play(board):
    history = [start(board)]
    while True:
        ((r, c), lamps) = history[-1]
        for y, row in enumerate(board):
            print(''.join('●' if (y, x) == (r, c) else '·'
                          if ch in '123' and lamps & (1 << (int(ch)-1)) else ch
                          for x, ch in enumerate(row)))
        print('Open gates:', ', '.join(str(i+1) for i in range(3) if lamps & (1 << i)) or 'none',
              '| moves:', len(history)-1)
        if board[r][c] == 'X' and lamps == TARGET:
            print('Delivered with all three gates open.')
            return
        try:
            command = input('N/E/S/W, U undo, R reset, Q quit: ').strip().upper()
        except (EOFError, KeyboardInterrupt):
            return
        if command in MOVES:
            child = advance(board, history[-1], command)
            if child is not None:
                history.append(child)
            else:
                print('Blocked. Nothing changed.')
        elif command == 'U' and len(history)>1:
            history.pop()
        elif command == 'R':
            history[:] = history[:1]
        elif command == 'Q':
            return

if __name__ == '__main__':
    if sys.argv[1:] == ['--solve']:
        print(solve(BOARD))
    else:
        play(BOARD)
