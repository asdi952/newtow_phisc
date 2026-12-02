import math
from turtle import isdown, position

from attr import dataclass
import pygame

from app import App, Window
from camera import move_camera, zoom_camera
from cpolygon import Tool_CreateCPolygon, ToolManager
from input import Keyboard, Mouse, Time
from primitives import Rect, Transform2D, Vec2
from entity import  Camera, Entity, EntityManager, Mesh, MeshRender, MeshRenderComp, Polygon, Rigidbody, World, create_render_entity

import debug_print


win = Window(Vec2(800,600))
app = App(win)


font = pygame.font.SysFont("arial", 16)   # create it once, outside the loop

entman = EntityManager()

csize = Vec2.from_asph_ratio(win.get_size_aspect_ration(), 100)
cam = Camera(Vec2.Zero(), csize)
print(f"cam size {cam.eff_viewsize}")
world = World(entman, cam)

# ent0 = Entity(Transform2D.Identity(), Polygon(Mesh(Rect(Vec2(-5, -5), Vec2(10, 10)).getvertices()))))

ent0 = create_render_entity(Transform2D.Identity(), Polygon(Mesh(Rect(Vec2(-5, -5), Vec2(10, 10)).getvertices())))
world.add_entity(ent0)

mesh1 = Mesh([Vec2(0, -20), Vec2(-5, -5), Vec2(5, -5)]).center()
ent1 = create_render_entity(Transform2D(Vec2(25, -0/2), 0, Vec2(1,1)), Polygon(mesh1)).add_comp(Rigidbody(mesh1, 1).add_gravity())
world.add_entity(ent1)

platform_mesh = Mesh(Rect(Vec2(-50+500, -5), Vec2(80, 10)).getvertices())
platform = create_render_entity(Transform2D(Vec2(0, -30), 0 , Vec2(1,1)), Polygon(platform_mesh)).add_comp(Rigidbody(platform_mesh, 1))
world.add_entity(platform)



tools = ToolManager()
tools.register(pygame.K_1, Tool_CreateCPolygon(world))
tools.register(pygame.K_0, None)

# tools.select_tool_key(pygame.K_1)


ang = 0
avel = 180
def process(app:App):
    global ang
    global avel

    a = math.radians(avel) * app.rsc.ftime.dtime
    ang += a
    ent0.transform.position = Vec2(math.cos(ang), math.sin(ang)) * 10
    
    if app.inputs.keyboard.just_pressed(pygame.K_SPACE):
        cam.position = Vec2.Zero() 
    
    move_camera(app, cam, win, 2)
    zoom_camera(cam, app)
    
    tools.run(app, cam)




while app.running:
    app.process_begin_frame()

    if (app.inputs.others.get(pygame.QUIT) or 
        app.inputs.keyboard.isdown(pygame.K_ESCAPE)):
        app.running = False
    

    process(app)

    bgcolor = (160, 171, 232)
    win.screen.fill(bgcolor)

    entman.update(app, cam, win.screen)
    # robjs = render(win.screen, world)

    # text = font.render(f"rendered objs: {len(robjs)}", True, (100,100,100))   # (text, antialias, color)
    # win.screen.blit(text, (20, 20))

    pygame.display.flip()

pygame.quit()