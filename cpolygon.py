


from numpy import poly
import pygame
from sympy import true

from app import App
from primitives import Transform2D, Vec2
from entity import Camera, Entity, EntityManager, LineStrip, Mesh, MeshRenderComp, Polygon, Rigidbody, World, create_render_entity


class Tool:
    def start():
        pass
        
    def end():
        pass

    def cancel():
        pass

    def run():
        pass
    
class Tool_CreateCPolygon(Tool):
    name = "polygon"
    def __init__(self, world: World):
        self.e_lstrip = create_render_entity(Transform2D.Identity(), LineStrip(Mesh([]))) 
        self.e_lstrip.enable = False
        self.mrcomp = self.e_lstrip.get_comp(MeshRenderComp)
        assert(self.mrcomp is not None)

        self._world = world
        self.running = False
        world.add_entity(self.e_lstrip)
        pass

    def start(self):
        self.mrcomp.meshr.mesh = Mesh([])
        self.e_lstrip.enable = True
        self.running = True

    def end(self):
        mesh = self.mrcomp.meshr.mesh
        if len(mesh.points) >= 3:      # a polygon needs at least 3 points
            poly = Polygon(mesh)
            rigi = Rigidbody(mesh, 1.0).add_gravity()
            if rigi.isconvex:
                ent = create_render_entity(Transform2D(mesh.centermass(), 0 , Vec2.One()), poly).add_comp(rigi)
                self._world.add_entity(ent)

        self.cancel()

    def cancel(self):
        self.e_lstrip.enable = False
        self.mrcomp.meshr.mesh = Mesh([])
        self.running = False

    def run(self, app: App, cam: Camera):
        if not self.running:
            return
        m = app.inputs.mouse
        if m.buttons.just_pressed(1):
            self.mrcomp.meshr.mesh.points.append(cam.surf_to_view(app.window.size, m.pos))
        if app.inputs.keyboard.just_pressed(pygame.K_RETURN):
            self.end()
            self.start()      

class ToolManager:
    def __init__(self):
        self.tools: dict[int, Tool] = {}     # key -> tool
        self.current: Tool | None = None

    def register(self, key: int, tool: Tool):
        self.tools[key] = tool

    def select(self, tool: Tool | None):
        if tool is self.current:
            return
        if self.current:
            self.current.cancel()            # unfinished work is dropped when switching
        self.current = tool
        if tool:
            tool.start()

    def select_tool_key(self, key:int):
        tool = self.tools.get(key)
        if not tool:
            return

        self.select(tool)
        
    def run(self, app: App, cam: Camera):
        kb = app.inputs.keyboard
        for key, tool in self.tools.items():
            if kb.just_pressed(key):
                self.select(tool)
        if self.current:
            self.current.run(app, cam)

    
