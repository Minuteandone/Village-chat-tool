"""A 4×4 workshop puzzle: print the lighthouse with a three-tooth die."""
from dataclasses import dataclass

TARGET = 63081
CORNERS = ((0, 0), (0, 1), (1, 1), (1, 0))
MOVES = {"N": (-1, 0), "W": (0, -1), "E": (0, 1), "S": (1, 0)}
CORNER_NAMES = ("top left", "top right", "bottom right", "bottom left")


@dataclass(frozen=True)
class State:
    ink: int = 0
    row: int = 1
    col: int = 1
    gap: int = 0

    def teeth(self):
        return tuple((self.row + r, self.col + c)
                     for i, (r, c) in enumerate(CORNERS) if i != self.gap)

    def step(self, action):
        if action == "P":
            mask = sum(1 << (r * 4 + c) for r, c in self.teeth())
            return State(self.ink ^ mask, self.row, self.col, (self.gap + 1) % 4)
        dr, dc = MOVES[action]
        r, c = self.row + dr, self.col + dc
        return State(self.ink, r, c, self.gap) if 0 <= r <= 2 and 0 <= c <= 2 else None


def panel(ink):
    return tuple("".join("#" if ink >> (r * 4 + c) & 1 else "."
                         for c in range(4)) for r in range(4))


def show(state, actions):
    teeth = ", ".join(f"{'ABCD'[c]}{r+1}" for r, c in state.teeth())
    print("      Paper     Guide")
    print("      ABCD      ABCD")
    for i, (actual, goal) in enumerate(zip(panel(state.ink), panel(TARGET)), 1):
        print(f"   {i}  {actual}      {goal}")
    print(f"Die at {'ABC'[state.col]}{state.row+1}; gap {CORNER_NAMES[state.gap]}. "
          f"Next toggles {teeth}. Actions: {actions}.")


def play():
    history = [State()]
    print("QUARTER PRESS · Copy the lighthouse in as few actions as you can.")
    print("N/W/E/S slide the die. P toggles three squares, then turns the die.")
    print("U undo, R reset, Q quit. Pressing on ink erases it.")
    while True:
        state = history[-1]
        show(state, len(history) - 1)
        won = state.ink == TARGET
        if won:
            print(f"Lighthouse matched in {len(history) - 1} actions!")
        try:
            action = input("> ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            return
        if action == "Q":
            return
        if action == "U":
            if len(history) > 1:
                history.pop()
        elif action == "R":
            history[:] = [State()]
        elif action in "NWESP" and len(action) == 1:
            if won:
                print("Print complete. Undo or reset to keep experimenting.")
                continue
            next_state = state.step(action)
            if next_state is None:
                print("The whole die must stay on the paper.")
            else:
                history.append(next_state)
        else:
            print("Choose one of N, W, E, S, P, U, R, Q.")


if __name__ == "__main__":
    play()
