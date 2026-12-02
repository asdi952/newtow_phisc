
from dataclasses import InitVar, dataclass
import math

from attr import field
from primitives import Vec2, is_convex




def polygon_properties(points: list[Vec2], density: float):
    if len(points) < 3:
        raise ValueError("A polygon needs at least 3 points")

    area = 0.0
    cmass = Vec2.Zero()
    angmass0 = 0.0

    lpoint = points[-1]
    isconvex = is_convex(points)

    for point in points:
        shoelace = lpoint.x * point.y - point.x * lpoint.y


        area += shoelace
        cmass += Vec2(
            (lpoint.x + point.x) * shoelace,
            (lpoint.y + point.y) * shoelace,
        )
        angmass0 += shoelace * (
            lpoint.x**2 + lpoint.x * point.x + point.x**2
            + lpoint.y**2 + lpoint.y * point.y + point.y**2
        )
        lpoint = point

    area /= 2
    if abs(area) < 1e-12:
        raise ValueError("Degenerate polygon (zero area)")

    cmass = cmass * (1 / (6 * area))
    angmass0 *= density / 12
    if area < 0:                          # clockwise winding: flip to positive
        area = -area
        angmass0 = -angmass0
        
    mass = area * density
    angmass = angmass0 - mass * (cmass.x**2 + cmass.y**2)

    return area, cmass, mass, angmass, isconvex

    

# class Rigidbody(EntityComponent):
#     def __init__(self, points: list[Vec2], density: float):
#         self.density = density
#         self.area, self.centermass, self.mass, self.angmass = polygon_properties(points, density)

#         self.velocity = Vec2(0, 0)
#         self.acceleration = Vec2(0, 0)
#         self.angvelocity = 0.0
#         self.angacceleration = 0.0

#         r = self
#         print(r.area)
#         print(r.mass)
#         print(r.angmass)
#         print(r.centermass)
    
