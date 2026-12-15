"""An L-bracket. cad.build runs this with build123d and reads `result`. Millimetres.

Expected volume: base 60*40*5 + wall 5*40*40 - shared 5*40*5 - two holes pi*3^2*5 = 18717.26 mm3.
"""
from build123d import Align, Box, BuildPart, Cylinder, Locations, Mode

LENGTH, WIDTH, HEIGHT, WALL = 60.0, 40.0, 40.0, 5.0
HOLE_R, HOLE_X = 3.0, (25.0, 45.0)
CORNER = (Align.MIN, Align.MIN, Align.MIN)

with BuildPart() as bracket:
    Box(LENGTH, WIDTH, WALL, align=CORNER)               # base plate on the bed
    Box(WALL, WIDTH, HEIGHT, align=CORNER)               # upright wall at x = 0
    for x in HOLE_X:
        with Locations((x, WIDTH / 2, 0)):
            Cylinder(HOLE_R, WALL, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

result = bracket.part
