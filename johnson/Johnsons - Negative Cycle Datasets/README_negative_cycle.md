# Negative Cycle Test Files (Johnson's)

The two files below are different from all the others. They are **supposed to fail**.
Each one has a small loop of roads where the paybacks add up to more than the costs.
Drive around that loop once and you come out ahead, so you could keep driving around it forever.
Because of that, "the cheapest trip" does not exist, and the right thing for your code to do is to say so.

### NC1  (file: `johnson/graph_NC1.txt`)
- **Spots:** 10 (numbered 0 to 9)
- **Network size:** 10 spots and 14 one-way roads
- **The loop that keeps paying you:** 3 -> 4 -> 5 -> 3
  - spot 3 to spot 4: 2.0
  - spot 4 to spot 5: -4.0
  - spot 5 to spot 3: 1.0
  - Add those up and you get **-1.0**. Every trip around the loop pays you 1.0 more, so you could go round and round and keep getting paid. That means there is no "cheapest trip" for anything that can use this loop.
- **What it is for:** To check that your code notices a loop like this and says so, instead of handing back a table of answers or running forever. Every other road in the file is normal.
- **Right answer:** Your code should report that the network has a loop that keeps paying you (a negative cycle) and stop. There is **no** distance table for this file.

### NC2  (file: `johnson/graph_NC2.txt`)
- **Spots:** 20 (numbered 0 to 19)
- **Network size:** 20 spots and 30 one-way roads
- **The loop that keeps paying you:** 11 -> 12 -> 13 -> 14 -> 11
  - spot 11 to spot 12: 2.0
  - spot 12 to spot 13: -3.0
  - spot 13 to spot 14: -2.0
  - spot 14 to spot 11: 2.0
  - Add those up and you get **-1.0**. Every trip around the loop pays you 1.0 more, so you could go round and round and keep getting paid. That means there is no "cheapest trip" for anything that can use this loop.
- **What it is for:** To check that your code notices a loop like this and says so, instead of handing back a table of answers or running forever. Every other road in the file is normal.
- **Right answer:** Your code should report that the network has a loop that keeps paying you (a negative cycle) and stop. There is **no** distance table for this file.

