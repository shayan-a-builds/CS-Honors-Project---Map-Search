import heapq

tokens = []


def need_more():
    if len(tokens) < 6:
        return True
    rows, cols = int(tokens[0]), int(tokens[1])
    rest = tokens[6:]
    if len(rest) == rows * cols:
        return False
    if len(rest) == rows and all(len(t) == cols for t in rest):
        return False
    return True


while need_more():
    try:
        tokens += input().split()
    except EOFError:
        break

rows, cols = int(tokens[0]), int(tokens[1])
sr, sc = int(tokens[2]), int(tokens[3])
gr, gc = int(tokens[4]), int(tokens[5])
rest = tokens[6:]

if len(rest) == rows * cols:
    cells = [int(x) for x in rest]
else:
    cells = [int(ch) for row_text in rest for ch in row_text]

grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]


def heuristic(r, c):
    return abs(r - gr) + abs(c - gc)


INF = 10**9
best = [[INF] * cols for _ in range(rows)]
parent = {}
todo = []
explored = 0

if grid[sr][sc] == 0:
    best[sr][sc] = 0
    todo = [(heuristic(sr, sc), 0, -sr, sc)]

moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

while todo:
    f, neg_g, neg_r, c = heapq.heappop(todo)
    g, r = -neg_g, -neg_r
    if g > best[r][c]:
        continue
    explored += 1
    if (r, c) == (gr, gc):
        break
    for dr, dc in moves:
        nr, nc = r + dr, c + dc
        if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
            continue
        if grid[nr][nc] == 1:
            continue
        new_g = g + 1
        if new_g < best[nr][nc]:
            best[nr][nc] = new_g
            parent[(nr, nc)] = (r, c)
            heapq.heappush(todo, (new_g + heuristic(nr, nc), -new_g, -nr, nc))

if best[gr][gc] == INF:
    print("No path")
    print("Cells explored:", explored)
else:
    print("Shortest steps:", best[gr][gc])
    path = []
    cell = (gr, gc)
    while cell != (sr, sc):
        path.append(cell)
        cell = parent[cell]
    path.append((sr, sc))
    path.reverse()
    print("Path:", " -> ".join(f"({r},{c})" for r, c in path))
    print("Cells explored:", explored)
    on_path = set(path)
    for r in range(rows):
        line = ""
        for c in range(cols):
            if (r, c) == (sr, sc):
                line += "S "
            elif (r, c) == (gr, gc):
                line += "G "
            elif (r, c) in on_path:
                line += "* "
            elif grid[r][c] == 1:
                line += "# "
            else:
                line += ". "
        print(line)

print ("S = Start, G = Goal, * = Path, # = Blocked, . = Free")