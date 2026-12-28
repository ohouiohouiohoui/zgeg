"""Grille de blocs, rotation des blockstates et écriture de structures NBT."""
import gzip, struct, re

DATA_VERSION = 3955  # Minecraft 1.21.1
_ROT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def parse(b):
    m = re.match(r'([a-z0-9_:]+)(?:\[(.*)\])?$', b)
    name = m.group(1) if ':' in m.group(1) else 'minecraft:' + m.group(1)
    return name, dict(kv.split('=') for kv in m.group(2).split(',')) if m.group(2) else {}


def rotate_state(b, n):
    if '[' not in b:
        return b
    name, p = parse(b)
    for _ in range(n % 4):
        if p.get('facing') in _ROT:
            p['facing'] = _ROT[p['facing']]
        if p.get('axis') in ('x', 'z'):
            p['axis'] = 'z' if p['axis'] == 'x' else 'x'
    return name + '[' + ','.join(f'{k}={v}' for k, v in p.items()) + ']'


class Grid(dict):
    """{(x, y, z): 'bloc[état]'} ; y=0 est la couche du sol."""

    def put(self, x, y, z, b):
        if b is None:
            self.pop((x, y, z), None)
        else:
            self[x, y, z] = b

    def box(self, x0, y0, z0, x1, y1, z1, b):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, b)

    def walls(self, x0, y0, z0, x1, y1, z1, b):
        self.box(x0, y0, z0, x1, y1, z0, b)
        self.box(x0, y0, z1, x1, y1, z1, b)
        self.box(x0, y0, z0, x0, y1, z1, b)
        self.box(x1, y0, z0, x1, y1, z1, b)

    def disc(self, cx, y, cz, r, b, inner=None):
        R = int(r) + 1
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                d = (x * x + z * z) ** .5
                if d <= r + .3 and (inner is None or d > inner + .3):
                    self.put(round(cx + x), y, round(cz + z), b)

    def tube(self, cx, y0, y1, cz, r, b):
        for y in range(y0, y1 + 1):
            self.disc(cx, y, cz, r, b, r - 1)

    def dome(self, cx, y, cz, r, b, h=None):
        h = h or r
        for dy in range(0, h + 1):
            rr = r * max(0, 1 - (dy / (h + .4)) ** 2) ** .5
            nxt = r * max(0, 1 - ((dy + 1) / (h + .4)) ** 2) ** .5
            self.disc(cx, y + dy, cz, rr, b, min(rr - 1, nxt - .3) if dy < h else None)

    def gable(self, x0, y, z0, x1, z1, mat, fill, over=0):
        """Toit à deux pans, faîtage selon x. mat = préfixe (ex: 'spruce')."""
        a, b, dy = z0 - over, z1 + over, 0
        while a <= b:
            for x in range(x0 - over, x1 + over + 1):
                if a == b:
                    self.put(x, y + dy, a, f'{mat}_slab[type=bottom]')
                else:
                    self.put(x, y + dy, a, f'{mat}_stairs[facing=south,half=bottom]')
                    self.put(x, y + dy, b, f'{mat}_stairs[facing=north,half=bottom]')
            if b - a > 1:
                for x in (x0, x1):
                    self.box(x, y + dy, a + 1, x, y + dy, b - 1, fill)
            a, b, dy = a + 1, b - 1, dy + 1
        return y + dy

    def hip(self, x0, y, z0, x1, z1, mat, steps=99):
        """Toit à quatre pans en escaliers, fermé par une terrasse."""
        k = 0
        while x0 <= x1 and z0 <= z1 and k < steps:
            if x0 == x1 or z0 == z1:
                self.box(x0, y, z0, x1, y, z1, f'{mat}_slab[type=bottom]')
                return y + 1
            for x in range(x0, x1 + 1):
                self.put(x, y, z0, f'{mat}_stairs[facing=south,half=bottom]')
                self.put(x, y, z1, f'{mat}_stairs[facing=north,half=bottom]')
            for z in range(z0 + 1, z1):
                self.put(x0, y, z, f'{mat}_stairs[facing=east,half=bottom]')
                self.put(x1, y, z, f'{mat}_stairs[facing=west,half=bottom]')
            x0, z0, x1, z1, y, k = x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1, k + 1
        if x0 <= x1 and z0 <= z1:
            self.box(x0, y - 1, z0, x1, y - 1, z1, f'{mat}_slab[type=top]')
        return y

    def stamp(self, other, x, z, w, d, rot):
        """Pose `other` (empreinte w×d, façade au sud) tourné de rot quarts de tour."""
        for (a, y, c), b in other.items():
            if rot == 0:
                p = (a, c)
            elif rot == 1:
                p = (d - 1 - c, a)
            elif rot == 2:
                p = (w - 1 - a, d - 1 - c)
            else:
                p = (c, w - 1 - a)
            self[x + p[0], y, z + p[1]] = rotate_state(b, rot)


# --- NBT minimal -----------------------------------------------------------
def _s(t):
    t = t.encode()
    return struct.pack('>H', len(t)) + t


def _tag(v):
    if isinstance(v, int):
        return 3, struct.pack('>i', v)
    if isinstance(v, str):
        return 8, _s(v)
    if isinstance(v, dict):
        out = b''
        for k, x in v.items():
            t, d = _tag(x)
            out += bytes([t]) + _s(k) + d
        return 10, out + b'\0'
    parts = [_tag(x) for x in v]
    return 9, bytes([parts[0][0] if parts else 0]) + struct.pack('>i', len(parts)) + b''.join(p[1] for p in parts)


def structure_bytes(cells):
    """cells: {(x,y,z): bloc} -> (origine, octets .nbt)."""
    mn = [min(p[i] for p in cells) for i in range(3)]
    mx = [max(p[i] for p in cells) for i in range(3)]
    pal, idx, blocks = [], {}, []
    for p in sorted(cells, key=lambda p: (p[1], p[0], p[2])):
        b = cells[p]
        if b not in idx:
            n, pr = parse(b)
            idx[b] = len(pal)
            pal.append({'Name': n, **({'Properties': pr} if pr else {})})
        blocks.append({'state': idx[b], 'pos': [p[i] - mn[i] for i in range(3)]})
    root = {'DataVersion': DATA_VERSION, 'size': [mx[i] - mn[i] + 1 for i in range(3)],
            'palette': pal, 'blocks': blocks, 'entities': []}
    return mn, gzip.compress(b'\x0a\0\0' + _tag(root)[1], mtime=0)
