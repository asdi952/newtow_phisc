
from dataclasses import dataclass, field
from html import entities
from turtle import pos, position
from typing import TypeVar

from build import TypoWarning
from matplotlib import contour
import pygame
import math

from torch import INSERT_FOLD_PREPACK_OPS
from tqdm import tnrange

from app import App
from camera import Camera
from primitives import Mat3, Rect, Transform2D, Vec2
from rigidbody import  polygon_properties


    

@dataclass
class Mesh:
    points:list[Vec2]
    def get_outrect(self) -> Rect: 
        return Rect.from_outbound(self.points)    
        
    def get_points(self):
        return self.points
    
    def center(self, point: Vec2 = Vec2.Zero()):
        center = self.get_outrect().center()
        offset = point - center
        self.points = [p + offset for p in self.points]
        return self

    def centermass(self):
        cmass = sum(self.points)
        cmass /= len(self.points)
        return cmass
        
    def project_to_axis(self,axis:Vec2):
        min = axis.dot(self.points[0])
        max = min

        for point in self.points[1:]:
            proj = axis.dot(point)
            if proj < min:
                min = proj
            elif proj > max:
                max = proj

        return min, max 



@dataclass
class MeshRender:
    mesh:Mesh

    def render(self, surf:pygame.surface,  points:list[Vec2]):
        raise NotImplementedError()
        
    
@dataclass
class LineStrip(MeshRender):
    def render(self, surf, points:list[Vec2]):
        if len(points) > 1:
            color = (255, 0, 0)
            pygame.draw.lines(surf, color, False, [(round(p.x), round(p.y)) for p in points], 3)


        color = (0,255,0)
        for point in points:
            pygame.draw.circle(surf, color, point.as_tuple(), 4)
    

@dataclass 
class Polygon(MeshRender):
    def render(self, surf, points:list[Vec2]):
        color = (255, 0, 0)
        pygame.draw.polygon(surf, color, [(round(p.x), round(p.y)) for p in points])


class WorldQuadDivisor:
    pass


class EntityComponent:
    entity:'Entity'
    enable:bool = True



class Collider(EntityComponent):
    points:list[Vec2]
    
    def get_points(self):
        pass

@dataclass
class RigidbodyData:
    velocity:Vec2
    acceleration:Vec2

    angvelocity:float
    angacceleration:float

@dataclass
class Rigidbody(EntityComponent):
    density: float
    def setup(self, entity:'Entity'):
        self.entity= entity

        self.area, self.centermass, self.mass, self.angmass, isconvex = polygon_properties(self.mesh.points, self.density)
        self.isconvex = isconvex

        # self.position:Vec2 = Vec2.Zero()
        self.velocity:Vec2 = Vec2.Zero()
        self.acceleration:Vec2 = Vec2.Zero()
    
        # self.angposition:float = 0
        self.angvelocity:float = 0
        self.angacceleration:float = 0

    
    
    def add_gravity(self):
        val = Vec2(0, -9.8)
        self.acceleration += val
        return self

    def update(self):
        pass

@dataclass
class MeshRenderComp(EntityComponent):

    def __post_init__(self):
        # self.transform_mat:Mat3 = Mat3.Identity()
        self.refresh = True

    def update(self):
        # if self.refresh == True:
            # self.transform_mat = self.transform.get_matrix()
            # self.refresh = False
            pass

        
    def refresh(self):
        self.refresh = True

def check_collisions():
    pass

class PhysicSimulatorCaller():
    def __init__(self):
        pass
    
    def update(self, app:App, rbodies: list[Rigidbody]):
        dtime = app.rsc.ftime.dtime

        for rbody in rbodies:
            if not rbody.enable:
                continue

            rbody.update()
        
            rbody.entity.transform.position += rbody.velocity * dtime
            rbody.velocity += rbody.acceleration * dtime

            rbody.entity.transform.rotation += rbody.angvelocity * dtime
            rbody.angvelocity += rbody.angacceleration * dtime

            # rbody.entity.transform_mat = (
            #     Mat3.Translation(rbody.position) *
            #     Mat3.Rotation(rbody.angposition) *
            #     Mat3.Translation(-rbody.centermass)
            # )
        
        rbody.entity.refresh()
        rbody.entity.update()

        rigicols = PhysicSimulatorCaller.check_outter_collision(rbodies)
        if len(rigicols) > 0:
            print(rigicols)

    def check_outter_collision(rbodies:list[Rigidbody]):
        intersect_rigis = []

        for i in range(len(rbodies)):
            rigi0 = rbodies[i]

            if not rigi0.enable:
                continue

            orect0 = rigi0.entity.meshr.mesh.get_outrect().transform_mat3(
                rigi0.entity.transform_mat
            )

            for j in range(i + 1, len(rbodies)):
                rigi1 = rbodies[j]

                if not rigi1.enable:
                    continue

                orect1 = rigi1.entity.meshr.mesh.get_outrect().transform_mat3(
                    rigi1.entity.transform_mat
                )

                if orect0.is_intersecting(orect1):
                    intersect_rigis.append((orect0, orect1))

        return intersect_rigis

        
    
    # def sat_collision(mesh0:Mesh, mesh1:Mesh):
    #     def overlap(p0min)

    #     axis0 = [(p1-p0).perpendicular() for p0,p1 in zip(mesh0.points[:-1], mesh0.points[1:])]
    #     axis1 = [(p1-p0).perpendicular() for p0,p1 in zip(mesh1.points[:-1], mesh1.points[1:])]

    #     min_axis_value = 9999999999999
    #     min_axis = None
        
    #     for a in axis0:
    #         proj0_min, proj0_max = mesh0.project_to_axis(a)
    #         proj1_min, proj1_max = mesh1.project_to_axis(a)

            
    #         iscol, min = proj0.overlap(proj1)
            
    #         if iscol == False:
    #             return None

    #         if min < min_axis_value:
    #             min_axis_value = min 
    #             min_axis = a

    #     return min,  

class RenderCaller:
    def update(self, app:App, cam:Camera, surf:pygame.Surface,  mrcomps:list[MeshRenderComp]):
        
        view_mat = cam.get_view_transform(Vec2(*surf.get_size())).get_matrix()
        cam_orect = cam.get_viewrect()
        
        render_ents = []
        for mrcomp in mrcomps:
            if not mrcomp.enable:
                continue
            if len(mrcomp.meshr.mesh.points) == 0:
                continue

            mrcomp.update()
            mrcomp.entity.update()
            
            orect = mrcomp.entity.mesh.get_outrect()

            ent_mat = mrcomp.entity.transform_mat
            ent_rect = orect.transform_mat3(ent_mat)
    
            if not cam_orect.is_intersecting(ent_rect):
                continue
            
            fmat = view_mat * ent_mat
            fpoints = [ fmat * p for p in mrcomp.meshr.mesh.points]
            
            mrcomp.meshr.render(surf, fpoints)
    
            render_ents.append(mrcomp.entity)
    
        return render_ents


T = TypeVar("T", bound=EntityComponent)

@dataclass
class Entity:
    "obj that interact with the world"
    # meshr:MeshRender
    transform:Transform2D
    meshr:MeshRender


    def __post_init__(self):
        self.isrefresh = False
        self.enable = True
        self.components: dict[type[EntityComponent], EntityComponent] = {}
        self.transform_mat:Mat3 = Mat3.Identity()

    def refresh(self):
        self.isrefresh = False

    def update(self):
        if self.isrefresh == False:
            self.isrefresh = True
            self.transform_mat = self.transform.get_matrix()

    def add_comp(self, ocomp: EntityComponent):
        ctype = type(ocomp)
        if ctype in self.components:
            raise ValueError(f"this ent already has this component {ctype.__name__}")
        ocomp.entity = self
        self.components[ctype] = ocomp
        return self

    def get_comp(self, comp_type: type[T]) -> T | None:
        comp = self.components.get(comp_type)
        return comp if isinstance(comp, comp_type) else None

def create_render_entity(transform:Transform2D, meshr:MeshRender)->'Entity':
        return Entity(transform).add_comp(MeshRenderComp(transform, meshr))

    
@dataclass
class EntityManager:
    phsim = PhysicSimulatorCaller()
    render = RenderCaller()
    def __post_init__(self):
        self.enttypes:dict[type[EntityComponent], list[EntityComponent]] = dict()

    def add_entity(self, ent:Entity):
        for typ, comp in ent.components.items():
            comps = self.enttypes.get(typ)
            if comps is None:
                comps = []
                self.enttypes[typ] = comps
            
            comps.append(comp)

    def update(self, app:App, cam:Camera, surf:pygame.Surface):
        rbodies:list[Rigidbody] = self.enttypes.get(Rigidbody)
        if rbodies :
            rbodies = [b for b in rbodies if b.entity.enable == True]
            self.phsim.update(app, rbodies)

        mrcomps:list[MeshRenderComp] = self.enttypes.get(MeshRenderComp)
        if mrcomps:
            mrcomps = [r for r in mrcomps if r.entity.enable == True]
            self.render.update(app, cam, surf, mrcomps)


@dataclass
class World:
    entman:EntityManager
    cam:Camera

    def __post_init__(self):
        self.entities:list[Entity] = []


    def add_entity(self, ent:Entity):
        self.entman.add_entity(ent)
        self.entities.append(ent)

    



