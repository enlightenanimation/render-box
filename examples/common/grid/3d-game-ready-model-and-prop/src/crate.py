"""A crate blockout. cad.build runs this with build123d and reads `result`. Millimetres."""
from build123d import Box, BuildPart, Locations, Mode, chamfer

SIDE, INSET, PANEL, EDGE = 800.0, 20.0, 640.0, 20.0     # change these, rebuild, compare with the parent

with BuildPart() as crate:
    Box(SIDE, SIDE, SIDE)                                # centred on the origin
    chamfer(crate.edges(), EDGE)
    reach = SIDE / 2 - INSET / 2                         # centre of a panel cut, 10 mm under each face
    for sign in (-1, 1):
        with Locations((0, 0, sign * reach)):
            Box(PANEL, PANEL, INSET, mode=Mode.SUBTRACT)
        with Locations((sign * reach, 0, 0)):
            Box(INSET, PANEL, PANEL, mode=Mode.SUBTRACT)
        with Locations((0, sign * reach, 0)):
            Box(PANEL, INSET, PANEL, mode=Mode.SUBTRACT)

result = crate.part
