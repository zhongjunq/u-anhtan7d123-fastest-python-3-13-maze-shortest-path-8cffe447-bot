"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Reads the single ``<id>.in`` file in MAKEFUN_INPUT_DIR (fallback /input),
which holds one or more mazes separated by exactly one empty line, and
writes one answer per maze to ``<id>.out`` in MAKEFUN_OUTPUT_DIR
(fallback /output): the fewest 4-directional moves from S to E, or -1.

Method, per maze:
  1. A capped depth-first search that only steps towards E (each step
     lowers the Manhattan distance by one).  If it reaches E, that path
     has Manhattan length, which no path can beat, so it is optimal.
     This settles open grids, pillar lattices and sparse-wall mazes in
     roughly path-length steps instead of exploring half the grid.
  2. Otherwise, a bidirectional breadth-first search, one whole level
     at a time, always expanding the smaller frontier.  The first time
     an expansion steps next to a cell the other side has reached, the
     two level counts sum to the shortest distance.

The grid is one flat bytearray: the maze bytes as read (the newline at
each row end is itself a wall cell, so left/right steps never wrap),
plus one wall row above and below, so neighbour steps are +-1 and
+-stride with no bounds checks.  Unvisited open cells stay '.' (46);
the two searches mark their cells 1 and 2.
"""

import os


def solve(chunk):
    """Shortest S->E distance for one maze given as raw bytes, or -1."""
    nl = chunk.find(10)
    cols = nl if nl >= 0 else len(chunk)
    stride = cols + 1
    wall_row = b"#" * stride
    grid = bytearray(wall_row)
    grid += chunk
    grid += b"\n"
    grid += wall_row
    start = grid.find(83)  # 'S'
    goal = grid.find(69)  # 'E'
    sr, sc = divmod(start, stride)
    er, ec = divmod(goal, stride)
    manh = abs(er - sr) + abs(ec - sc)
    if manh == 1:
        return 1

    # 1. Monotone DFS towards E, capped so a maze with no monotone path
    #    wastes only a bounded number of steps before the BFS below.
    dr = stride if er > sr else -stride
    sgn_r = 1 if er > sr else -1
    dc = 1 if ec > sc else -1
    cap = 6 * manh + 1000
    grid[start] = 1
    stack = [(start, sr, sc)]
    steps = 0
    g = grid
    while stack:
        u, r, c = stack.pop()
        steps += 1
        if steps > cap:
            break
        if r != er:
            v = u + dr
            cell = g[v]
            if cell == 69:
                return manh
            if cell == 46:
                g[v] = 1
                stack.append((v, r + sgn_r, c))
        if c != ec:
            v = u + dc
            cell = g[v]
            if cell == 69:
                return manh
            if cell == 46:
                g[v] = 1
                stack.append((v, r, c + dc))
    else:
        # Stack exhausted: no monotone path exists; BFS decides.
        pass

    # 2. Bidirectional level-by-level BFS on a fresh grid.
    grid = bytearray(wall_row)
    grid += chunk
    grid += b"\n"
    grid += wall_row
    grid[start] = 1
    grid[goal] = 2
    g = grid
    fa = [start]
    fb = [goal]
    da = db = 0
    W = stride
    while fa and fb:
        if len(fb) < len(fa):
            db += 1
            nxt = []
            ap = nxt.append
            for u in fb:
                v = u - 1
                cell = g[v]
                if cell == 46:
                    g[v] = 2
                    ap(v)
                elif cell == 1:
                    return da + db
                v = u + 1
                cell = g[v]
                if cell == 46:
                    g[v] = 2
                    ap(v)
                elif cell == 1:
                    return da + db
                v = u - W
                cell = g[v]
                if cell == 46:
                    g[v] = 2
                    ap(v)
                elif cell == 1:
                    return da + db
                v = u + W
                cell = g[v]
                if cell == 46:
                    g[v] = 2
                    ap(v)
                elif cell == 1:
                    return da + db
            fb = nxt
        else:
            da += 1
            nxt = []
            ap = nxt.append
            for u in fa:
                v = u - 1
                cell = g[v]
                if cell == 46:
                    g[v] = 1
                    ap(v)
                elif cell == 2:
                    return da + db
                v = u + 1
                cell = g[v]
                if cell == 46:
                    g[v] = 1
                    ap(v)
                elif cell == 2:
                    return da + db
                v = u - W
                cell = g[v]
                if cell == 46:
                    g[v] = 1
                    ap(v)
                elif cell == 2:
                    return da + db
                v = u + W
                cell = g[v]
                if cell == 46:
                    g[v] = 1
                    ap(v)
                elif cell == 2:
                    return da + db
            fa = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(chunk)) for chunk in data.rstrip(b"\n").split(b"\n\n")]
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
