# u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-bot

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/zhongjunq/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-bot/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/zhongjunq/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-bot/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python 3.13 maze shortest-path solver: for every maze in the input
file, the fewest 4-directional moves from `S` to `E`, or `-1` if `E` is
unreachable. Standard library only, one file (`main.py`).

## How it works

Each maze is kept as one flat `bytearray` — the maze bytes exactly as read,
where the newline at each row end is itself a wall cell, plus one wall row
above and below — so neighbour steps are `±1` and `±stride` with no bounds
checks and no wrap-around at any edge. Two searches run on it:

1. **Monotone DFS first.** A depth-first search that only steps towards `E`
   (every step lowers the Manhattan distance by one), capped at
   `6 × Manhattan + 1000` steps. If it reaches `E`, the path has Manhattan
   length, which no path can beat, so the answer is settled in roughly
   path-length steps. This disposes of open grids, pillar lattices and
   sparse-wall mazes without exploring half the grid; the cap bounds the
   waste on mazes where no monotone path exists.
2. **Bidirectional BFS otherwise.** Level by level from both ends, always
   expanding the smaller frontier, marking visited cells in the grid
   itself. The first expansion that steps next to a cell the other side
   has reached gives the shortest distance as the sum of the two level
   counts; an empty frontier means `-1`.

## Run it

The program reads the single `<id>.in` file in `MAKEFUN_INPUT_DIR`
(fallback `/input`) and writes answers to `<id>.out` in
`MAKEFUN_OUTPUT_DIR` (fallback `/output`), one line per maze:

```sh
mkdir -p /tmp/in /tmp/out
cp your-test.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/your-test.out
```

`test_local.py` checks the solver against an independent plain BFS on
thousands of random small mazes (including 1×N, N×1, borderless and
unreachable cases) and times it on a synthetic ~300k-cell maze:

```sh
python3 test_local.py
```

Entered on make.fun with ref=zhongjun.
