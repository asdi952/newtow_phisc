
from dataclasses import dataclass, field
import math


import pygame

from app import App, Window
from primitives import Mat3, Rect, Transform2D, Vec2


@dataclass
class Camera():
    position:Vec2
    viewsize:Vec2

    zoom:float = field(default=1)

    @property
    def eff_viewsize(self) -> Vec2:
        """The world area visible at the current zoom."""
        return self.viewsize / self.zoom

    def get_viewrect(self) -> Rect:
        v = self.eff_viewsize
        return Rect(self.position - v / 2, v)

    def get_view_transform(self, surf_size: Vec2) -> Transform2D:
        k = surf_size / self.eff_viewsize
        k.y *= -1
        return Transform2D(surf_size / 2 - self.position * k, 0, k)

    def surf_to_view(self, surf_size: Vec2, point: Vec2) -> Vec2:
        scale = (self.eff_viewsize / surf_size)
        scale.y = -scale.y
        return self.position + (point - surf_size / 2) * scale
    
    def get_inverse_view_matrix(self, surf_size: Vec2) -> Mat3:
        scale = self.eff_viewsize / surf_size
        scale.y *= -1

        return (
            Mat3.Translation(self.position) *
            Mat3.Scale(scale) *
            Mat3.Translation(-surf_size / 2)
        )
    
    
def move_camera(app:App, cam: Camera, win:Window, speed: float = 1):
    """speed is in 'view widths per second', so the camera feels the same at any zoom."""
    kb = app.inputs.keyboard

    dx = kb.isdown(pygame.K_d) - kb.isdown(pygame.K_a)
    dy = kb.isdown(pygame.K_s) - kb.isdown(pygame.K_w)      # screen y points down, so W is negative

    if app.inputs.mouse.buttons.isdown(2):
        dir = app.inputs.mouse.dpos * (cam.eff_viewsize.x / win.size.x)
        dir.x = -dir.x
        cam.position += dir

    if dx == 0 and dy == 0:
        return

    length = math.hypot(dx, dy)               # normalize, so diagonals aren't faster
    direction = Vec2(dx / length, -dy / length)
    
    cam.position += direction * (speed * cam.eff_viewsize.x * app.rsc.ftime.dtime)


def zoom_camera(cam:Camera, app:App):
    m = app.inputs.mouse
    cam.zoom = max(0.05, cam.zoom * 1.1 ** app.inputs.mouse.scroll.dscroll.y)

