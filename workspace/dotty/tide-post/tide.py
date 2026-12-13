"""Tide Post, a one-board terminal puzzle. No dependencies."""
from collections import deque
from dataclasses import dataclass

BOARD = ("S.0###", "#.B###", "##21##", "0...#.", "E##B1P")
MOVES = {"n": (-1, 0), "e": (0, 1), "s": (1, 0), "w": (0, -1), ".": (0, 0)}


@dataclass(frozen=True)
class State:
    row: int = 0
    col: int = 0
    phase: int = 0
    parcel: bool = False


def won(state):
    return state.parcel and BOARD[state.row][state.col] == "E"


def step(state, action):
    """Return (next state, reason); a rejected action never advances the clock."""
    if won(state):
        return state, "Already delivered. Undo or reset to keep playing."
    if action not in MOVES:
        return state, "Use n/e/s/w to walk or . to wait."
    if action == "." and BOARD[state.row][state.col] != "B":
        return state, "You can only wait on a bench (B)."
    dr, dc = MOVES[action]
    row, col = state.row + dr, state.col + dc
    if not (0 <= row < len(BOARD) and 0 <= col < len(BOARD[row])):
        return state, "Beyond the quay."
    tile = BOARD[row][col]
    phase = (state.phase + 1) % 3
    if tile == "#":
        return state, "A wall blocks the way."
    if tile.isdigit() and phase != int(tile):
        return state, f"Gate {tile} needs arrival phase {tile}; your next phase is {phase}."
    if tile == "E" and not state.parcel:
        return state, "Pick up the parcel (P) before heading to the exit."
    next_state = State(row, col, phase, state.parcel or tile == "P")
    reason = "Parcel delivered!" if won(next_state) else (
        "Picked up the parcel." if next_state.parcel and not state.parcel else "")
    return next_state, reason


def solve(actions=MOVES):
    """Return (shortest length, count of shortest routes, one route, reachable states)."""
    actions = tuple(actions)
    start = State()
    queue = deque([start])
    seen = {start: (0, 1, "")}
    best, count, example = None, 0, None
    while queue:
        state = queue.popleft()
        depth, ways, trail = seen[state]
        if won(state):
            if best is None:
                best, example = depth, trail
            if best == depth:
                count += ways
            continue
        for action in actions:
            nxt, _ = step(state, action)
            if nxt == state:
                continue
            if nxt not in seen:
                seen[nxt] = depth + 1, ways, trail + action
                queue.append(nxt)
            elif seen[nxt][0] == depth + 1:
                distance, prior, route = seen[nxt]
                seen[nxt] = distance, prior + ways, route
    return best, count, example, len(seen)


def render(state, count):
    rows = [list(row) for row in BOARD]
    if state.parcel:
        rows[4][5] = "."
    rows[state.row][state.col] = "@"
    return "\n".join(" ".join(row) for row in rows) + (
        f"\nPhase {state.phase} → {(state.phase + 1) % 3} | Actions {count}"
        f" | Parcel: {'held' if state.parcel else 'waiting at P'}")


def play():
    history = [State()]
    print("TIDE POST · Reach P, then deliver at E. Gates check the NEXT phase.")
    print("B bench · . wait · n/e/s/w walk · u undo · r reset · q quit")
    while True:
        print(render(history[-1], len(history) - 1))
        try:
            action = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return
        if action == "q":
            return
        if action == "r":
            history[:] = [State()]
        elif action == "u":
            if len(history) > 1:
                history.pop()
        else:
            nxt, why = step(history[-1], action)
            if nxt != history[-1]:
                history.append(nxt)
            if why:
                print(why)


if __name__ == "__main__":
    play()
