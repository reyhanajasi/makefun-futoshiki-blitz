import os

# Futoshiki solver.
# Domains are bitmasks (value v = bit v-1). Propagation is queue-driven:
# a singleton removes its value from row/column peers, and each inequality
# trims the smaller cell below the larger cell's maximum and the larger
# cell above the smaller cell's minimum. After propagation, hidden singles
# are applied in the units whose cells changed, then search branches on
# the minimum-remaining-values cell (ties: most inequalities), trying
# larger values first.

_cache = {}


def _tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        full = (1 << n) - 1
        # above[v]: values > v; below[v]: values < v
        above = [full & ~((1 << v) - 1) for v in range(n + 2)]
        below = [(1 << (v - 1)) - 1 if v > 1 else 0 for v in range(n + 2)]
        t = (peers, units, full, above, below)
        _cache[n] = t
    return t


def solve_one(n, grid, ineq):
    peers, units, full, above, below = _tables(n)
    nn = n * n
    dom = [full] * nn
    less = [[] for _ in range(nn)]     # less[x]: cells y with x < y
    greater = [[] for _ in range(nn)]  # greater[x]: cells y with x > y
    deg = [0] * nn
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)
        deg[a] += 1
        deg[b] += 1
    maxdeg = max(deg) if deg else 0

    # Shared work buffers. propagate() always leaves stack empty and
    # flags zeroed (also on failure), and it finishes before any
    # recursive search call, so sharing across recursion is safe.
    stack = []
    flags = bytearray(nn)
    changed = []
    seen_unit = bytearray(2 * n)

    def propagate(dom):
        # flags: 1 = became singleton, 2 = min/max may have changed.
        # Appends every cell whose domain shrank to `changed`.
        while stack:
            x = stack.pop()
            f = flags[x]
            flags[x] = 0
            d = dom[x]
            if f & 1:
                for p in peers[x]:
                    pd = dom[p]
                    if pd & d:
                        nd = pd ^ d
                        if not nd:
                            while stack:
                                flags[stack.pop()] = 0
                            return False
                        dom[p] = nd
                        changed.append(p)
                        nf = 0
                        if nd & (nd - 1) == 0:
                            nf = 1
                        if (pd & -pd) != (nd & -nd) or pd.bit_length() != nd.bit_length():
                            nf |= 2
                        if nf:
                            if not flags[p]:
                                stack.append(p)
                            flags[p] |= nf
            if f & 2:
                if less[x]:
                    allowed = above[(d & -d).bit_length()]
                    for y in less[x]:
                        yd = dom[y]
                        nd = yd & allowed
                        if nd != yd:
                            if not nd:
                                while stack:
                                    flags[stack.pop()] = 0
                                return False
                            dom[y] = nd
                            changed.append(y)
                            nf = 0
                            if nd & (nd - 1) == 0:
                                nf = 1
                            if (yd & -yd) != (nd & -nd) or yd.bit_length() != nd.bit_length():
                                nf |= 2
                            if nf:
                                if not flags[y]:
                                    stack.append(y)
                                flags[y] |= nf
                if greater[x]:
                    allowed = below[d.bit_length()]
                    for y in greater[x]:
                        yd = dom[y]
                        nd = yd & allowed
                        if nd != yd:
                            if not nd:
                                while stack:
                                    flags[stack.pop()] = 0
                                return False
                            dom[y] = nd
                            changed.append(y)
                            nf = 0
                            if nd & (nd - 1) == 0:
                                nf = 1
                            if (yd & -yd) != (nd & -nd) or yd.bit_length() != nd.bit_length():
                                nf |= 2
                            if nf:
                                if not flags[y]:
                                    stack.append(y)
                                flags[y] |= nf
        return True

    def dirty_units():
        dirty = []
        for i in changed:
            u = i // n
            if not seen_unit[u]:
                seen_unit[u] = 1
                dirty.append(u)
            u = n + i % n
            if not seen_unit[u]:
                seen_unit[u] = 1
                dirty.append(u)
        for u in dirty:
            seen_unit[u] = 0
        return dirty

    def hidden_singles(dom, dirty):
        # Forced (cell, bit) pairs from values occurring in exactly one
        # cell of a dirty unit; None on contradiction.
        forced = []
        for u in dirty:
            unit = units[u]
            once = twice = sing = 0
            for i in unit:
                d = dom[i]
                twice |= once & d
                once |= d
                if d & (d - 1) == 0:
                    sing |= d
            if once != full:
                return None
            hidden = once & ~twice & ~sing
            if hidden:
                for i in unit:
                    d = dom[i]
                    h = d & hidden
                    if h and d != h:
                        if h & (h - 1):
                            return None
                        forced.append((i, h))
        return forced

    def search(dom, dirty):
        while dirty:
            forced = hidden_singles(dom, dirty)
            if forced is None:
                return None
            if not forced:
                break
            del changed[:]
            for i, h in forced:
                cur = dom[i]
                nd = cur & h
                if not nd:
                    while stack:
                        flags[stack.pop()] = 0
                    return None
                if nd != cur:
                    dom[i] = nd
                    changed.append(i)
                    if not flags[i]:
                        stack.append(i)
                    flags[i] |= 3 if nd & (nd - 1) == 0 else 2
            if not propagate(dom):
                return None
            dirty = dirty_units()

        best = -1
        bestc = 99
        bestdeg = -1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < bestc or (c == bestc and deg[i] > bestdeg):
                best = i
                bestc = c
                bestdeg = deg[i]
                if c == 2 and bestdeg == maxdeg:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = 1 << (d.bit_length() - 1)  # largest value first
            d ^= bit
            nd = dom.copy()
            nd[best] = bit
            del changed[:]
            changed.append(best)
            stack.append(best)
            flags[best] = 3
            if propagate(nd):
                r = search(nd, dirty_units())
                if r is not None:
                    return r
        return None

    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << (v - 1)
            stack.append(i)
            flags[i] = 3
    for a, b in ineq:
        if not flags[a]:
            stack.append(a)
        flags[a] |= 2
        if not flags[b]:
            stack.append(b)
        flags[b] |= 2
    if not propagate(dom):
        return None
    return search(dom, list(range(2 * n)))


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in os.listdir(indir):
        if f.endswith(".in"):
            name = f
            break
    with open(os.path.join(indir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 1
    out = bytearray()
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        grid = nums[pos:pos + nn]
        pos += nn
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            base = r * n
            for c in range(n):
                out.append(48 + sol[base + c].bit_length())
                out.append(32)
            out[-1] = 10
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name[:-3] + ".out"), "wb") as fh:
        fh.write(out)
    os._exit(0)


main()
