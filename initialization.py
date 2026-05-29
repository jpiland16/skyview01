from math import pi, cos, sin
from constants import SV_MERIDIAN_COUNT, SV_PARALLEL_COUNT
from geometry import Vector
from sky_objects import SkyMeridian, SkyParallel

def createMeridians():

    objects: list[SkyMeridian] = []

    radSep = pi / SV_MERIDIAN_COUNT

    for i in range(SV_MERIDIAN_COUNT):
        angle = radSep * i
        normal = Vector(cos(angle), 0, sin(angle))
        objects.append(SkyMeridian(normal))

    return objects

def createParallels():

    objects: list[SkyParallel] = []

    radSep = pi / (SV_PARALLEL_COUNT + 1)

    for i in range(1, SV_PARALLEL_COUNT + 1):
        angle = radSep * i - pi / 2
        objects.append(SkyParallel(angle))

    return objects