import os

# Translate maze bytes to a byte grid: walls (35) and newlines (10) become 0
# (blocked), every open cell ('.', 'S', 'E') becomes 1.  Visited cells are
# marked 2.
_TABLE = b"\x01" * 10 + b"\x00" + b"\x01" * 24 + b"\x00" + b"\x01" * 220


def solve(m):
    """Shortest S->E move count for one maze given as bytes, or -1."""
    nl = m.find(b"\n")
    # Stride: row width plus the newline byte, which itself acts as a wall
    # so a step left/right can never wrap to the neighbouring row.  A
    # one-row maze has no newline; its stride is just its length.
    w = nl + 1 if nl >= 0 else len(m)
    s = m.find(b"S")
    e = m.find(b"E")
    # Manhattan distance: adjacent cells answer at once, and a maze with no
    # walls at all (the membership scan stops at the first wall, so it is
    # nearly free on walled mazes) is answered by the distance itself
    # instead of a search over the whole grid.
    manhattan = abs(s // w - e // w) + abs(s % w - e % w)
    if manhattan == 1 or (manhattan > 64 and b"#" not in m):
        return manhattan
    s += w
    e += w

    # Two copies of the grid, one per search direction, each padded with a
    # full stride of zeros above and below so steps off the top or bottom
    # edge land on a blocked cell and need no bounds check.  A cell claimed
    # by the other direction still reads 1 in this direction's grid, so
    # claiming it is exactly the meeting point of the two searches.
    ga = bytearray(len(m) + 2 * w)
    ga[w:w + len(m)] = m.translate(_TABLE)
    gb = bytearray(ga)
    ga[s] = 2
    gb[e] = 2

    # Bidirectional BFS, one whole level at a time, alternating sides.
    # da/db are the depths of the current frontiers.  The first cell one
    # side claims that the other side already holds must lie on the other
    # side's current frontier (had it been claimed a level earlier, the
    # meeting would have been seen when that level was expanded, since
    # this side's frontier was already in place), so the shortest path
    # through it is da + 1 + db.
    # Frontier buffers are reused level after level (long corridors have
    # tens of thousands of levels with a handful of cells each), and the
    # append method is bound once per level.
    fa = [s]
    fb = [e]
    na = []
    nb = []
    da = 0
    db = 0
    while True:
        ap = na.append
        for p in fa:
            q = p - 1
            if ga[q] == 1:
                ga[q] = 2
                if gb[q] == 2:
                    return da + db + 1
                ap(q)
            q = p + 1
            if ga[q] == 1:
                ga[q] = 2
                if gb[q] == 2:
                    return da + db + 1
                ap(q)
            q = p - w
            if ga[q] == 1:
                ga[q] = 2
                if gb[q] == 2:
                    return da + db + 1
                ap(q)
            q = p + w
            if ga[q] == 1:
                ga[q] = 2
                if gb[q] == 2:
                    return da + db + 1
                ap(q)
        if not na:
            return -1
        fa, na = na, fa
        na.clear()
        da += 1

        ap = nb.append
        for p in fb:
            q = p - 1
            if gb[q] == 1:
                gb[q] = 2
                if ga[q] == 2:
                    return da + db + 1
                ap(q)
            q = p + 1
            if gb[q] == 1:
                gb[q] = 2
                if ga[q] == 2:
                    return da + db + 1
                ap(q)
            q = p - w
            if gb[q] == 1:
                gb[q] = 2
                if ga[q] == 2:
                    return da + db + 1
                ap(q)
            q = p + w
            if gb[q] == 1:
                gb[q] = 2
                if ga[q] == 2:
                    return da + db + 1
                ap(q)
        if not nb:
            return -1
        fb, nb = nb, fb
        nb.clear()
        db += 1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = []
    for maze in data.split(b"\n\n"):
        if maze.endswith(b"\n"):
            maze = maze[:-1]
        if maze:
            answers.append(str(solve(maze)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = os.path.splitext(name)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


main()
