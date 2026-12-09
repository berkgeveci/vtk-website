#!/usr/bin/env python3
#
# This example demonstrates the use of vtkAssembly. In an assembly,
# the motion of one actor affects the position of other actors.
#

from vtkmodules.vtkFiltersSources import (
    vtkConeSource,
    vtkCubeSource,
    vtkCylinderSource,
    vtkSphereSource,
)
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkAssembly,
    vtkCamera,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

# Ensure an OpenGL rendering backend is loaded
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create four parts: a top level assembly (in this case, a vtkCylinder)
# and three primitives (using vtkSphereSource, vtkCubeSource, and
# vtkConeSource). Set up mappers and actors for each part of the
# assembly to carry information about material properties and
# associated geometry.
sphere = vtkSphereSource()
sphere_mapper = vtkPolyDataMapper()
sphere >> sphere_mapper
sphere_actor = vtkActor(
    mapper=sphere_mapper, origin=(2, 1, 3), position=(2.25, 0, 0),
    property=vtkProperty(color=(1, 0, 1)),
)
sphere_actor.RotateY(6)

cube = vtkCubeSource()
cube_mapper = vtkPolyDataMapper()
cube >> cube_mapper
cube_actor = vtkActor(
    mapper=cube_mapper, position=(0.0, 0.25, 0), property=vtkProperty(color=(0, 0, 1)),
)

cone = vtkConeSource()
cone_mapper = vtkPolyDataMapper()
cone >> cone_mapper
cone_actor = vtkActor(
    mapper=cone_mapper, position=(0, 0, 0.25), property=vtkProperty(color=(0, 1, 0)),
)

# Top part of the assembly
cylinder = vtkCylinderSource()
cylinder_mapper = vtkPolyDataMapper(resolve_coincident_topology="PolygonOffset")
cylinder >> cylinder_mapper
cylinder_actor = vtkActor(mapper=cylinder_mapper, property=vtkProperty(color=(1, 0, 0)))

# Create the assembly and add the 4 parts to it. Also set the origin,
# position and orientation in space.
assembly = vtkAssembly(origin=(5, 10, 15))
assembly.AddPart(cylinder_actor)
assembly.AddPart(sphere_actor)
assembly.AddPart(cube_actor)
assembly.AddPart(cone_actor)
assembly.AddPosition(5, 0, 0)
assembly.RotateX(15)

# Set up the camera to get a particular view of the scene
camera = vtkCamera(
    clipping_range=(21.9464, 30.0179),
    focal_point=(3.49221, 2.28844, -0.970866),
    position=(3.49221, 2.28844, 24.5216),
    view_angle=30,
    view_up=(0, 1, 0),
)

# Create the Renderer, RenderWindow, and RenderWindowInteractor
renderer = vtkRenderer(active_camera=camera, background=(0.1, 0.2, 0.4))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

# Add the actors to the renderer.
renderer.AddActor(assembly)
renderer.AddActor(cone_actor)

render_window.Render()
interactor.Start()
