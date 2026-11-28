# Test Maps and Road Networks

This folder holds the test files for our two route-finding programs.
There are 6 maps for the **A\*** program and 6 road networks for the **Johnson's** program.
Each one comes in a few sizes. Sizes 1, 2 and 3 get bigger each time.
The **A** version is plain and easy to follow. The **B** version is a bit trickier.

```
datasets/
  astar/     grid_1A.txt ... grid_3B.txt       (maps)
  johnson/   graph_1A.txt ... graph_3B.txt     (road networks)
  README.md  (this file)
```

## How to read the map files (A*)

Each map file looks like this:

```
5 5          <- how many rows, then how many columns
0 0          <- where you start (row, column)
4 4          <- where you want to end (row, column)
0 0 0 1 0    <- the map itself, one line per row
...
```

- `0` is an open square you can step on.
- `1` is a blocked square. You cannot step on it.
- You can move up, down, left or right. Each step costs 1.
- Counting starts at 0, so row 0, column 0 is the top-left square.

## How to read the road network files (Johnson's)

Each road network file looks like this:

```
4 5          <- how many spots, then how many roads
0 1 4.0      <- a road from spot 0 to spot 1 that costs 4.0
2 1 -2.0     <- a road from spot 2 to spot 1 that pays you back 2.0
...
```

- Roads are **one-way**. A road from spot 0 to spot 1 does not let you drive back.
- A normal number is what the road costs you.
- A minus number means the road pays you back, so your total goes down.
- Spots are numbered starting at 0.

---

## A* Algorithm Datasets

### 1A  (file: `astar/grid_1A.txt`)
- **Squares in total:** 10 (this counts the blocked ones too)
- **Map size:** 2 rows by 5 columns
- **Blocked squares:** 0  (open squares: 10)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 1, column 4 (bottom-right)
- **What it is for:** A small open map with nothing in the way. Because it is so plain, you can follow the route with your finger. Use it to make sure your code runs and finds the obvious route.
- **Right answer:** the shortest walk is **5 steps**. One route that works: (0,0) -> (1,0) -> (1,1) -> (1,2) -> (1,3) -> (1,4). (Other routes with the same number of steps may exist.)

```
S . . . .
. . . . G
```
S = start, G = goal, # = blocked, . = open

### 1B  (file: `astar/grid_1B.txt`)
- **Squares in total:** 10 (this counts the blocked ones too)
- **Map size:** 2 rows by 5 columns
- **Blocked squares:** 3  (open squares: 7)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 1, column 4 (bottom-right)
- **What it is for:** The same size as 1A, but with 3 blocked squares in the way. The blocked squares do not make the shortest walk any longer (5 steps), but they create dead ends that your code must not get stuck in. Use it to check that your code walks around things in its path.
- **Right answer:** the shortest walk is **5 steps**. One route that works: (0,0) -> (1,0) -> (1,1) -> (1,2) -> (1,3) -> (1,4). (Other routes with the same number of steps may exist.)

```
S # . # #
. . . . G
```
S = start, G = goal, # = blocked, . = open

### 2A  (file: `astar/grid_2A.txt`)
- **Squares in total:** 20 (this counts the blocked ones too)
- **Map size:** 4 rows by 5 columns
- **Blocked squares:** 0  (open squares: 20)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 3, column 4 (bottom-right)
- **What it is for:** A medium open map with nothing in the way. Because it is so plain, you can follow the route with your finger. Use it to make sure your code runs and finds the obvious route.
- **Right answer:** the shortest walk is **7 steps**. One route that works: (0,0) -> (1,0) -> (2,0) -> (3,0) -> (3,1) -> (3,2) -> (3,3) -> (3,4). (Other routes with the same number of steps may exist.)

```
S . . . .
. . . . .
. . . . .
. . . . G
```
S = start, G = goal, # = blocked, . = open

### 2B  (file: `astar/grid_2B.txt`)
- **Squares in total:** 20 (this counts the blocked ones too)
- **Map size:** 4 rows by 5 columns
- **Blocked squares:** 8  (open squares: 12)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 3, column 4 (bottom-right)
- **What it is for:** The same size as 2A, but with 8 blocked squares in the way. Walking in a straight line would take 7 steps, but the blocked squares force the shortest walk to take 9 steps, so the route has to wiggle around them. Use it to check that your code walks around things in its path.
- **Right answer:** the shortest walk is **9 steps**. One route that works: (0,0) -> (1,0) -> (2,0) -> (2,1) -> (2,2) -> (1,2) -> (1,3) -> (1,4) -> (2,4) -> (3,4). (Other routes with the same number of steps may exist.)

```
S # # # .
. # . . .
. . . # .
# # . # G
```
S = start, G = goal, # = blocked, . = open

### 3A  (file: `astar/grid_3A.txt`)
- **Squares in total:** 30 (this counts the blocked ones too)
- **Map size:** 5 rows by 6 columns
- **Blocked squares:** 0  (open squares: 30)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 4, column 5 (bottom-right)
- **What it is for:** A bigger open map with nothing in the way. Because it is so plain, you can follow the route with your finger. Use it to make sure your code runs and finds the obvious route.
- **Right answer:** the shortest walk is **9 steps**. One route that works: (0,0) -> (1,0) -> (2,0) -> (3,0) -> (4,0) -> (4,1) -> (4,2) -> (4,3) -> (4,4) -> (4,5). (Other routes with the same number of steps may exist.)

```
S . . . . .
. . . . . .
. . . . . .
. . . . . .
. . . . . G
```
S = start, G = goal, # = blocked, . = open

### 3B  (file: `astar/grid_3B.txt`)
- **Squares in total:** 30 (this counts the blocked ones too)
- **Map size:** 5 rows by 6 columns
- **Blocked squares:** 14  (open squares: 16)
- **Start:** row 0, column 0 (top-left)
- **Goal:** row 4, column 5 (bottom-right)
- **What it is for:** The same size as 3A, but with 14 blocked squares in the way. Walking in a straight line would take 9 steps, but the blocked squares force the shortest walk to take 13 steps, so the route has to wiggle around them. Use it to check that your code walks around things in its path.
- **Right answer:** the shortest walk is **13 steps**. One route that works: (0,0) -> (0,1) -> (0,2) -> (0,3) -> (0,4) -> (1,4) -> (2,4) -> (2,3) -> (2,2) -> (3,2) -> (4,2) -> (4,3) -> (4,4) -> (4,5). (Other routes with the same number of steps may exist.)

```
S . . . . #
# # # # . #
# # . . . .
# # . # # #
# . . . . G
```
S = start, G = goal, # = blocked, . = open


---

## Johnson's Algorithm Datasets

### 1A  (file: `johnson/graph_1A.txt`)
- **Spots:** 10 (numbered 0 to 9)
- **Network size:** 10 spots and 14 one-way roads
- **Roads that pay you back:** 0 (none of the roads pay you back)
- **What it is for:** A small network of 10 spots joined by one-way roads. Every road costs something normal, and none of them pays you back. It is easy to follow by hand. Use it first, to check that your code finds the cheapest trips between spots.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 9: **17.0**
  - Cheapest trip anywhere in the network: **1.0** (from spot 1 to spot 8)
  - Pairs of spots with no route at all: **None.** Every spot can reach every other spot.

### 1B  (file: `johnson/graph_1B.txt`)
- **Spots:** 10 (numbered 0 to 9)
- **Network size:** 10 spots and 18 one-way roads
- **Roads that pay you back:** 3 (these show as minus numbers in the file)
- **What it is for:** The same number of spots as 1A, but with more roads, and exactly 3 of the roads pay you back (they show as a minus number, like -2.0). Use it to check that your code still works when some roads pay you back. No group of roads loops around and keeps paying you forever, so a right answer always exists.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 9: **4.0**
  - Cheapest trip anywhere in the network: **-2.0** (from spot 8 to spot 4)
  - Pairs of spots with no route at all: **9** (your table should show INF for these, because the roads only go one way)

### 2A  (file: `johnson/graph_2A.txt`)
- **Spots:** 20 (numbered 0 to 19)
- **Network size:** 20 spots and 30 one-way roads
- **Roads that pay you back:** 0 (none of the roads pay you back)
- **What it is for:** A medium network of 20 spots joined by one-way roads. Every road costs something normal, and none of them pays you back. It is easy to follow by hand. Use it first, to check that your code finds the cheapest trips between spots.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 19: **20.0**
  - Cheapest trip anywhere in the network: **1.0** (from spot 12 to spot 13)
  - Pairs of spots with no route at all: **70** (your table should show INF for these, because the roads only go one way)

### 2B  (file: `johnson/graph_2B.txt`)
- **Spots:** 20 (numbered 0 to 19)
- **Network size:** 20 spots and 40 one-way roads
- **Roads that pay you back:** 8 (these show as minus numbers in the file)
- **What it is for:** The same number of spots as 2A, but with more roads, and exactly 8 of the roads pay you back (they show as a minus number, like -2.0). Use it to check that your code still works when some roads pay you back. No group of roads loops around and keeps paying you forever, so a right answer always exists.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 19: **12.0**
  - Cheapest trip anywhere in the network: **-3.0** (from spot 15 to spot 6)
  - Pairs of spots with no route at all: **19** (your table should show INF for these, because the roads only go one way)

### 3A  (file: `johnson/graph_3A.txt`)
- **Spots:** 30 (numbered 0 to 29)
- **Network size:** 30 spots and 45 one-way roads
- **Roads that pay you back:** 0 (none of the roads pay you back)
- **What it is for:** A bigger network of 30 spots joined by one-way roads. Every road costs something normal, and none of them pays you back. It is easy to follow by hand. Use it first, to check that your code finds the cheapest trips between spots.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 29: **18.0**
  - Cheapest trip anywhere in the network: **1.0** (from spot 0 to spot 1)
  - Pairs of spots with no route at all: **84** (your table should show INF for these, because the roads only go one way)

### 3B  (file: `johnson/graph_3B.txt`)
- **Spots:** 30 (numbered 0 to 29)
- **Network size:** 30 spots and 64 one-way roads
- **Roads that pay you back:** 14 (these show as minus numbers in the file)
- **What it is for:** The same number of spots as 3A, but with more roads, and exactly 14 of the roads pay you back (they show as a minus number, like -2.0). Use it to check that your code still works when some roads pay you back. No group of roads loops around and keeps paying you forever, so a right answer always exists.
- **Right answers to check against:**
  - Cheapest trip from spot 0 to spot 29: **1.0**
  - Cheapest trip anywhere in the network: **-4.0** (from spot 10 to spot 7)
  - Pairs of spots with no route at all: **None.** Every spot can reach every other spot.


---

## Good to know

- The "right answers" above were worked out by a separate checking program, not by our own route-finding programs, so you can trust them as a second opinion.
- These files were made by a small script, so they can always be recreated exactly the same way.
