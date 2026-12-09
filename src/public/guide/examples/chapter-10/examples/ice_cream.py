#!/usr/bin/env python3
"""Model an ice cream cone using boolean combinations of implicit functions.

Demonstrates vtkImplicitBoolean with intersection and difference operations
to combine a cone, planes, and spheres into an ice cream cone with a bite
taken out of it.
"""

from vtkmodules.vtkCommonDataModel import (
    vtkCone, vtkImplicitBoolean, vtkPlane, vtkSphere,
)
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create implicit function primitives
cone = vtkCone(angle=20)
vert_plane = vtkPlane(origin=(0.1, 0, 0), normal=(-1, 0, 0))
base_plane = vtkPlane(origin=(1.2, 0, 0), normal=(1, 0, 0))
ice_cream = vtkSphere(center=(1.333, 0, 0), radius=0.5)
bite = vtkSphere(center=(1.5, 0, 0.5), radius=0.25)

# Combine primitives to build ice-cream cone
the_cone = vtkImplicitBoolean(operation_type="Intersection")
the_cone.AddFunction(cone)
the_cone.AddFunction(vert_plane)
the_cone.AddFunction(base_plane)

# Take a bite out of the ice cream
the_cream = vtkImplicitBoolean(operation_type="Difference")
the_cream.AddFunction(ice_cream)
the_cream.AddFunction(bite)

# Sample and contour the cone
cone_sample = vtkSampleFunction(
    implicit_function=the_cone,
    model_bounds=(-1, 1.5, -1.25, 1.25, -1.25, 1.25),
    sample_dimensions=(60, 60, 60),
    compute_normals=False,
)

cone_surface = vtkContourFilter(contour_values=[0.0])
cone_sample >> cone_surface
cone_mapper = vtkPolyDataMapper(scalar_visibility=False)
cone_surface >> cone_mapper
cone_actor = vtkActor(mapper=cone_mapper, property=vtkProperty(color=(0.82, 0.41, 0.12)))

# Sample and contour the ice cream
cream_sample = vtkSampleFunction(
    implicit_function=the_cream,
    model_bounds=(0, 2.5, -1.25, 1.25, -1.25, 1.25),
    sample_dimensions=(60, 60, 60),
    compute_normals=False,
)

cream_surface = vtkContourFilter(contour_values=[0.0])
cream_sample >> cream_surface
cream_mapper = vtkPolyDataMapper(scalar_visibility=False)
cream_surface >> cream_mapper
cream_actor = vtkActor(mapper=cream_mapper, property=vtkProperty(color=(0.74, 0.99, 0.79)))

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(cone_actor)
renderer.AddActor(cream_actor)

renderer.ResetCamera()
renderer.active_camera.Roll(90)
renderer.active_camera.Dolly(1.5)
renderer.ResetCameraClippingRange()

render_window.Render()
interactor.Start()
