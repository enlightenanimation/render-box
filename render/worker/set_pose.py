"""Where everybody and everything of a scene text stands in one shot: joints, hands, gaze, held things, simple bodies.

``stage`` reads one shot of a checked ``render.previs_scene.v1`` (``previs.validate_scene``) and answers its frame, its
camera, a ``Person`` for each figure and the set pieces, each where the shot has it. A ``Person`` turns the few words of
``shots[].people`` into places in the world, in metres: ``joints``, ``hands`` (``"l"`` and ``"r"``: ``do`` the
word of the hand, ``palm`` a point, ``fingers`` the way they go, ``normal`` the way the palm looks), ``head_axes`` (forward,
left, up), ``eyes`` (the way they look), ``held`` (a held piece's centre and axes). ``bodies`` and ``shaped`` are the same as simple solids, for a drawing without meshes.

Standard library only, so Blender's own Python and a small host's child can both read it.
"""

from __future__ import annotations

import math
import re
from typing import Any, Mapping, Sequence

try:
    from . import previs
except ImportError:  # loaded by path, beside previs.py
    import previs

#: Roles that throw no shadow, so that a window's light may stand outside the room.
OPEN_ROLES = {"wall", "floor", "ceiling", "ground", "road", "window", "lamp"}
#: What the last word of an id says about a piece without a ``shape``.
OPEN_THINGS = {"bowl": "bowl", "cup": "cup", "mug": "cup", "pan": "pan", "basket": "basket", "sink": "sink"}
CARRIERS = {"table", "counter", "cabinet", "bed", "seat"}
SKIN, HAIR, EYE, IRIS, LIPS, SHOE = "D9A383", "3A2A22", "F7F5F0", "1D1A1A", "8E3B3B", "35302E"
TOPS = ("E8C547", "5B8DD9", "7FB069")
TROUSERS = ("3F4C6B", "6B5B4B", "4A4A4A")


# -- small vectors ---------------------------------------------------------------------------------------------------

def add(a, b, k=1.0):
    return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]


def sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def length(a):
    return math.sqrt(dot(a, a))


def unit(a, other=(1.0, 0.0, 0.0)):
    n = length(a)
    return [a[0] / n, a[1] / n, a[2] / n] if n > 1e-9 else list(other)


def mix(*parts):
    """The sum of ``(vector, weight)`` pairs."""
    out = [0.0, 0.0, 0.0]
    for v, k in parts:
        out = add(out, v, k)
    return out


def across(v, axis):
    """``v`` made square to ``axis``, unit length."""
    flat = add(v, axis, -dot(v, axis))
    if length(flat) < 1e-6:
        flat = cross(axis, [0.0, 0.0, 1.0] if abs(axis[2]) < 0.9 else [1.0, 0.0, 0.0])
    return unit(flat)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


UP = [0.0, 0.0, 1.0]


# -- bodies ----------------------------------------------------------------------------------------------------------

class Body:
    """One thing a ray can meet. ``axes`` are its own x, y and z in the world, ``half`` its half sizes; a capsule has
    its two ends and their radii (``ends``) instead. A dome is the lower half of an ellipsoid. An ``open`` dome, cylinder
    or box has no top and is hollow."""

    def __init__(self, kind: str, center, half=None, axes=None, *, ends=None, color=(0.4, 0.4, 0.4), glow: float = 0.0,
                 casts: bool = True, person: bool = False, open: bool = False) -> None:
        self.kind, self.center, self.half = kind, center, half
        self.axes = axes or [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], UP]
        self.ends, self.color, self.glow, self.casts, self.person, self.open = ends, color, glow, casts, person, open

    def holds(self, p) -> bool:
        return self.half is not None and self.kind not in ("plane", "dome") and all(
            abs(dot(sub(p, self.center), ax)) <= h + 0.02 for ax, h in zip(self.axes, self.half))


def ball(center, half, axes, color) -> Body:
    return Body("ellipsoid", center, half, axes, color=color, person=True)


def limb(a, b, ra: float, rb: float, color) -> Body:
    if length(sub(b, a)) < 1e-4 + abs(ra - rb):
        r = max(ra, rb)
        return ball(a if ra >= rb else b, [r, r, r], None, color)
    return Body("capsule", None, ends=(a, b, ra, rb), color=color, person=True)


def rotation(rot_deg: Sequence[float]) -> list[list[float]]:
    """The x, y and z axes in the world of a body turned as Blender's XYZ Euler angles turn it."""
    cx, cy, cz = (math.cos(math.radians(a)) for a in rot_deg)
    sx, sy, sz = (math.sin(math.radians(a)) for a in rot_deg)
    return [[cy * cz, cy * sz, -sy],
            [sx * sy * cz - cx * sz, sx * sy * sz + cx * cz, sx * cy],
            [cx * sy * cz + sx * sz, cx * sy * sz - sx * cz, cx * cy]]


def piece_axes(piece: Mapping[str, Any]) -> list[list[float]]:
    return piece.get("axes") or rotation(piece["rotation_deg"])


def pointing(size: Sequence[float], way) -> list[list[float]]:
    """The axes of a piece whose longest side goes ``way``."""
    j = max(range(3), key=lambda i: size[i])
    side = across([way[1], -way[0], 0.0], way)
    axes = [way, side, cross(way, side)]
    return [axes[(i - j) % 3] for i in range(3)]


def piece_body(piece: Mapping[str, Any]) -> Body:
    """The plain body that fills a piece's size."""
    half = [max(s, 1e-3) / 2 for s in piece["size"]]
    kind = {"card": "plane", "sphere": "ellipsoid"}.get(piece["kind"], piece["kind"])
    casts = piece["role"] not in OPEN_ROLES and piece["kind"] != "plane"
    return Body(kind, list(piece["location"]), half, piece_axes(piece), color=piece["color"], glow=piece["emission"], casts=casts)


def shape_of(piece: Mapping[str, Any]) -> str | None:
    """The shape a piece names, or the one the last word of its id names when that is a thing with an open top: drawn as
    a plain body, a bowl would be a ball."""
    if piece["shape"] or piece["kind"] in ("plane", "card"):
        return piece["shape"]
    words = re.findall("[a-z]+", piece["id"].lower())
    return OPEN_THINGS.get(words[-1]) if words else None


def shaped(piece: Mapping[str, Any]) -> list[Body]:
    """A piece as what it is: a few bodies inside its size, whose colours are the piece's own and its second. The second
    colour of an open thing is what is in it; without one it is empty."""
    whole, shape = piece_body(piece), shape_of(piece)
    if shape is None:
        return [whole]
    c, axes, half = whole.center, whole.axes, whole.half
    one, two, full = piece["color"], piece["color_2"] or piece["color"], piece["color_2"] is not None
    out: list[Body] = []

    def at(x, y, z):  # each -1 to 1 across the size
        return mix((c, 1), (axes[0], x * half[0]), (axes[1], y * half[1]), (axes[2], z * half[2]))

    def part(kind, x, y, z, a, b, h, color=one, glow=0.0, open=False):
        out.append(Body(kind, at(x, y, z), [a * half[0], b * half[1], h * half[2]], axes, color=color, glow=glow, casts=whole.casts, open=open))

    def rod(a, b, r, color=one):
        out.append(Body("capsule", None, ends=(at(*a), at(*b), r, r), color=color, casts=whole.casts))

    def inside(level):  # what is in an open thing, or its own floor, a little above the one it stands on
        return level if full else -0.94
    if shape == "bowl":
        part("dome", 0, 0, 1, 1, 1, 1.9, open=True)
        part("cylinder", 0, 0, -0.88, 0.50, 0.50, 0.12)
        if full:
            part("cylinder", 0, 0, 0.45, 0.95, 0.95, 0.02, two)
    elif shape == "plate":
        part("dome", 0, 0, 1, 1, 1, 2)
        part("cylinder", 0, 0, 0.98, 0.66, 0.66, 0.06, two)
    elif shape == "pan":
        part("cylinder", 0, -0.35, 0, 1, 0.65, 1, open=True)
        part("cylinder", 0, -0.35, inside(-0.2), 0.99, 0.64, 0.03, two)
        rod((0, 0.32, 0.5), (0, 0.95, 0.7), 0.35 * half[2])
    elif shape == "cup":
        part("cylinder", -0.1, 0, 0, 0.80, 0.80, 1, open=True)
        part("cylinder", -0.1, 0, inside(0.65), 0.79, 0.79, 0.02, two)
        for a, b in (((0.62, 0, 0.55), (0.95, 0, 0.45)), ((0.95, 0, 0.45), (0.95, 0, -0.35)), ((0.95, 0, -0.35), (0.62, 0, -0.5))):
            rod(a, b, 0.11 * half[0])
    elif shape in ("open_box", "basket"):
        top = 1 if shape == "open_box" else 0.2
        part("box", 0, 0, (top - 1) / 2, 1, 1, (top + 1) / 2, open=True)
        part("box", 0, 0, inside(top - 0.45), 0.99, 0.99, 0.02, two)
        if shape == "basket":
            for a, b in (((-0.95, 0, 0.1), (-0.6, 0, 0.9)), ((-0.6, 0, 0.9), (0.6, 0, 0.9)), ((0.6, 0, 0.9), (0.95, 0, 0.1))):
                rod(a, b, 0.05 * half[2])
    elif shape == "sink":  # let into a counter, whose own top closes what is below: the dark inside is drawn at the rim
        part("box", 0, 0, 0, 1, 1, 1)
        part("box", 0, -0.1, 0.99, 0.88, 0.78, 0.03, two)
        rod((0, 0.88, 1), (0, 0.88, 1 + 0.18 / half[2]), 0.012)
        rod((0, 0.88, 1 + 0.18 / half[2]), (0, 0.2, 1 + 0.18 / half[2]), 0.012)
    elif shape == "jar":
        part("cylinder", 0, 0, -0.14, 1, 1, 0.86)
        part("cylinder", 0, 0, 0.86, 0.90, 0.90, 0.14, two)
    elif shape == "bottle":
        part("cylinder", 0, 0, -0.32, 1, 1, 0.68)
        part("ellipsoid", 0, 0, 0.34, 1, 1, 0.24)
        part("cylinder", 0, 0, 0.66, 0.34, 0.34, 0.26)
        part("cylinder", 0, 0, 0.92, 0.40, 0.40, 0.08, two)
    elif shape == "spoon":
        j = max(range(3), key=lambda i: half[i])
        ends = [[0.0] * 3, [0.0] * 3]
        ends[0][j], ends[1][j] = -1.0, 0.6
        rod(*ends, 0.004)
        size = [0.6, 0.6, 0.6]
        size[j] = 0.3
        ends[1][j] = 0.72
        part("ellipsoid", *ends[1], *(max(s, 0.012 / h) if i != j else s for i, (s, h) in enumerate(zip(size, half))))
    elif shape in ("plant", "tree"):
        pot = shape == "plant"
        part("cylinder", 0, 0, -0.70 if pot else -0.45, 0.50 if pot else 0.10, 0.50 if pot else 0.10, 0.30 if pot else 0.55, two)
        for i in range(11 if pot else 6):
            a, up = i * 2.399963, 0.35 + 0.9 * i / 10
            if pot:  # long leaves that lean out of the pot
                way = unit(mix((axes[0], math.cos(a)), (axes[1], math.sin(a)), (axes[2], up)))
                size = [0.10 * half[0], 0.24 * half[0], 0.42 * half[2]]
                leaf = [across(axes[2], way), cross(way, across(axes[2], way)), way]
                out.append(Body("ellipsoid", mix((at(0, 0, -0.35), 1), (way, 0.62 * half[2])), size, leaf, color=one, casts=whole.casts))
            else:
                part("ellipsoid", 0.42 * math.cos(a), 0.42 * math.sin(a), 0.25 + 0.5 * (i % 3) / 2, 0.55, 0.55, 0.32)
    elif shape in ("table", "chair"):
        top, thick = (0.94, 0.06) if shape == "table" else (-0.06, 0.07)
        part("box", 0, 0, top, 1, 1, thick)
        for x in (-0.9, 0.9):
            for y in (-0.88, 0.88):
                part("box", x, y, (top - 1) / 2, 0.06, 0.06, (top + 1) / 2)
        if shape == "chair":
            part("box", 0, 0.92, 0.5, 0.95, 0.07, 0.5)
    elif shape == "laptop":
        part("box", 0, 0, -0.95, 1, 1, 0.05)
        part("box", 0, 0.93, 0.02, 1, 0.05, 0.95)
        part("box", 0, 0.87, 0.04, 0.92, 0.02, 0.84, two, 0.35)
    elif shape == "lamp":
        part("cylinder", 0, 0, -0.96, 0.60, 0.60, 0.04, two)
        rod((0, 0, -0.95), (0, 0, 0.6), 0.06 * half[0], two)
        part("ellipsoid", 0, 0, 0.66, 1, 1, 0.34, one, whole.glow)
    else:  # a car, its longer side the way it drives
        long = half[0] > half[1]
        for z, h, a in ((-0.15, 0.42, 1.0), (0.56, 0.42, 0.55)):
            part("box", 0, 0, z, a if long else 0.96, 0.96 if long else a, h, one if a == 1 else two)
        wheel = [axes[0], axes[2], [-v for v in axes[1]]] if long else [axes[1], axes[2], axes[0]]
        for x in (-0.62, 0.62):
            for y in (-0.92, 0.92):
                r = 0.42 * half[2]
                out.append(Body("cylinder", at(*((x, y) if long else (y, x)), -0.58), [r, r, 0.09 * min(half[:2])], wheel, color=two, casts=whole.casts))
    return out


#: The cosine of the most a wrist bends, 65 degrees.
WRIST = math.cos(math.radians(65))


# -- people ----------------------------------------------------------------------------------------------------------

def bend(a, target, l1: float, l2: float, pole):
    """The middle and end of a two-bone limb from ``a`` towards ``target``, bent towards ``pole``."""
    d = sub(target, a)
    n = clamp(length(d), abs(l1 - l2) + 0.02, (l1 + l2) * 0.995)
    ax = unit(d, (0.0, 0.0, -1.0))
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    side = across(pole, ax)
    return mix((a, 1), (ax, x), (side, math.sqrt(max(0.0, l1 * l1 - x * x)))), add(a, ax, n)


class Person:
    """One figure in one shot: its joints, its bodies, and where the things in its hands are."""

    def __init__(self, figure: Mapping[str, Any], row: Mapping[str, Any], location, facing_deg: float, floor_z: float,
                 index: int, pieces: Mapping[str, Mapping[str, Any]], spot, camera) -> None:
        self.s = s = figure["height_m"] / 1.7
        self.row, self.pieces, self.spot, self.camera = row, pieces, spot, camera
        self.hair = figure["hair"]
        self.top = figure["top"] or previs.linear_rgb(TOPS[index % len(TOPS)])
        self.trousers = figure["bottom"] or previs.linear_rgb(TROUSERS[index % len(TROUSERS)])
        self.placed = row.get("joints", {})
        self.held: dict[str, tuple[list[float], list[list[float]]]] = {}
        self.bodies: list[Body] = []
        self.joints: dict[str, list[float]] = {}
        self.hands: dict[str, dict[str, Any]] = {}
        self.head: list[float] | None = None
        self.yaw_deg = facing_deg
        yaw = math.radians(facing_deg)
        self.f = [math.cos(yaw), math.sin(yaw), 0.0]
        self.l = [-self.f[1], self.f[0], 0.0]
        self.foot = [location[0], location[1], location[2] or floor_z]
        self.posture = row.get("posture", "stand")
        seat = row.get("seat_m", 0.45)
        hip = {"stand": 0.925 * s, "walk": 0.895 * s, "sit": seat + 0.10 * s, "lean": 0.90 * s, "crouch": 0.56 * s}
        self.hips = self.placed.get("hips") or self.at(0, 0, hip[self.posture])
        self._trunk()
        self._legs(seat)
        self._head()
        self._arms()

    def at(self, x: float, y: float, z: float) -> list[float]:
        """A point ``x`` ahead, ``y`` to the left and ``z`` above where the person stands, in metres."""
        return mix((self.foot, 1), (self.f, x), (self.l, y), (UP, z))

    def on(self, x: float, y: float, u: float) -> list[float]:
        """A point of the upper body: ahead, left and up its spine from the hips, in metres of a 1.7 m person."""
        return mix((self.hips, 1), (self.bf, x * self.s), (self.bl, y * self.s), (self.bu, u * self.s))

    def _trunk(self) -> None:
        """The upper body, leaning and turning as far as the hands need to come to their places."""
        lean = self.row.get("lean_deg", {"stand": 3, "walk": 7, "sit": 5, "lean": 26, "crouch": 24}[self.posture])
        turn = self.row.get("turn_deg", 0.0)
        if "head" in self.placed:
            v = sub(self.placed["head"], self.hips)
            lean = math.degrees(math.atan2(dot(v, self.f), max(0.05, v[2])))
        for name in ("left", "right"):  # who points at a thing turns towards it
            hand = self.row.get(name, {})
            if hand.get("do") == "point" and "turn_deg" not in self.row and hand.get("to") is not None \
                    and hand["to"] not in previs.HAND_PLACES:
                v = sub(self._place(hand["to"], self.hips), self.hips)
                turn = clamp(math.degrees(math.atan2(dot(v, self.l), dot(v, self.f))) * 0.4, -35, 35)
        self._stand_trunk(lean, turn)
        if "lean_deg" in self.row or "head" in self.placed:
            return
        reach = []
        for k, name in ((1, "left"), (-1, "right")):
            hand = self.row.get(name, {})
            if f"hand_{name[0]}" in self.placed or (hand.get("do") != "point" and hand.get("to") is not None
                                                    and hand["to"] not in previs.HAND_PLACES):
                reach.append((k, name))
        while reach and lean < 46:
            far = [k for k, name in reach if length(sub(self._goal(name, k)[0], self._shoulder(k))) > 0.56 * self.s]
            if not far:
                break
            lean += 5
            if "turn_deg" not in self.row and len(far) == 1:
                turn = clamp(turn - far[0] * 4, -28, 28)
            self._stand_trunk(lean, turn)

    def _stand_trunk(self, lean_deg: float, turn_deg: float) -> None:
        a, t = math.radians(lean_deg), math.radians(turn_deg)
        ahead = mix((self.f, math.cos(a)), (UP, -math.sin(a)))
        self.bu = mix((self.f, math.sin(a)), (UP, math.cos(a)))
        self.bf = mix((ahead, math.cos(t)), (self.l, math.sin(t)))
        self.bl = cross(self.bu, self.bf)

    def _shoulder(self, k: int) -> list[float]:
        return self.on(0.0, 0.172 * k, 0.445)

    def _legs(self, seat: float) -> None:
        s, p = self.s, self.posture
        low = max(0.08 * s, seat - 0.40 * s) if p == "sit" else 0.08 * s
        feet = {"stand": ((0.05, 0.10, low), (-0.03, -0.12, low)), "walk": ((0.30, 0.06, low), (-0.34, -0.06, 0.15 * s)),
                "sit": ((0.42, 0.12, low), (0.34, -0.12, low)), "lean": ((-0.05, 0.12, low), (-0.24, -0.12, low)),
                "crouch": ((0.16, 0.14, low), (-0.14, -0.12, 0.13 * s))}[p]
        shoe = previs.linear_rgb(SHOE)
        for k, side, (x, y, z) in ((1, "l", feet[0]), (-1, "r", feet[1])):
            hip = mix((self.hips, 1), (self.l, 0.088 * k * s))
            ankle = self.placed.get(f"ankle_{side}") or self.at(x * s, y * s, z)
            pole = sub(self.placed[f"knee_{side}"], hip) if f"knee_{side}" in self.placed \
                else mix((self.f, 1), (self.l, 0.12 * k), (UP, 0.3 if p in ("sit", "crouch") else 0))
            knee, ankle = bend(hip, ankle, 0.43 * s, 0.42 * s, pole)
            self.joints.update({f"hip_{side}": hip, f"knee_{side}": knee, f"ankle_{side}": ankle})
            tip = 0.065 if z > 0.1 * s and p != "sit" else 0.045  # a heel that is up points its toes down
            heel = mix((ankle, 1), (self.f, -0.03 * s), (UP, -0.035 * s))
            toe = mix((ankle, 1), (self.f, 0.15 * s), (self.l, 0.02 * k * s), (UP, -tip * s))
            self.bodies += [limb(hip, knee, 0.082 * s, 0.056 * s, self.trousers),
                            limb(knee, ankle, 0.055 * s, 0.040 * s, self.trousers),
                            limb(heel, toe, 0.044 * s, 0.034 * s, shoe)]

    def _place(self, what, eye) -> list[float]:
        """The point in the world a look or a hand is meant for."""
        if isinstance(what, list):
            return what
        if what == "camera":
            return self.camera
        return self.spot(what)

    def _head(self) -> None:
        s, row = self.s, self.row
        neck = self.on(0.0, 0.0, 0.475)
        rise = unit(mix((self.bu, 0.55), (UP, 0.45)))
        head = self.placed.get("head") or mix((neck, 1), (rise, 0.150 * s), (self.bf, 0.028 * s))
        ahead = unit([self.bf[0], self.bf[1], 0.0], self.f)
        base = math.atan2(ahead[1], ahead[0])

        def angles(what):
            v = sub(self._place(what, head), head)
            yaw = (math.atan2(v[1], v[0]) - base + math.pi) % (2 * math.pi) - math.pi
            return yaw, math.atan2(v[2], math.hypot(v[0], v[1]))
        gaze = angles(row["look"]) if "look" in row else (0.0, math.radians(-4))
        yaw, pitch = angles(row["face"]) if "face" in row else (gaze[0] * 0.88, gaze[1] * 0.8)
        yaw, pitch = clamp(yaw, -1.35, 1.35), clamp(pitch, -0.9, 0.7)
        # the eyes look the rest of the way, as far as eyes turn
        dy, dp = clamp(gaze[0] - yaw, -0.6, 0.6), clamp(gaze[1] - pitch, -0.45, 0.45)

        def way(y, p):
            return [math.cos(p) * math.cos(base + y), math.cos(p) * math.sin(base + y), math.sin(p)]
        hf, eyes = way(yaw, pitch), way(yaw + dy, pitch + dp)
        mouth = row.get("mouth", "closed")
        opened = {"closed": 0.0, "smile": 0.0, "open": 0.7}[mouth] if isinstance(mouth, str) else mouth
        # to the left shoulder is less than nothing; unless told, a head is never quite upright
        roll = -math.radians(row["head_tilt_deg"]) if "head_tilt_deg" in row else 0.05 if opened or mouth == "smile" else 0.02
        hl = unit(cross(UP, hf))
        hu = cross(hf, hl)
        hl, hu = mix((hl, math.cos(roll)), (hu, math.sin(roll))), mix((hu, math.cos(roll)), (hl, -math.sin(roll)))
        self.head, self.hf, self.hl, self.hu = head, hf, hl, hu
        self.head_axes = [hf, hl, hu]
        self.eyes = eyes
        self.joints.update({"head": head, "neck": neck, "chest": self.on(0, 0, 0.33), "hips": self.hips})
        axes, skin, hair = [hf, hl, hu], previs.linear_rgb(SKIN), previs.linear_rgb(HAIR)

        def h(x, y, z):
            return mix((head, 1), (hf, x * s), (hl, y * s), (hu, z * s))

        def oval(x, y, z, a, b, c, color):
            return ball(h(x, y, z), [a * s, b * s, c * s], axes, color)
        trunk = [self.bf, self.bl, self.bu]
        self.bodies += [ball(self.on(0, 0, 0.0), [0.112 * s, 0.158 * s, 0.13 * s], trunk, self.trousers),
                        ball(self.on(0.005, 0, 0.15), [0.106 * s, 0.148 * s, 0.20 * s], trunk, self.top),
                        ball(self.on(0.0, 0, 0.30), [0.112 * s, 0.160 * s, 0.185 * s], trunk, self.top),
                        limb(self.on(0, 0.145, 0.430), self.on(0, -0.145, 0.430), 0.056 * s, 0.056 * s, self.top),
                        limb(self.on(0, 0, 0.45), h(-0.012, 0, -0.05), 0.054 * s, 0.050 * s, skin)]
        # skull and jaw, nose, eyes that look somewhere, brows, mouth
        self.bodies += [oval(0, 0, 0.012, 0.094, 0.077, 0.108, skin), oval(0.010, 0, -0.044, 0.078, 0.064, 0.074, skin),
                        limb(h(0.088, 0, 0.012), h(0.101, 0, -0.018), 0.008 * s, 0.013 * s, skin)]
        for k in (1, -1):
            eye, r = h(0.0745, 0.0315 * k, 0.012), 0.0165 * s
            self.bodies += [ball(eye, [r, r, r * 0.86], axes, previs.linear_rgb(EYE)),
                            ball(add(eye, eyes, 0.0088 * s), [0.0098 * s] * 3, axes, previs.linear_rgb(IRIS)),
                            limb(h(0.090, 0.017 * k, 0.041), h(0.080, 0.045 * k, 0.040), 0.0045 * s, 0.0035 * s, hair)]
            if self.hair not in ("bob", "long"):
                self.bodies.append(oval(-0.005, 0.080 * k, -0.005, 0.020, 0.010, 0.028, skin))
        lips = previs.linear_rgb(LIPS)
        if opened > 0.05:
            self.bodies.append(oval(0.080, 0, -0.057, 0.011, 0.021, 0.004 + 0.0145 * opened, lips))
        else:
            up = 0.010 if mouth == "smile" else 0.001
            self.bodies += [limb(h(0.086, 0, -0.056), h(0.076, 0.026 * k, -0.056 + up), 0.0055 * s, 0.004 * s, lips)
                            for k in (1, -1)]
        if self.hair != "none":
            self.bodies.append(oval(-0.019, 0, 0.030, 0.099, 0.087, 0.104, hair))
        if self.hair in ("bob", "long"):
            low = -0.115 if self.hair == "bob" else -0.235
            self.bodies += [limb(h(-0.020, 0.068 * k, 0.03), h(-0.040, 0.082 * k, low), 0.034 * s, 0.030 * s, hair) for k in (1, -1)]
            self.bodies.append(oval(-0.065, 0, low / 2, 0.045, 0.085, 0.045 - low / 2, hair))
        if self.hair == "bun":
            self.bodies.append(oval(-0.115, 0, 0.075, 0.045, 0.045, 0.045, hair))

    def _goal(self, name: str, k: int):
        """``(palm, surface)``: where a hand's palm goes, and whether it lies on something."""
        s, hand = self.s, self.row.get(name, {})
        if f"hand_{name[0]}" in self.placed:
            return self.placed[f"hand_{name[0]}"], False
        do = hand.get("do", "rest")
        to = hand.get("to") or {"rest": {"sit": "lap", "lean": "ahead"}.get(self.posture, "side"), "open": "offer",
                                "point": "front", "hold": "chest", "fist": "chest"}[do]
        shoulder = self._shoulder(k)
        if to in ("chin", "cheek", "mouth", "head") and self.head is not None:
            x, y, z = {"chin": (0.085, 0.02, -0.135), "cheek": (0.066, 0.094, -0.040), "mouth": (0.135, 0.02, -0.07),
                       "head": (0.02, 0.115, 0.075)}[to]
            return mix((self.head, 1), (self.hf, x * s), (self.hl, y * k * s), (self.hu, z * s)), False
        if to == "side":
            swing = -0.24 * k if self.posture == "walk" else 0.05 if k > 0 else 0.11
            return self.on(swing, 0.20 * k, -0.13 + abs(swing) * 0.15), False
        if to == "lap":
            return mix((self.hips, 1), (self.f, 0.27 * s), (self.l, 0.075 * k * s), (UP, 0.095 * s)), True
        if to == "ahead":
            return mix((shoulder, 1), (self.f, 0.24 * s), (self.l, 0.06 * k * s), (UP, -0.44 * s)), True
        if to == "camera":
            way = sub(self.camera, shoulder)  # held out, but never into the lens nor before the face
            return mix((shoulder, 1), (unit(way), clamp(length(way) - 0.38, 0.20, 0.46 * s)), (self.bl, 0.07 * k * s), (UP, -0.06 * s)), False
        fixed = {"hip": (0.03, 0.185, 0.05), "belly": (0.23, 0.06, 0.15), "chest": (0.30, 0.07, 0.33),
                 "front": (0.47, 0.13, 0.36), "up": (0.14, 0.24, 0.90), "offer": (0.33, 0.19, 0.27)}
        if isinstance(to, str) and to in fixed:
            x, y, z = fixed[to]
            return self.on(x, y * k, z), False
        goal = self._place(to, shoulder)
        toward = sub(goal, shoulder)
        if do == "point" and length(toward) < 0.46 * s:  # a near thing is pointed at from the arm's own side
            return add(goal, unit(mix((self.bl, 0.8 * k), (self.bf, -0.35), (UP, 0.35))), 0.19 * s), False
        if do == "point":
            return add(shoulder, unit(toward), min((0.54 if length(toward) > s else 0.44) * s, max(0.1, length(toward) - 0.18 * s))), False
        if isinstance(to, list):
            return goal, False
        if to not in self.pieces:  # a person: the hand comes to the near shoulder
            return mix((goal, 1), (unit(toward), -0.16 * s), (UP, -0.20 * s)), False
        piece = self.pieces[to]
        half = [v / 2 for v in piece["size"]]
        if max(half[0], half[1]) > 0.18:  # a table or counter: the hand comes down on its top where the arm meets it
            axes = piece_axes(piece)
            want = sub(mix((shoulder, 1), (self.f, 0.30 * s), (self.l, 0.04 * k * s)), goal)
            x, y = (clamp(dot(want, axes[i]), min(0.0, 0.05 - half[i]), max(0.0, half[i] - 0.05)) for i in (0, 1))
            lift = 0.022 if hand.get("item") is None else self.pieces[hand["item"]]["size"][2] / 2 + 0.005
            return mix((goal, 1), (axes[0], x), (axes[1], y), (axes[2], half[2] + lift)), True
        return add(goal, unit(toward), -max(half[0], half[1]) - 0.015), False

    def _arms(self) -> None:
        s = self.s
        rows = []
        for k, name in ((1, "left"), (-1, "right")):
            hand = self.row.get(name, {})
            rows.append([k, name, hand, hand.get("do", "rest"), *self._goal(name, k)])
        item = rows[0][2].get("item")
        both = item if item is not None and item == rows[1][2].get("item") else None
        if both:  # one thing between two hands
            middle = mix((rows[0][4], 0.5), (rows[1][4], 0.5))
            for row in rows:
                row[4] = mix((middle, 1), (self.bl, row[0] * (self.pieces[both]["size"][0] / 2 + 0.018)))
            self.held[both] = (middle, self._turned(both))
        skin = previs.linear_rgb(SKIN)
        for k, name, hand, do, palm, surface in rows:
            side, to = name[0], hand.get("to")
            shoulder = self._shoulder(k)
            near_face = to in ("chin", "cheek", "mouth", "head")
            down, out, ahead = (-0.6, 1.0, 0.5) if near_face else (-1.0, 1.4, -0.35) if to == "hip" else (-1.0, 0.45, -0.35)
            pole = sub(self.placed[f"elbow_{side}"], shoulder) if f"elbow_{side}" in self.placed \
                else mix((UP, down), (self.bl, out * k), (self.bf, ahead))
            turns = (0,) if f"elbow_{side}" in self.placed else range(0, 141, 20)
            tries = []
            for turn in turns:  # a wrist bends only so far: the elbow lifts outwards until the hand lies as it should
                tries.append(self._reach(k, hand, do, surface, shoulder, palm, pole, turn, bool(both)))
                if tries[-1][0] >= WRIST:
                    break
            _, elbow, wrist, d, n = max(tries, key=lambda t: min(t[0], WRIST))
            palm = add(wrist, d, 0.055 * s)
            item = hand.get("item")
            if item and not both:
                piece, size, turned = self.pieces[item], self.pieces[item]["size"], self._turned(item)
                along = None
                if "to" in piece:  # a spoon or a pen, whose far end goes to something
                    along = unit(sub(self._place(piece["to"], palm), palm))
                    turned = pointing(size, along)
                deep = sum(abs(dot(n, turned[i])) * size[i] / 2 for i in range(3))
                if along:
                    rest = (along, max(0.0, max(size) / 2 - 0.045 * s))
                elif self._from_below(item):
                    rest = (d, 0.3 * min(size[:2]))
                else:
                    rest = (mix((d, 0.022 * s), (UP, 0.12 * size[2])), 1)
                self.held[item] = (mix((palm, 1), (n, min(deep, 0.02) + 0.012 * s if along else deep + 0.014 * s), rest), turned)
            self.joints.update({f"shoulder_{side}": shoulder, f"elbow_{side}": elbow, f"wrist_{side}": wrist, f"hand_{side}": palm})
            self.hands[side] = {"do": do, "palm": palm, "fingers": d, "normal": n}
            sleeve = mix((shoulder, 0.35), (elbow, 0.65))
            self.bodies += [limb(shoulder, sleeve, 0.052 * s, 0.049 * s, self.top), limb(sleeve, elbow, 0.040 * s, 0.037 * s, skin),
                            limb(elbow, wrist, 0.038 * s, 0.026 * s, skin)]
            self._hand(palm, d, n, k, do, skin)

    def _reach(self, k: int, hand, do: str, surface: bool, shoulder, palm, pole, turn: float, both: bool):
        """An arm whose palm comes to ``palm``, its elbow turned outwards by ``turn`` degrees: the cosine of the bend its
        wrist is asked for, then elbow, wrist, fingers and normal, its bend held within ``WRIST``."""
        s, d = self.s, unit(sub(palm, shoulder))
        for _ in range(3):  # the palm comes to its place, not the wrist: how the hand lies says where the wrist goes
            goal = add(palm, d, -0.055 * s)
            line = unit(sub(goal, shoulder), (0.0, 0.0, -1.0))
            low = across(pole, line)
            wide = cross(line, low)
            a, sign = math.radians(turn), 1 if k * dot(wide, self.bl) >= 0 else -1
            elbow, wrist = bend(shoulder, goal, 0.285 * s, 0.255 * s, mix((low, math.cos(a)), (wide, sign * math.sin(a))))
            fore = unit(sub(wrist, elbow))
            d, n = self._lie(k, hand, do, surface, fore, wrist, both)
            asked = dot(d, fore)
            if asked < WRIST:
                d = mix((fore, WRIST), (across(d, fore), math.sqrt(1 - WRIST * WRIST)))
                n = across(n, d)
        return asked, elbow, wrist, d, n

    def _lie(self, k: int, hand, do: str, surface: bool, fore, wrist, both: bool):
        """``(fingers, normal)``: the way a hand's fingers go and the way its palm looks, at the end of its forearm."""
        to, inward = hand.get("to"), [-k * v for v in self.bl]
        thing = to is not None and (isinstance(to, list) or to == "camera" or to not in previs.HAND_PLACES)
        if do == "point":
            d = unit(sub(self._place(to, wrist), wrist)) if thing else unit(mix((fore, 1), (self.bf, 0.6)))
            n = [0.0, 0.0, -1.0]
        elif do == "hold":
            d, n = unit(mix((fore, 0.8), (self.bf, 0.7))), inward
            if self._from_below(hand.get("item")) and not both:
                d, n = unit([d[0], d[1], 0.0], self.f), UP
        elif to in ("cheek", "chin", "mouth", "head"):
            d, n = unit(mix((fore, 0.6), (UP, 0.6))), sub(self.head, wrist)
        elif do == "open":
            d = unit(mix((fore, 0.6), (UP, 0.85), (self.bl, 0.25 * k)))  # raised, so that the palm is seen
            n = sub(self._place(to, wrist), wrist) if thing and to != "camera" \
                else mix((unit(sub(self.camera, wrist)), 1), (UP, 0.4), (inward, 0.3))
        elif surface:
            d, n = unit([fore[0], fore[1], 0.0], self.f), [0.0, 0.0, -1.0]
        elif to == "hip":
            d, n = unit(mix((inward, 0.7), (self.bf, 0.5), (UP, -0.5))), sub(self.on(0, 0, 0.05), wrist)
        else:
            d, n = fore, sub(self._place(to, wrist), wrist) if thing else inward
        return d, across(n, d)

    def _from_below(self, item) -> bool:
        """Whether a hand carries a thing on its palm: a bowl or a plate, wider than it is high."""
        size = self.pieces[item]["size"] if item else (0, 0, 1)
        return min(size[:2]) > 1.2 * size[2] and "to" not in self.pieces[item]

    def _turned(self, item) -> list[list[float]]:
        """The axes of a held thing, which turns with the one who holds it."""
        turn = self.pieces[item]["rotation_deg"]
        return rotation([turn[0], turn[1], turn[2] + self.yaw_deg + 90])

    def _hand(self, palm, d, n, k: int, do: str, skin) -> None:
        s = self.s * 1.08
        thumb = [k * v for v in cross(n, d)]
        self.bodies.append(ball(palm, [0.050 * s, 0.040 * s, 0.017 * s], [d, thumb, n], skin))
        for i, off in enumerate((0.029, 0.010, -0.009, -0.027)):  # the first finger lies beside the thumb
            curl = {"rest": 0.35, "open": 0.10, "hold": 0.95, "fist": 1.55, "point": 0.05 if i == 0 else 1.6}[do]
            fan = {"open": 0.30, "rest": 0.08}.get(do, 0.0) * off / 0.029
            size = (0.94, 1.0, 0.95, 0.78)[i] * s
            root = mix((palm, 1), (d, 0.043 * s), (thumb, off * s))
            way = unit(mix((d, math.cos(curl * 0.8)), (n, math.sin(curl * 0.8)), (thumb, fan)))
            tip = unit(mix((d, math.cos(curl * 1.9)), (n, math.sin(curl * 1.9)), (thumb, fan)))
            mid = add(root, way, 0.043 * size)
            self.bodies += [limb(root, mid, 0.0098 * s, 0.0090 * s, skin),
                            limb(mid, add(mid, tip, 0.036 * size), 0.0090 * s, 0.0075 * s, skin)]
        x, y, z = {"open": (0.6, 0.8, 0.1), "hold": (0.45, 0.35, 0.8), "fist": (0.6, 0.1, 0.7), "point": (0.6, 0.2, 0.6),
                   "rest": (0.85, 0.45, 0.2)}[do]
        root = mix((palm, 1), (d, -0.012 * s), (thumb, 0.032 * s))
        self.bodies.append(limb(root, add(root, unit(mix((d, x), (thumb, y), (n, z))), 0.062 * s), 0.0125 * s, 0.0092 * s, skin))


# -- a shot ----------------------------------------------------------------------------------------------------------

def figure_place(figure: Mapping[str, Any], frame: int) -> tuple[list[float], float]:
    """Where a figure's own keys put it at a frame."""
    keys = figure["keys"]
    a = max((k for k in keys if k["f"] <= frame), key=lambda k: k["f"], default=keys[0])
    b = min((k for k in keys if k["f"] > frame), key=lambda k: k["f"], default=a)
    t = clamp((frame - a["f"]) / max(1, b["f"] - a["f"]), 0, 1)
    turn = (b.get("facing_deg", 0) - a.get("facing_deg", 0) + 180) % 360 - 180
    return [p + (q - p) * t for p, q in zip(a["location"], b["location"])], a.get("facing_deg", 0) + turn * t


def apart(pieces: Mapping[str, Mapping[str, Any]], held: Mapping[str, Any], hidden) -> dict[str, Mapping[str, Any]]:
    """The pieces with no small one sunk into what carries it, and no two small ones inside one another: the one no hand holds, or else the smaller one, goes the
    shortest way aside that stays on what carries it. What lies in an open thing stays there, and so does a thing that
    finds no free place."""
    def box(name, at=None):
        piece = pieces[name]
        at, axes = (held[name][0], held[name][1]) if name in held else (at or piece["location"], piece_axes(piece))
        half = [sum(abs(axis[i]) * size / 2 for axis, size in zip(axes, piece["size"])) for i in range(3)]
        return [c - h for c, h in zip(at, half)], [c + h for c, h in zip(at, half)]

    def deep(a, b):  # how far two boxes stand in one another, along each axis
        return [min(a[1][i], b[1][i]) - max(a[0][i], b[0][i]) for i in range(3)]

    def lies_in(a, b):
        middle, wide = [(a[0][i] + a[1][i]) / 2 for i in (0, 1)], [a[1][i] - a[0][i] for i in (0, 1)]
        return all(b[0][i] < middle[i] < b[1][i] and wide[i] < 0.8 * (b[1][i] - b[0][i]) for i in (0, 1))
    small = [k for k, p in pieces.items() if k not in hidden and "from" not in p and "to" not in p and max(p["size"]) < 0.5
             and p["kind"] not in ("plane", "card") and p["role"] not in OPEN_ROLES | {"door", "sign", "ceiling"}]
    small.sort(key=lambda k: (k not in held, -math.prod(pieces[k]["size"]), k))
    out, stand = dict(pieces), {}
    for name in small:
        mine, piece = box(name), pieces[name]
        tops = [box(k)[1][2] for k, p in pieces.items() if p["role"] in CARRIERS and k not in (name, *hidden)
                and all(abs(p["location"][i] - piece["location"][i]) < (box(k)[1][i] - box(k)[0][i]) / 2 for i in (0, 1))]
        sunk = [top - mine[0][2] for top in tops if 1e-4 < top - mine[0][2] < min(0.08, 0.6 * (mine[1][2] - mine[0][2]))]
        if name not in held and sunk:
            x, y, z = piece["location"]
            out[name] = piece = {**piece, "location": [x, y, z + max(sunk)]}
            mine = box(name, piece["location"])
        inside = [k for k in stand if (shape_of(pieces[k]) in OPEN_THINGS.values() or pieces[k]["shape"] == "open_box") and lies_in(mine, stand[k])]
        meets = [k for k, b in stand.items() if k not in inside and min(deep(mine, b)) > 0.01]
        if name not in held and meets:
            carriers = [box(k) for k, p in pieces.items() if k not in small and p["kind"] == "box" and k not in hidden]
            carriers = [b for b in carriers if abs(b[1][2] - mine[0][2]) < 0.06
                        and all(b[0][i] <= piece["location"][i] <= b[1][i] for i in (0, 1))]
            ways = []
            for other in meets:
                b = stand[other]
                for i in (0, 1):
                    for step in (b[1][i] - mine[0][i] + 0.015, b[0][i] - mine[1][i] - 0.015):
                        at = [v + step if j == i else v for j, v in enumerate(piece["location"])]
                        new = box(name, at)
                        if all(min(deep(new, c)) <= 0 for k, c in stand.items() if k not in inside) and \
                                all(b[0][j] <= new[0][j] and new[1][j] <= b[1][j] for b in carriers for j in (0, 1)):
                            ways.append((abs(step), i, step > 0, at))
            if ways:
                at = min(ways)[3]
                out[name], mine = {**piece, "location": at}, box(name, at)
        stand[name] = mine
    return out


def stage(scene: Mapping[str, Any], shot: Mapping[str, Any], aspect: float):
    """One shot's frame, camera, people and set pieces, each where the shot has it."""
    frame = (shot["frame_in"] + shot["frame_out"]) // 2
    pieces = {p["id"]: {**p, **shot["places"].get(p["id"], {})} for p in scene["set"]}
    rows = {r["who"]: dict(r) for r in shot["people"]}
    for look in shot["looks"]:
        rows.setdefault(look["who"], {"who": look["who"]}).setdefault("look", look["at"])
    places = {}
    for fig in scene["figures"]:
        row = rows.get(fig["id"], {})
        at, facing = figure_place(fig, frame)
        places[fig["id"]] = (row.get("location", at), row.get("facing_deg", facing))
    cam = shot["camera"]
    camera = cam["keys"][0]["location"]
    first, spots = pieces, {k: v["location"] for k, v in pieces.items()}
    for fig in scene["figures"]:
        at = places[fig["id"]][0]
        spots[fig["id"]] = [at[0], at[1], (at[2] or scene["floor_z"]) + fig["height_m"] * 0.9]
    for _ in range(3):  # a look follows the thing in the hand, the hand the camera, the camera the eyes
        people, held = {}, {}
        for i, fig in enumerate(scene["figures"]):
            at, facing = places[fig["id"]]
            people[fig["id"]] = who = Person(fig, rows.get(fig["id"], {}), at, facing, scene["floor_z"], i, pieces,
                                             spots.__getitem__, camera)
            held.update(who.held)
        pieces = apart(first, held, shot["hidden"])
        spots = {**spots, **{k: v["location"] for k, v in pieces.items()}, **{k: v[0] for k, v in held.items()}, **{k: v.head for k, v in people.items()}}
        view = previs.camera_at(cam, frame, scene["fps"], None, spots.get(cam["aim_on"]), aspect)
        camera = view["location"]
    moved = []
    for name, piece in pieces.items():
        if name in held:
            piece = {**piece, "location": held[name][0], "axes": held[name][1]}
        elif "from" in piece:  # a thin piece from one point to another, as long as the way between them
            a, b = (spots[v] if isinstance(v, str) else v for v in (piece["from"], piece["to"]))
            size = list(piece["size"])
            size[size.index(max(size))] = max(length(sub(b, a)), 1.01 * max(size[:2]), 0.01)
            piece = {**piece, "size": size, "location": mix((a, 0.5), (b, 0.5)), "axes": pointing(size, unit(sub(b, a)))}
        if name not in shot["hidden"]:
            moved.append(piece)
    return frame, view, people, moved
