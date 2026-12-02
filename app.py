
import pygame

from input import Keyboard, Mouse, Time
from primitives import Vec2


class Window:
    def __init__(self, size:Vec2):
        self.size = size
        self.screen = pygame.display.set_mode(size.as_tuple(), pygame.SCALED, vsync=1)

        pygame.display.set_caption("Pygame Setup")

    def get_size_aspect_ration(self):
        return self.size.y/self.size.x


class Inputs:
    def __init__(self):
        self.keyboard = Keyboard()
        self.mouse = Mouse()
        self.others = dict()
        
    def process(self):
        k,m = self.keyboard, self.mouse

        k.begin_capture()
        m.begin_capture()
        
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                k.setkey(event.key, True)
            elif event.type == pygame.KEYUP:
                k.setkey(event.key, False)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                m.buttons.setkey(event.button, True)
            elif event.type == pygame.MOUSEBUTTONUP:
                m.buttons.setkey(event.button, False)
            elif event.type == pygame.MOUSEMOTION:
                m.capture(Vec2(event.pos[0], event.pos[1]))
            elif event.type == pygame.MOUSEWHEEL:
                m.scroll.addscroll(Vec2(event.x, event.y))
            else:
                self.others[event.type] = event
    
        k.end_capture()
        m.end_capture()
        
    
    
class Resources:
    def __init__(self):
        self.ftime = Time()
        self.clock = pygame.time.Clock()

class App:
    def __init__(self, window:Window):
        self.window = window
        self.running = True

        pygame.init()

        self.inputs = Inputs()
        self.rsc = Resources()
        
    def process_begin_frame(self):
        self.rsc.clock.tick(60)
        self.rsc.ftime.process()    
        
        self.inputs.process()