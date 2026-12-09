#!/usr/bin/env python
"""Extract cells using implicit function (Figure 5-9)."""
from vtkmodules.vtkCommonDataModel import vtkQuadric, vtkSphere
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersExtraction import vtkExtractGeometry
from vtkmodules.vtkFiltersGeneral import vtkShrinkFilter
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create an implicit quadric and sample it.
quadric = vtkQuadric(coefficients=(0.5, 1, 0.2, 0, 0.1, 0, 0, 0.2, 0, 0))

sample = vtkSampleFunction(
    sample_dimensions=(50, 50, 50),
    implicit_function=quadric,
    compute_normals=False,
)

# Two ellipsoids combined as a boolean union.
trans = vtkTransform()
trans.Scale(1, 0.5, 0.333)
sphere = vtkSphere(radius=0.25, transform=trans)

trans2 = vtkTransform()
trans2.Scale(0.25, 0.5, 1.0)
sphere2 = vtkSphere(radius=0.25, transform=trans2)

from vtkmodules.vtkCommonDataModel import vtkImplicitBoolean

union = vtkImplicitBoolean(operation_type="Union")
union.AddFunction(sphere)
union.AddFunction(sphere2)

# Extract cells inside the implicit function and shrink them.
extract = vtkExtractGeometry(implicit_function=union)
sample >> extract

shrink = vtkShrinkFilter(shrink_factor=0.5)
extract >> shrink

data_mapper = vtkDataSetMapper()
shrink >> data_mapper

data_actor = vtkActor(mapper=data_mapper)

# Outline for context.
outline = vtkOutlineFilter()
sample >> outline

outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper

outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(outline_actor)
ren.AddActor(data_actor)
ren.ResetCamera()
ren.active_camera.Zoom(1.5)

iren.Initialize()
ren_win.Render()
iren.Start()
