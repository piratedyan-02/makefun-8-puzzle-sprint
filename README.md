[![make.fun](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)
[![Rank](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b/piratedyan-02/makefun-8-puzzle-sprint/rank.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)
[![Reward](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b/piratedyan-02/makefun-8-puzzle-sprint/reward.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)

# 8-Puzzle Speed Sprint: Fastest Optimal Solver

Entry for the make.fun bounty **"8-Puzzle Speed Sprint: Fastest Optimal
Solver"** ($10, https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b),
by @piratedyan-02. Closes Dec 30 02:00 UTC / 09:00 WIB. $1.75 entry fee.

A single Python 3.13 program (`main.py`, standard library only, offline).
Input: a count T (1 to 10000), then T lines of nine digits in row-major
order, tiles 1-8 with 0 as the blank. Output: one line per board — the
minimum number of orthogonal blank swaps to reach `123456780`, or `-1`
when the board is unreachable.

```sh
printf '3\n123456780\n867254301\n123456870\n' | python3 main.py
# 0
# 31
# -1
```

## Approach: hybrid A* / BFS table

Boards are packed 4 bits per cell into one int, so swapping the blank
with a neighbouring tile is a single xor with a precomputed coefficient.
Odd-parity boards are unreachable on a 3x3 grid and answered `-1`
immediately, without any search.

For small or shallow batches the solver runs A* per board with the
Manhattan-distance heuristic (admissible and consistent, updated
incrementally by one table lookup per move), so the first time the goal
is popped its distance is exact. For large batches it instead runs one
breadth-first search outward from the goal over the packed states —
the whole reachable space is only 181,440 states — and stops as soon
as every queried board has been reached, so precomputation is never
larger than the batch actually needs. Duplicate boards are solved once.

Deterministic: fixed neighbour order, heap ties broken by a monotonic
counter, no clock, no randomness — two runs on the same input write
identical bytes. Verified locally: the two known depth-31 boards return
31, unsolvable boards return -1, A* and BFS agree on random batches,
and 10,000 random boards answer in about 0.6 s on the build machine.

MIT licensed (see `LICENSE`).
