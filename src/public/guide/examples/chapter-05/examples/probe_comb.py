#!/usr/bin/env python
"""Probing combustor data with planes (Figure 5-7)."""
import os
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkContourFilter, vtkProbeFilter
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkFiltersSources import vtkPlaneSource
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read PLOT3D combustor data.
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name=os.path.join(data_dir, "combxyz.bin"),
    q_file_name=os.path.join(data_dir, "combq.bin"),
    scalar_function_number=100,
    vector_function_number=202,
)
block = pl3d().GetBlock(0)

# Create three probe planes.
plane = vtkPlaneSource(resolution=(50, 50))

def make_probe_plane(translate, plane_src):
    trans = vtkTransform()
    trans.Translate(*translate)
    trans.Scale(5, 5, 5)
    trans.RotateY(90)
    tpd = vtkTransformFilter(transform=trans)
    plane_src >> tpd
    out = vtkOutlineFilter()
    tpd >> out
    m = vtkPolyDataMapper()
    out >> m
    a = vtkActor(mapper=m, property=vtkProperty(color=(0, 0, 0)))
    return tpd, a

tpd1, tpd1_actor = make_probe_plane((3.7, 0.0, 28.37), plane)
tpd2, tpd2_actor = make_probe_plane((9.2, 0.0, 31.20), plane)
tpd3, tpd3_actor = make_probe_plane((13.27, 0.0, 33.30), plane)

# Append all three planes.
append_f = vtkAppendPolyData()
tpd1 >> append_f
tpd2 >> append_f
tpd3 >> append_f

# Probe the structured grid data.
probe = vtkProbeFilter(source_data=block)
append_f >> probe

# Contour the probed data.
contour = vtkContourFilter()
probe >> contour
contour.GenerateValues(50, block.scalar_range)

contour_mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
contour >> contour_mapper

plane_actor = vtkActor(mapper=contour_mapper)

# Outline.
from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter

outline = vtkStructuredGridOutlineFilter()
block >> outline
outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper
outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(outline_actor)
ren.AddActor(plane_actor)
ren.AddActor(tpd1_actor)
ren.AddActor(tpd2_actor)
ren.AddActor(tpd3_actor)

ren.ResetCamera()
cam1 = ren.active_camera
cam1.clipping_range = (3.95297, 50)
cam1.focal_point = (8.88908, 0.595038, 29.3342)
cam1.position = (-12.3332, 31.7479, 41.2387)
cam1.view_up = (0.060772, -0.319905, 0.945498)

iren.Initialize()
ren_win.Render()
iren.Start()
