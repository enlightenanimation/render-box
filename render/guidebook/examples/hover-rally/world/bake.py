# bake.py: the race as a game. Integers only (Q16: 65536 is one metre, one metre a second, one second), one tick a film
# frame, ten steps a tick, so every machine gets the same race. The input log is the only thing a person writes:
# a word at a tick for each craft. bake.sh runs it once into out/bake.json, which film.py and mix.py both read: nothing in the picture or the sound is keyed by hand.
import json

ONE = 65536
STEPS = 10
DT = ONE // (24 * STEPS)  # one step, in Q16 seconds
G = 9 * ONE + 53084  # 9.81 m/s^2
L = 17694  # 0.27 m: nose to tail, the distance at which two craft touch


def mul(a, b):
    assert isinstance(a, int) and isinstance(b, int), 'the game takes integers only'
    return (a * b) >> 16


def div(a, b):
    return (a << 16) // b


def isqrt(n):
    if n <= 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


class World:
    """The ground along the line: heights in millimetres every 100 mm of track, from params.json."""

    def __init__(s, dune):
        a, n, top = dune  # where the dune starts, how long its face is, how high (mm)
        s.h = []
        for i in range(0, 200):
            u = max(0, min(n, i * 100 - a)) * 1000 // n  # 0..1000 up the face
            s.h.append(div(top * u * u * (3000 - 2 * u) // 10**9, 1000))

    def height(s, d):
        i = max(0, min(len(s.h) - 2, d // 6554))
        u = d - i * 6554
        return s.h[i] + (s.h[i + 1] - s.h[i]) * u // 6554

    def grade(s, d):
        """Rise over run here; the pull back down the hill is G * grade / sqrt(1 + grade^2)."""
        i = max(0, min(len(s.h) - 2, d // 6554))
        g = div(s.h[i + 1] - s.h[i], 6554)
        return div(mul(G, g), isqrt((ONE * ONE) + g * g))


class Craft:
    def __init__(s, name, thrust, lane, d0):
        s.name, s.thrust, s.lane = name, thrust, lane
        s.d, s.v, s.n, s.fan, s.want, s.boost, s.slow = d0, 0, lane, 0, 0, 0, 0
        s.mode, s.yaw, s.spin, s.alive, s.drop = 'race', 0, 0, True, 0

    def state(s):
        return {
            'd': s.d,
            'v': s.v,
            'n': s.n,
            'fan': s.fan,
            'yaw': s.yaw,
            'mode': s.mode,
            'alive': s.alive,
            'drop': s.drop,
            'boost': s.boost > 0,
        }


def run(params):
    """Every tick of the race: [{craft: state}] for ticks 0..frames, and the events it had."""
    P = params
    W = World(P['dune'])
    seven = Craft('seven', P['thrust_seven'], P['lane_seven'], 0)
    seven.drag = P['drag_seven']
    one = Craft('one', P['thrust_one'], P['lane_one'], P['start_one'])
    one.drag = P['drag_one']
    log = {(t, c): w for c, ws in P['log'].items() for t, w in ws}
    choke, flag = P['choke_ticks'], P['flag_d']
    out, ev = [], []
    for t in range(P['frames'] + 3):
        for c in (seven, one):
            w = log.get((t, c.name))
            if w == 'go':
                c.want = ONE
            elif w == 'boost':
                c.boost = 60  # the old turbo: two and a half seconds
            elif w == 'back' and c.mode == 'race':
                c.mode = 'turn'
                c.spin = 0
                ev.append((t, c.name, 'back'))
            elif w == 'on':
                pass  # keep going
            elif w:
                raise ValueError('no such word: %s' % w)
        for _ in range(STEPS):
            for c, o in ((seven, one), (one, seven)):
                c.fan += (c.want * (1 if c.alive else 0) - c.fan) // 40 if c.mode != 'down' else (ONE // 6 - c.fan) // 40
                pull = W.grade(c.d)
                if c.mode in ('race', 'push'):
                    a = mul(c.thrust, c.fan) + (3 * ONE if c.boost > 0 else 0) - mul(c.drag, mul(c.v, abs(c.v))) - pull
                    if c.mode == 'push':  # two craft, one pushing: half of both thrusts each
                        a = (a + mul(o.thrust, o.fan) - mul(o.drag, mul(o.v, abs(o.v))) - W.grade(o.d)) // 2
                elif c.mode == 'turn':  # stop and turn round on the spot
                    a = -c.v * 6
                    c.spin = min(ONE, c.spin + ONE // (24 * STEPS))
                    c.yaw = mul(c.spin, 32768)
                    if c.spin >= ONE:
                        c.mode = 'down'
                elif c.mode == 'down':  # drift back down beside the other, nose downhill
                    a = -pull - mul(c.drag, mul(c.v, abs(c.v))) - (ONE if c.v > -ONE // 2 else 0) * 0
                    c.n += (P['pass_lane'] - c.n) // 60
                    if c.d < o.d - L - ONE // 12:
                        c.mode = 'round'
                        c.spin = ONE
                elif c.mode == 'round':  # turn back uphill behind it, and drive into its tail
                    a = -c.v * 6
                    c.spin = max(0, c.spin - ONE // (20 * STEPS))
                    c.yaw = mul(c.spin, 32768)
                    c.n += (o.n - c.n) // 30
                    if c.spin == 0:
                        c.mode = 'push_in'
                elif c.mode == 'push_in':
                    a = mul(c.thrust, c.fan) - mul(c.drag, mul(c.v, abs(c.v))) - pull
                    c.n += (o.n - c.n) // 30
                    if o.d - c.d <= L:
                        c.mode = o.mode = 'push'
                        c.d = o.d - L
                        o.alive = True
                        o.want = ONE
                        c.v = o.v = (c.v + o.v) // 2
                        ev.append((t, c.name, 'bump'))
                if not c.alive:  # a dead fan: the skirt sags and grips after a short slide
                    c.drop = min(ONE, c.drop + ONE // 120)
                    a = -pull * (ONE - c.drop) // ONE - c.v * 4
                elif c.drop:
                    c.drop = max(0, c.drop - ONE // 60)
                c.v += mul(a, DT)
                c.d += mul(c.v, DT)
                if c.mode == 'push' and c is one:
                    c.d = o.d - L
                if c.d >= flag and c.mode in ('race', 'push'):
                    c.want = ONE // 5
                    c.v = min(c.v, max(0, c.v - mul(6 * ONE, DT)))
                    if (t, c.name, 'flag') not in ev and not any(e[1] == c.name and e[2] == 'flag' for e in ev):
                        ev.append((t, c.name, 'flag'))
                if c.boost > 0 and _ == STEPS - 1:
                    c.boost -= 1
            for c in (seven, one):  # sand in the fan: too slow on the hill too long, and it stops
                if c.alive and c.mode == 'race' and c.v < ONE // 25 and W.grade(c.d) > ONE and c.d < flag:
                    c.slow += 1
                    if c.slow > choke * STEPS:
                        c.alive = False
                        c.want = 0
                        ev.append((t, c.name, 'choke'))
                else:
                    c.slow = 0
        if seven.mode != 'push' and one.mode == 'race' and seven.n == one.n and abs(seven.d - one.d) < L:
            pass
        out.append({'seven': seven.state(), 'one': one.state()})
    return out, ev


if __name__ == '__main__':
    import os, sys

    P = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'params.json'))
    T, E = run(P)
    out = sys.argv[2] if len(sys.argv) > 2 else 'out'
    os.makedirs(out, exist_ok=True)
    keys = ('d', 'v', 'n', 'fan', 'yaw', 'drop')
    race = {c: {k: [T[t][c][k] for t in range(len(T))] for k in keys} for c in ('seven', 'one')}
    for c in race:
        race[c]['alive'] = [int(T[t][c]['alive']) for t in range(len(T))]
    with open(os.path.join(out, 'bake.json'), 'w') as f:
        json.dump({'q16': ONE, 'events': E, 'ticks': race}, f, separators=(',', ':'))
    print('events', E)
