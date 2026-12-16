# 32 Road Networks: Fastest Python Shortest Paths

![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)
![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/fishchipssss/road-networks/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/fishchipssss/road-networks/reward.svg)

[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty above: for each of up to 32 directed
weighted maps, report how many nodes are reachable from the nearest
dispatch hub and the sum of those shortest distances. Least CPU wins.

## Algorithm

One multi-source Dijkstra per map: every hub starts at distance 0 in
a single heap, outdated heap entries are skipped, and a node is
counted (its distance added to the sum) when its final entry is
popped. Unreachable nodes never enter the heap, so they contribute
nothing; zero-length roads and parallel roads need no special case.

The speed work is in representation, all standard library:

- **Parsing** — instead of `map(int, data.split())`, which builds a
  `bytes` object per number, whitespace is translated to commas and
  the C JSON scanner (`_json.make_scanner`) reads the whole input as
  one list of ints in a single C pass. Any unexpected layout falls
  back to the plain split-and-map parse.
- **Packed roads** — each road is one int, `(v << 20) | w`
  (v < 5000, w ≤ 10⁶ < 2²⁰), so adjacency lists hold plain ints
  instead of tuples. The three strided slices of the number list
  feed the build loop through `zip`.
- **Packed heap entries** — `(dist << 13) | node` (node < 8192), so
  `heapq` compares single ints.

A Dial's-algorithm bucket variant for small weights was benchmarked
and dropped: it did not beat the packed heap on the practice test or
on generated 80,000-road maps.

## Run

The grader places one test at `/input/<id>.in`; the program writes
one `count sum` line per map to `/output/<id>.out`. For local runs,
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override those directories:

```sh
MAKEFUN_INPUT_DIR=./in MAKEFUN_OUTPUT_DIR=./out python3 main.py
```

Python 3, standard library only, no dependencies.
