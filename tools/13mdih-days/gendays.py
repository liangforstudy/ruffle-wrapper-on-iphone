"""Generate Days 7-13 for 13 More Days in Hell in the game's node format.
Node = (i, j, type, zone, tex, obj): type 2 floor, 3 wall, 4 door.
obj: 1 start, 2 portal, 3 spawn, 7 weapon(WeaponMap[0]), 17 coins, 18-22 ItemMap[1..5],
     26 potion, 27 red 28 blue 29 green 30 yellow 31 cell key, 37/38 SpecialMap[0/1],
     47 shop, 48 guardian, 49 checkpoint."""
import random, json, sys
from collections import deque

S = 15          # macro cell size
KEYS = {'red': 27, 'blue': 28, 'green': 29, 'yellow': 30}
DIRS = {(1, 0), (-1, 0), (0, 1), (0, -1)}

DAYS = {
 7:  dict(seed=707,  cells=5, locks=['red'], skulls=1, fires=1, prisoners=1, spawns=14,
          shops=1, checkpoints=1, coins=3, potions=2, weapons=1),
 8:  dict(seed=818,  cells=12, locks=['red', 'blue'], skulls=5, spawns=52),
 9:  dict(seed=929,  cells=12, locks=['red', 'blue', 'green'], fires=5, spawns=56),
 10: dict(seed=1010, cells=13, locks=['red', 'blue', 'green'], prisoners=6, spawns=58),
 11: dict(seed=1111, cells=15, locks=['red', 'blue', 'green', 'yellow'], kill=60, spawns=80),
 12: dict(seed=1212, cells=14, locks=['red', 'blue', 'green'], skulls=4, fires=4, spawns=70, secret=True),
 13: dict(seed=1313, cells=16, locks=['red', 'blue', 'green', 'yellow'], skulls=4, fires=4, prisoners=4, spawns=110,
          shops=1, checkpoints=2, potions=3),
}


class Fail(Exception):
    pass


def gen(day, p, attempt):
    R = random.Random(p['seed'] * 100 + attempt)
    G = 4
    W = H = G * S
    # ---- tree over macro cells
    corners = [(0, 0), (G - 1, 0), (0, G - 1), (G - 1, G - 1)]
    start = R.choice(corners)
    parent = {start: None}
    order = [start]
    while len(order) < p['cells']:
        cands = []
        for c in order:
            if c == start and len([k for k in parent if parent[k] == start]) >= 1:
                continue
            for d in DIRS:
                n = (c[0] + d[0], c[1] + d[1])
                if 0 <= n[0] < G and 0 <= n[1] < G and n not in parent:
                    cands.append((c, n))
        if not cands:
            raise Fail('tree')
        c, n = R.choice(cands)
        parent[n] = c
        order.append(n)
    children = {c: [k for k in parent if parent[k] == c] for c in parent}
    depth = {start: 0}
    for c in order[1:]:
        depth[c] = depth[parent[c]] + 1
    leaves = [c for c in order if not children[c] and c != start and depth[c] >= 3]
    if not leaves:
        raise Fail('leaves')
    final = max(leaves, key=lambda c: (depth[c], R.random()))
    if children[start] == [] or parent[final] == start:
        raise Fail('short')
    # ---- secret rooms (Day 12): key room + hidden portal, both behind fake walls
    secret = {}
    if p.get('secret'):
        used = set(parent)
        for kind in ('key', 'portal'):
            opts = []
            for c in order:
                if c in (start, final) or c in secret.values() or parent[c] is None:
                    continue
                if any(parent.get(sv) == c for sv in secret):
                    continue
                for d in DIRS:
                    n = (c[0] + d[0], c[1] + d[1])
                    if 0 <= n[0] < G and 0 <= n[1] < G and n not in used:
                        opts.append((c, n))
            if not opts:
                raise Fail('secret')
            c, n = R.choice(opts)
            parent[n] = c
            order.append(n)
            used.add(n)
            secret[n] = kind
            depth[n] = depth[c] + 1
        children = {c: [k for k in parent if parent[k] == c] for c in parent}
    # ---- edges: door or open
    first = children[start][0]
    edge_door = {}
    for c in order[1:]:
        e = (parent[c], c)
        edge_door[e] = (c == first or c == final or c in secret or R.random() < 0.6)
    # zones
    zone = {start: 1}
    nz = 1
    for c in order[1:]:
        if edge_door[(parent[c], c)]:
            nz += 1
            zone[c] = nz
        else:
            zone[c] = zone[parent[c]]
    final_zone = zone[final]
    # ---- rooms
    room = {}
    for c in order:
        x0, y0 = c[0] * S, c[1] * S
        if c == final or secret.get(c) == 'portal':
            w = h = 3
        elif c == start:
            w, h = R.randint(5, 7), R.randint(5, 7)
        else:
            w, h = R.randint(5, 9), R.randint(5, 9)
        lo_x, hi_x = x0 + 3, x0 + S - 4 - (w - 1)
        lo_y, hi_y = y0 + 3, y0 + S - 4 - (h - 1)
        rx, ry = R.randint(lo_x, hi_x), R.randint(lo_y, hi_y)
        room[c] = (rx, ry, rx + w - 1, ry + h - 1)
    N = {}  # (i,j) -> [type, zone, tex, obj]

    def floor(i, j, z):
        if (i, j) in N and N[(i, j)][0] in (2, 4):
            if N[(i, j)][1] != z:
                raise Fail('zone clash %s' % ((i, j),))
            return
        N[(i, j)] = [2, z, 1, 0]
    for c in order:
        x1, y1, x2, y2 = room[c]
        for i in range(x1, x2 + 1):
            for j in range(y1, y2 + 1):
                floor(i, j, zone[c])
    # pillars in big rooms
    pillars = set()
    for c in order:
        x1, y1, x2, y2 = room[c]
        if c in (start, final) or c in secret:
            continue
        if x2 - x1 >= 6 and y2 - y1 >= 6 and R.random() < 0.7:
            for (i, j) in [(x1 + 2, y1 + 2), (x2 - 2, y1 + 2), (x1 + 2, y2 - 2), (x2 - 2, y2 - 2)]:
                pillars.add((i, j))
    guards = {}
    doors = []
    nooks = set()

    def span(a, b):
        return range(min(a, b), max(a, b) + 1)
    for c in order[1:]:
        a = parent[c]
        d = (c[0] - a[0], c[1] - a[1])
        ax1, ay1, ax2, ay2 = room[a]
        bx1, by1, bx2, by2 = room[c]
        za, zb = zone[a], zone[c]
        isdoor = edge_door[(a, c)]
        zc = zb if isdoor else za
        guard = (a == start or c == final)
        horiz = d[1] == 0
        if horiz:
            r = R.randint(ay1 + 1, ay2 - 1)
            rb = R.randint(by1 + 1, by2 - 1) if by2 - by1 > 2 else by1 + 1
            if d[0] > 0:
                dx, edge, bopen = ax2 + 1, a[0] * S + S - 1, bx1 - 1
            else:
                dx, edge, bopen = ax1 - 1, a[0] * S, bx2 + 1
            dpos = (dx, r)
            path = [(i, r) for i in span(dx + d[0], edge)]
            path += [(edge, j) for j in span(r, rb)]
            path += [(i, rb) for i in span(edge, bopen)]
            inner = (dx - d[0], r)
            sides = [(dx - d[0], r - 1), (dx - d[0], r + 1)]
        else:
            r = R.randint(ax1 + 1, ax2 - 1)
            rb = R.randint(bx1 + 1, bx2 - 1) if bx2 - bx1 > 2 else bx1 + 1
            if d[1] > 0:
                dy, edge, bopen = ay2 + 1, a[1] * S + S - 1, by1 - 1
            else:
                dy, edge, bopen = ay1 - 1, a[1] * S, by2 + 1
            dpos = (r, dy)
            path = [(r, j) for j in span(dy + d[1], edge)]
            path += [(i, edge) for i in span(r, rb)]
            path += [(rb, j) for j in span(edge, bopen)]
            inner = (r, dy - d[1])
            sides = [(r - 1, dy - d[1]), (r + 1, dy - d[1])]
        for t in path:
            floor(t[0], t[1], zc)
        if isdoor:
            N[dpos] = [4, za, 3 if c in secret else 1, 0]
            doors.append((dpos, a, c))
        else:
            floor(dpos[0], dpos[1], za)
        if guard:
            if not isdoor:
                raise Fail('guard no door')
            guards[c] = inner
            for s in sides:
                nooks.add(s)
            pillars.discard(inner)
    for (i, j) in pillars | nooks:
        if (i, j) in N and N[(i, j)][0] == 2:
            N[(i, j)] = [3, N[(i, j)][1], 1, 0]
    # ---- walls around everything
    for (i, j), v in list(N.items()):
        if v[0] not in (2, 4):
            continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                q = (i + di, j + dj)
                if q not in N:
                    N[q] = [3, 0, 1, 0]
    for q, v in N.items():
        if v[0] != 3 or v[1]:
            continue
        zs_door = [N[(q[0] + a, q[1] + b)][1] for a, b in DIRS if N.get((q[0] + a, q[1] + b), [0])[0] == 4]
        zs = [N[(q[0] + a, q[1] + b)][1] for a, b in DIRS if N.get((q[0] + a, q[1] + b), [0])[0] == 2]
        if zs_door:
            v[1] = zs_door[0]
        elif zs:
            if len(set(zs)) > 1:
                raise Fail('wall between zones %s' % (q,))
            v[1] = zs[0]
        else:
            zd = [N[(q[0] + a, q[1] + b)][1] for a in (-1, 0, 1) for b in (-1, 0, 1)
                  if N.get((q[0] + a, q[1] + b), [0])[0] == 2]
            v[1] = zd[0] if zd else 1
    # walls of pillars/nooks keep their zone; check every wall face sees only its own zone
    for q, v in N.items():
        if v[0] == 3:
            for a, b in DIRS:
                n = N.get((q[0] + a, q[1] + b))
                if n and n[0] == 2 and n[1] != v[1]:
                    raise Fail('face mismatch %s' % (q,))
    # door must have exactly 2 floor neighbours on one axis, walls on the other
    for (dpos, a, c) in doors:
        i, j = dpos
        ew = [N.get((i + 1, j), [0])[0], N.get((i - 1, j), [0])[0]]
        ns = [N.get((i, j + 1), [0])[0], N.get((i, j - 1), [0])[0]]
        if not ((ew == [2, 2] and ns == [3, 3]) or (ns == [2, 2] and ew == [3, 3])):
            raise Fail('door shape %s' % (dpos,))
        zz = {N[(i + a2, j + b2)][1] for a2, b2 in DIRS}
        if zz != {zone[a], zone[c]}:
            raise Fail('door zones %s %s' % (dpos, zz))
    # wall texture variety (2) and decoration (3) like the originals
    for q, v in N.items():
        if v[0] == 3:
            rr = R.random()
            v[2] = 3 if rr < 0.06 else (2 if rr < 0.3 else 1)
        if v[0] == 2:
            v[2] = 1
        if v[0] == 4 and v[2] != 3:
            v[2] = 1
    # ---- objects
    def free_tiles(c, edge_ok=True):
        x1, y1, x2, y2 = room[c]
        out = []
        for i in range(x1, x2 + 1):
            for j in range(y1, y2 + 1):
                v = N.get((i, j))
                if v and v[0] == 2 and v[3] == 0 and (i, j) not in guard_set:
                    # keep door approach clear
                    if any(N.get((i + a, j + b), [0])[0] == 4 for a, b in DIRS):
                        continue
                    out.append((i, j))
        return out
    guard_set = set(guards.values())
    # start
    sx1, sy1, sx2, sy2 = room[start]
    st = R.choice([t for t in free_tiles(start)])
    N[st][3] = 1
    for c, t in guards.items():
        N[t][3] = 48
    fx1, fy1, fx2, fy2 = room[final]
    N[(fx1 + 1, fy1 + 1)][2] = 2
    N[(fx1 + 1, fy1 + 1)][3] = 2
    # look direction from start toward the guardian
    gt = guards[first]
    import math
    look = math.atan2(gt[1] - st[1], gt[0] - st[0])

    mids = [c for c in order if c not in (start, final) and c not in secret]
    # locks
    locked = {}
    door_edges = [(a, c, dpos) for (dpos, a, c) in doors if c not in (first, final) and c not in secret]
    R.shuffle(door_edges)
    door_edges.sort(key=lambda e: -depth[e[1]])
    chosen = []
    for e in door_edges:
        if len(chosen) == len(p['locks']):
            break
        if all(depth[e[1]] != depth[x[1]] or True for x in chosen):
            chosen.append(e)
    if len(chosen) < len(p['locks']):
        raise Fail('not enough doors to lock')
    for col, e in zip(p['locks'], chosen):
        locked[e[1]] = (col, e[2])

    def reach(open_locked):
        seen = {start}
        dq = deque([start])
        while dq:
            c = dq.popleft()
            nbrs = list(children[c])
            for n in nbrs:
                if n == final or n in secret:
                    continue
                if n in locked and n not in open_locked:
                    continue
                if n not in seen:
                    seen.add(n)
                    dq.append(n)
        return seen
    opened = set()
    doorlocks = []
    keyroom = {}
    pending = dict(locked)
    while pending:
        rs = reach(opened)
        ready = [c for c in pending if parent[c] in rs]
        if not ready:
            raise Fail('lock order')
        c = ready[0]
        col, dpos = pending.pop(c)
        opts = [x for x in rs if x not in (start, final)]
        kc = max(opts, key=lambda x: (depth[x] + R.random() * 2))
        t = R.choice(free_tiles(kc))
        N[t][3] = KEYS[col]
        doorlocks.append((dpos[0], dpos[1], col))
        opened.add(c)
    # quest objects: weighted toward deep rooms
    def place(code, count, nook=False):
        for _ in range(count):
            for tries in range(200):
                c = R.choices(mids, weights=[1 + depth[m] for m in mids])[0]
                ts = free_tiles(c)
                if nook:
                    ts = [t for t in ts if sum(N.get((t[0] + a, t[1] + b), [0])[0] == 2 for a, b in DIRS) == 3
                          and all(N.get((t[0] + a, t[1] + b), [0])[0] != 4 for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))]
                if ts:
                    t = R.choice(ts)
                    if nook:
                        # turn this edge tile into a nook: walls on both sides along the wall
                        x1, y1, x2, y2 = room[c]
                        if t[0] in (x1, x2):
                            side = [(t[0], t[1] - 1), (t[0], t[1] + 1)]
                        else:
                            side = [(t[0] - 1, t[1]), (t[0] + 1, t[1])]
                        if any(N[s][3] != 0 or N[s][0] != 2 for s in side):
                            continue
                        for s in side:
                            N[s] = [3, N[s][1], 1, 0]
                    N[t][3] = code
                    break
            else:
                raise Fail('place %d' % code)
    for c, kind in secret.items():
        x1, y1, x2, y2 = room[c]
        if kind == 'portal':
            N[(x1 + 1, y1 + 1)][2] = 2
            N[(x1 + 1, y1 + 1)][3] = 50
            dp = [d for (d, a, cc) in doors if cc == c][0]
            doorlocks.append((dp[0], dp[1], 'yellow'))
        else:
            ts = free_tiles(c)
            N[R.choice(ts)][3] = 30
            for _ in range(2):
                ts = free_tiles(c)
                N[R.choice(ts)][3] = 26
    q = {}
    if p.get('skulls'):
        q['skull'] = p['skulls']
        # ItemMap slots 1..5 are DemonSkull -> codes 18..22
        for k in range(p['skulls']):
            place(18 + k, 1)
    if p.get('fires'):
        place(37, p['fires'], nook=True)
    if p.get('prisoners'):
        cells = p['prisoners']
        for k in range(cells):
            place(38 if p.get('fires') else (37 + (k % 2)), 1, nook=True)
        place(31, cells)
    # shop + checkpoints + loot
    place(47, p.get('shops', 2), nook=True)
    place(49, p.get('checkpoints', 3), nook=True)
    place(17, p.get('coins', 6))
    place(26, p.get('potions', 5))
    place(7, p.get('weapons', 3))
    # enemies
    for _ in range(p['spawns']):
        c = R.choices(mids, weights=[2 + depth[m] for m in mids])[0]
        ts = free_tiles(c)
        if ts:
            N[R.choice(ts)][3] = 3
    # final checks
    for c in order:
        if c != start and not edge_door.get((parent[c], c)) and zone[c] == 1:
            pass
    zones = max(v[1] for v in N.values())
    sec = [(i, j) for (i, j), v in N.items() if v[3] == 50]
    return dict(N=N, W=W, H=H, zones=zones, secret_portal=sec, final_zone=final_zone, doorlocks=doorlocks,
                look=look, start=st, cells=order, depth=max(depth.values()))


def build(day):
    p = DAYS[day]
    errs = {}
    for attempt in range(4000):
        try:
            out = gen(day, p, attempt)
            out['attempt'] = attempt
            return out
        except Fail as e:
            k = str(e).split(' ')[0]
            errs[k] = errs.get(k, 0) + 1
    raise SystemExit('day %d failed %s' % (day, errs))


def ascii(out):
    N = out['N']
    sym = {1: 'S', 2: 'E', 3: 'u', 7: 'w', 17: '$', 26: '+', 27: 'r', 28: 'b', 29: 'g', 30: 'y', 31: 'k',
           37: 'F', 38: 'P', 47: 'M', 48: 'G', 49: 'C', 50: 'X'}
    for k in range(18, 23):
        sym[k] = 'K'
    rows = []
    for j in range(out['H'] - 1, -1, -1):
        r = ''
        for i in range(out['W']):
            v = N.get((i, j))
            if not v:
                r += ' '
            elif v[3]:
                r += sym.get(v[3], '?')
            else:
                r += 'H' if (v[0] == 4 and v[2] == 3) else {2: '.', 3: '#', 4: 'D'}[v[0]]
        rows.append(r.rstrip())
    return '\n'.join(rows)


if __name__ == '__main__':
    res = {}
    for d in DAYS:
        o = build(d)
        res[d] = o
        print('Day', d, 'secret', o['secret_portal'], 'attempt', o['attempt'], 'zones', o['zones'], 'nodes', len(o['N']),
              'depth', o['depth'], 'locks', o['doorlocks'])
        open('day%02d.txt' % d, 'w').write(ascii(o))
    data = {}
    for d, o in res.items():
        flat = []
        for (i, j), v in sorted(o['N'].items()):
            flat += [i, j] + v
        data[d] = dict(nodes=','.join(map(str, flat)), look=o['look'], secret=o['secret_portal'], locks=o['doorlocks'],
                       zones=o['zones'], W=o['W'], H=o['H'])
    json.dump(data, open('days.json', 'w'))
