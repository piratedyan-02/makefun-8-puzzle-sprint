"""Exact 8-puzzle distances: A* for small batches, BFS table for large.

Input: a count T, then T boards, each nine digits in row-major order
(tiles 1-8, 0 = blank). Output: one line per board, the minimum number
of orthogonal blank swaps to reach 123456780, or -1 if unreachable.
"""
import heapq
import sys

NEIGH = ((1, 3), (0, 2, 4), (1, 5), (0, 4, 6), (1, 3, 5, 7),
         (2, 4, 8), (3, 7), (4, 6, 8), (5, 7))
# MOVES[z] = (new_blank, shift_of_new_blank, swap_coefficient); a board is
# packed 4 bits per cell, so swapping the blank at z with the tile at nb
# is state ^ tile * ((1 << 4z) + (1 << 4nb)).
MOVES = tuple(
    tuple((nb, 4 * nb, (1 << (4 * z)) + (1 << (4 * nb))) for nb in NEIGH[z])
    for z in range(9)
)
GOAL = sum(v << (4 * i) for i, v in enumerate((1, 2, 3, 4, 5, 6, 7, 8, 0)))
# MD[tile][pos]: Manhattan distance of tile from its goal cell.
MD = [[0] * 9 for _ in range(9)]
for _t in range(1, 9):
    _gr, _gc = divmod(_t - 1, 3)
    for _p in range(9):
        _r, _c = divmod(_p, 3)
        MD[_t][_p] = abs(_r - _gr) + abs(_c - _gc)


def parse(data):
    """Return a list of boards, each a list of 9 ints."""
    toks = data.split()
    if not toks:
        return []
    boards = None
    try:
        count = int(toks[0])
    except ValueError:
        count = -1
    rest = toks[1:]
    if count >= 0 and len(rest) == count and all(len(t) == 9 for t in rest):
        boards = [[b - 48 for b in t] for t in rest]
    elif count >= 0 and len(rest) == 9 * count:
        flat = [int(t) for t in rest]
        boards = [flat[i:i + 9] for i in range(0, len(flat), 9)]
    elif all(len(t) == 9 for t in toks):
        boards = [[b - 48 for b in t] for t in toks]
    elif len(toks) % 9 == 0:
        flat = [int(t) for t in toks]
        boards = [flat[i:i + 9] for i in range(0, len(flat), 9)]
    if boards is None:
        digits = [b - 48 for b in data if 48 <= b <= 57]
        # Drop a leading count whose digits precede exactly T boards.
        if len(digits) > 9 and (len(digits) - 1) % 9 == 0:
            digits = digits[1:]
        boards = [digits[i:i + 9] for i in range(0, len(digits) - 8, 9)]
    return boards


def astar(state, blank, h0):
    """Exact distance via A* with the (consistent) Manhattan heuristic."""
    if state == GOAL:
        return 0
    heap = [(h0, 0, state, blank, 0, h0)]
    best = {state: 0}
    counter = 0
    while heap:
        _, _, s, z, g, h = heapq.heappop(heap)
        if g != best.get(s):
            continue
        if s == GOAL:
            return g
        ng = g + 1
        for nb, sn, coef in MOVES[z]:
            tile = (s >> sn) & 15
            t = s ^ (tile * coef)
            if ng < best.get(t, 99):
                best[t] = ng
                nh = h + MD[tile][z] - MD[tile][nb]
                counter += 1
                heapq.heappush(heap, (ng + nh, counter, t, nb, ng, nh))
    return -1


def bfs_table(targets):
    """Exact distances by BFS from the goal, stopping once every target
    in the set has been reached (full space is only 181,440 states)."""
    remaining = set(targets)
    ans = {}
    if GOAL in remaining:
        ans[GOAL] = 0
        remaining.discard(GOAL)
    seen = {GOAL}
    frontier = [(GOAL << 4) | 8]
    depth = 0
    while frontier and remaining:
        depth += 1
        nxt = []
        append = nxt.append
        for c in frontier:
            s = c >> 4
            for nb, sn, coef in MOVES[c & 15]:
                t = s ^ (((s >> sn) & 15) * coef)
                if t not in seen:
                    seen.add(t)
                    append((t << 4) | nb)
                    if t in remaining:
                        ans[t] = depth
                        remaining.discard(t)
        frontier = nxt
    return ans


def main():
    boards = parse(sys.stdin.buffer.read())
    results = []
    todo = {}  # packed state -> (blank, manhattan)
    order = []
    for board in boards:
        tiles = [v for v in board if v]
        inversions = sum(
            1 for i in range(8) for j in range(i + 1, 8)
            if tiles[i] > tiles[j]
        )
        if inversions & 1:  # odd parity: unreachable on a 3x3 board
            order.append(-1)
            continue
        state = 0
        h = 0
        blank = 8
        for i, v in enumerate(board):
            state |= v << (4 * i)
            if v:
                h += MD[v][i]
            else:
                blank = i
        order.append(state)
        if state not in todo:
            todo[state] = (blank, h)
    if todo:
        # A* wins on small / shallow batches; one BFS table (stopped as
        # soon as every target is found) wins once the batch is large.
        avg_h = sum(h for _, h in todo.values()) / len(todo)
        if len(todo) <= 8 or (len(todo) <= 40 and avg_h <= 18):
            solved = {s: astar(s, z, h) for s, (z, h) in todo.items()}
        else:
            solved = bfs_table(todo.keys())
        results = [x if x == -1 else solved[x] for x in order]
    else:
        results = order
    sys.stdout.write("\n".join(map(str, results)))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
