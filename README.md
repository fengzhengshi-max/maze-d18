[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/fengzhengshi-max/maze-d18/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/fengzhengshi-max/maze-d18/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Fastest Python Maze Shortest-Path Solver

`main.py` reads the mazes from the single file in `/input` (or
`$MAKEFUN_INPUT_DIR`), separated by one empty line, and writes one answer
per maze to the matching file in `/output` (or `$MAKEFUN_OUTPUT_DIR`): the
number of moves in a shortest path from `S` to `E`, or `-1` when `E` cannot
be reached. Moves go to the four orthogonal neighbours, never onto `#` and
never off the grid.

## How it is fast

- **Bidirectional BFS**, one whole level at a time, alternating between the
  search from `S` and the search from `E`. The first cell one side claims
  that the other side already holds lies on the other side's current
  frontier, so the answer is the sum of the two frontier depths plus one —
  no distance array is stored anywhere. On open grids this explores about
  half the cells of a one-way search, and when there is no path it stops as
  soon as the smaller side's region is exhausted.
- **Byte grids, translated in C.** Each maze is turned into a `bytearray`
  with `bytes.translate` (walls and newlines become 0, open cells 1,
  visited 2). The newline byte itself blocks left/right wrap-around, and a
  stride of zero padding above and below blocks steps off the top and
  bottom edges, so the inner loop needs no bounds checks at all.
- **One grid copy per direction.** A cell claimed by the other direction
  still reads as open in this direction's grid, so claiming it is exactly
  the meeting point; the meeting test costs one extra byte lookup per
  claimed cell, never per neighbour check.
- **Shortcuts.** Adjacent `S`/`E` answer immediately, and a maze with no
  walls at all is answered by its Manhattan distance (the wall scan stops
  at the first wall, so it is nearly free on walled mazes).
- Frontier buffers are reused across levels and `append` is bound once per
  level, which matters on long corridors with tens of thousands of levels.

## Verification

All three public examples reproduce their expected outputs exactly
(`2, -1, 6` for the brief's mazes; the 16 edge mazes; the mixed practice
test), and the solver agrees with a plain reference BFS on hundreds of
random mazes across wall densities, including one-row and one-column
grids, adjacent `S`/`E`, sealed exits, and wrap-around traps.

## License

MIT — see `LICENSE`.
