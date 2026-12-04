"""bake.py <params.json> <out>: the last train's arrival, its doors and the rat's dash, once, into <out>/bake.json.

The train runs along the platform towards -x at a steady speed until its front passes the braking board, then slows at
a = min(a_max, share * grip * g): the most the wheels can take from wet rail before they slide, or the brake's own
limit. It stops where that puts it (v^2 / 2a after the board). The doors open after a pause, stay open for `dwell`
seconds and close. The rat waits at the worn place on the platform edge (x = rat.x) where the rear door usually stops;
it sets off for the nearest door once that door has stopped, after `react` seconds, at `speed`, and gets in if it
reaches the door before the doors have closed. Then the train pulls away at `pull`. Standard library only; it repeats
byte for byte.
"""
import json
import math
import os
import sys

P = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
FPS, N = 24, P['frames']
G = 9.81
T, R = P['train'], P['rat']
a = min(T['a_max'], T['share'] * P['grip'] * G)          # the braking the rail allows
t_brake = T['v'] / a                                     # seconds from the board to the stop
d_brake = T['v'] ** 2 / (2 * a)
f_board = T['board_frame']                               # the frame the front passes the board
x_stop = T['board_x'] - d_brake                          # where the front stops
f_stop = f_board + t_brake * FPS
f_open = f_stop + T['open_after'] * FPS
f_close = f_open + P['dwell'] * FPS                      # the doors begin to close
f_shut = f_close + T['close_s'] * FPS
f_go = f_shut + T['go_after'] * FPS

doors = [x_stop + d for d in T['doors']]                 # door centres when stopped
near = min(doors, key=lambda x: abs(x - R['x']))
gap = abs(near - R['x'])
t_run = 0.0 if gap < R['reach'] else R['react'] + (gap - R['reach']) / R['speed']
f_reach = f_open + t_run * FPS if gap >= R['reach'] else f_open + R['react'] * FPS
aboard = f_reach < f_close + 0.5 * T['close_s'] * FPS     # through before the doors are half shut


def front(f):
    """The train's front, x in metres, on frame f (fractional)."""
    if f <= f_board:
        return T['board_x'] + T['v'] * (f_board - f) / FPS
    if f <= f_stop:
        t = (f - f_board) / FPS
        return T['board_x'] - (T['v'] * t - 0.5 * a * t * t)
    if f <= f_go:
        return x_stop
    t = (f - f_go) / FPS
    return x_stop - 0.5 * T['pull'] * t * t


def speed(f):
    return (front(f - 0.5) - front(f + 0.5)) * FPS


def doors_open(f):
    """0 shut, 1 open: they slide in half a second."""
    if f < f_open or f > f_shut:
        return 0.0
    if f < f_open + 12:
        return (f - f_open) / 12
    if f > f_close:
        return max(0.0, 1 - (f - f_close) / (f_shut - f_close))
    return 1.0


def rat(f):
    """Where the rat is (x along the edge, y back from the edge, z up) and what it is doing."""
    x, y, z, act = R['x'], R['y'], 0.0, 'wait'
    if f < R['come_frame']:                                # under the bench with its bit of bun
        return [R['bench_x'], R['bench_y'], 0.0, 'bun']
    if f < R['edge_frame']:                                # to the edge
        u = (f - R['come_frame']) / (R['edge_frame'] - R['come_frame'])
        u = u * u * (3 - 2 * u)
        return [R['bench_x'] + (x - R['bench_x']) * u, R['bench_y'] + (y - R['bench_y']) * u, 0.0, 'walk']
    t_go = f_open + R['react'] * FPS
    if f < t_go:
        return [x, y, z, 'wait']
    dirn = -1.0 if near < x else 1.0
    if gap >= R['reach']:
        run = min(gap - R['reach'], (f - t_go) / FPS * R['speed'])
        x = R['x'] + dirn * run
        act = 'dash'
        if run >= gap - R['reach'] - 1e-6:
            act = 'stop'
    if aboard and f >= f_reach:                            # the jump over the gap and in
        u = min(1.0, (f - f_reach) / (R['jump_s'] * FPS))
        x = near - dirn * 0.05 * (1 - u)
        y = R['y'] * (1 - u) - T['in_y'] * u
        z = T['floor_z'] * u + 0.12 * math.sin(math.pi * u)
        act = 'jump' if u < 1 else 'aboard'
        if f > f_go:                                       # inside, it goes where the train goes
            x = near + (front(f) - x_stop)
    return [round(x, 4), round(y, 4), round(z, 4), act]


frames = range(1, N + 1)
out = {'frames': N, 'grip': P['grip'], 'decel': round(a, 4), 'brake_m': round(d_brake, 3),
       'x_stop': round(x_stop, 3), 'doors': [round(d, 3) for d in doors], 'near_door': round(near, 3),
       'gap': round(gap, 3), 'aboard': aboard,
       'f_board': f_board, 'f_stop': round(f_stop, 2), 'f_open': round(f_open, 2), 'f_close': round(f_close, 2),
       'f_shut': round(f_shut, 2), 'f_go': round(f_go, 2), 'f_reach': round(f_reach, 2),
       'front': [round(front(f), 4) for f in frames], 'speed': [round(speed(f), 4) for f in frames],
       'door': [round(doors_open(f), 4) for f in frames], 'rat': [rat(f) for f in frames]}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'bake.json'), 'w') as fh:
    json.dump(out, fh, separators=(',', ':'))
print('grip', P['grip'], '; decel', round(a, 3), 'm/s2 ; stops', round(d_brake, 2), 'm after the board, front at',
      round(x_stop, 2), '; nearest door', round(near, 2), 'm, the rat at', R['x'], '; doors open', round(f_open),
      'close', round(f_close), '; the rat', 'gets in at frame %d' % round(f_reach) if aboard else
      'reaches the door at frame %d, too late' % round(f_reach))
