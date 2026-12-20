"""Local checks for main.py: differential test vs a plain BFS, plus timing.

Run: python3 test_local.py
"""

import random
import time
from collections import deque

from main import solve


def reference(rows):
    """Plain independent BFS over (row, col) pairs."""
    R, C = len(rows), len(rows[0])
    start = goal = None
    for r in range(R):
        for c in range(C):
            if rows[r][c] == "S":
                start = (r, c)
            elif rows[r][c] == "E":
                goal = (r, c)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return dist[(r, c)]
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < R and 0 <= nc < C and rows[nr][nc] != "#" \
                    and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


def random_maze(rnd):
    R = rnd.choice([1, 1, 2, 3, 5, 8, 13, 21])
    C = rnd.choice([1, 1, 2, 3, 5, 8, 13, 21])
    if R * C < 2:
        C = 2
    p = rnd.choice([0.0, 0.1, 0.25, 0.37, 0.5, 0.65])
    cells = ["#" if rnd.random() < p else "." for _ in range(R * C)]
    s, e = rnd.sample(range(R * C), 2)
    cells[s], cells[e] = "S", "E"
    rows = ["".join(cells[r * C:(r + 1) * C]) for r in range(R)]
    return rows


def main():
    rnd = random.Random(20261220)
    for i in range(20000):
        rows = random_maze(rnd)
        chunk = "\n".join(rows).encode()
        got, want = solve(chunk), reference(rows)
        assert got == want, (rows, got, want)
    print("differential: 20000 random mazes OK")

    # Synthetic large maze: 550x550, 25% random walls, S/E opposite corners.
    rnd = random.Random(1)
    R = C = 550
    grid = [bytearray(35 if rnd.random() < 0.25 else 46 for _ in range(C))
            for _ in range(R)]
    grid[0][0] = 83
    grid[R - 1][C - 1] = 69
    chunk = b"\n".join(bytes(row) for row in grid)
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        ans = solve(chunk)
        times.append(time.perf_counter() - t0)
    print(f"synthetic {R}x{C} random-25%: answer {ans}, "
          f"best {min(times) * 1000:.1f} ms, median {sorted(times)[2] * 1000:.1f} ms")


if __name__ == "__main__":
    main()
