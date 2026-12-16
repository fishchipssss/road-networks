"""Multi-source Dijkstra over up to 32 directed weighted maps.

Speed notes (the bounty is scored on CPU time):
- All integers are parsed in one C pass. ``map(int, data.split())``
  builds a bytes object per number; instead the whitespace is turned
  into commas and the standard library's C JSON scanner reads the
  whole input as one list of ints. Any surprise in the layout falls
  back to the plain split-and-map parse.
- Each road is packed into one int, ``(v << 20) | w`` (v < 5000,
  w <= 10**6 < 2**20), so adjacency lists hold plain ints rather
  than tuples.
- Heap entries are packed too, ``(dist << 13) | node`` (node < 8192),
  so heapq compares single ints.
- All hubs of a map start at distance 0 in one Dijkstra run; a node
  is counted and its distance added when its final entry is popped.
"""

import os
from heapq import heapify, heappop, heappush

try:
    from _json import make_scanner
except ImportError:  # pragma: no cover - _json ships with CPython
    make_scanner = None

if make_scanner is not None:

    class _ScannerContext:
        object_hook = None
        object_pairs_hook = None
        strict = True
        parse_float = float
        parse_int = int
        parse_constant = float
        memo = {}

    _scan = make_scanner(_ScannerContext())
    _to_commas = bytes.maketrans(b" \t\r\n", b",,,,")

    def parse_ints(data):
        try:
            text = (b"[" + data.translate(_to_commas).strip(b",") + b"]").decode()
            return _scan(text, 0)[0]
        except Exception:
            return list(map(int, data.split()))

else:

    def parse_ints(data):
        return list(map(int, data.split()))


def solve(data):
    nums = parse_ints(data)
    if not nums:
        return ""
    pos = 1
    out = []
    pop = heappop
    push = heappush
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        adj = [[] for _ in range(n)]
        end = pos + 3 * m
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                           nums[pos + 2:end:3]):
            adj[u].append((v << 20) | w)
        pos = end

        dist = [1 << 62] * n
        heap = []
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                heap.append(h)
        heapify(heap)

        count = 0
        total = 0
        while heap:
            x = pop(heap)
            d = x >> 13
            u = x & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [x for x in os.listdir(in_dir) if x.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
