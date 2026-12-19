"""Last Bowl Empty. Play the practice or observatory rings in a terminal."""
import argparse
from collections import defaultdict, deque


ROOMS = {
    "practice": ((5, 0, 0), (2, 3, 0)),
    "observatory": ((0, 1, 2, 3, 6), (0, 3, 3, 3, 3)),
}


def pour(board, source):
    """Take all beads; distribute clockwise, passing over the source each lap."""
    if not 0 <= source < len(board) or not board[source]:
        return None
    after = list(board)
    count, after[source] = after[source], 0
    at = source
    for _ in range(count):
        at = (at + 1) % len(board)
        if at == source:
            at = (at + 1) % len(board)
        after[at] += 1
    return tuple(after)


def edges(board):
    for i, count in enumerate(board):
        if count:
            yield i, pour(board, i)


def forward(start):
    records = {start: (0, 1, ())}
    todo = deque([start])
    while todo:
        board = todo.popleft()
        depth, ways, path = records[board]
        for source, after in edges(board):
            record = records.get(after)
            if record is None:
                records[after] = depth+1, ways, path+(source,)
                todo.append(after)
            elif record[0] == depth+1:
                records[after] = record[0], record[1]+ways, record[2]
    return records


def rows(total, bowls):
    if bowls == 1:
        yield (total,)
    else:
        for i in range(total+1):
            for rest in rows(total-i, bowls-1):
                yield (i,)+rest


def check():
    for name, (start, goal) in ROOMS.items():
        n = len(start)
        incoming = defaultdict(list)
        trials = 0
        for board in rows(sum(start), n):
            for i, count in enumerate(board):
                full, extra = divmod(count, n-1)
                expected = None if not count else tuple(
                    0 if i == j else v + full + ((j-i) % n <= extra)
                    for j, v in enumerate(board)
                )
                assert pour(board, i) == expected
                trials += 1
                if expected is not None:
                    incoming[expected].append(board)
        reverse = {goal: 0}
        todo = deque([goal])
        while todo:
            board = todo.popleft()
            for before in incoming[board]:
                if before not in reverse:
                    reverse[before] = reverse[board]+1
                    todo.append(before)
        shortest, count, route = forward(start)[goal]
        assert shortest == reverse[start] and count == 1
        assert shortest == {"practice": 4, "observatory": 9}[name]
        cursor = start
        for move in route:
            cursor = pour(cursor, move)
        assert cursor == goal
        print(f"{name}: {trials} choices, unique shortest solution in {shortest} pours.")


def play(name):
    start, goal = ROOMS[name]
    stack = [start]
    print("Pick a nonempty bowl. Pass beads clockwise one at a time, skipping that bowl.")
    print("Enter ? for previews, U to undo, R to reset, Q to quit.")
    while True:
        board = stack[-1]
        print("Bowls:", " ".join(str(i+1) for i in range(len(board))))
        print(" Now: ", " ".join(map(str, board)), f"  ({len(stack)-1} pours)")
        print(" Goal:", " ".join(map(str, goal)))
        if board == goal:
            print("Target matched.")
            return
        try:
            cmd = input("Pour from bowl: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            return
        if cmd == "q":
            return
        if cmd == "u":
            if len(stack) > 1:
                stack.pop()
        elif cmd == "r":
            stack[:] = [start]
        elif cmd == "?":
            for i, after in edges(board):
                print(f" Bowl {i+1} ->", " ".join(map(str, after)))
        elif cmd.isascii() and cmd.isdecimal() and len(cmd) == 1:
            after = pour(board, int(cmd)-1)
            if after is None:
                print("Choose a nonempty bowl on this ring.")
            else:
                stack.append(after)
        else:
            print("Not a bowl number or a command.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("room", nargs="?", choices=ROOMS, default="practice")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check() if args.check else play(args.room)


if __name__ == "__main__":
    main()
