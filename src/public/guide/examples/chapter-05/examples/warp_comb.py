#!/usr/bin/env python
"""Extract and warp computational planes (Section 5.3)."""
import os
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkStructuredGridGeometryFilter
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

# Extract three computational planes.
plane = vtkStructuredGridGeometryFilter(extent=(10, 10, 1, 100, 1, 100))
block >> plane

plane2 = vtkStructuredGridGeometryFilter(extent=(30, 30, 1, 100, 1, 100))
block >> plane2

plane3 = vtkStructuredGridGeometryFilter(extent=(45, 45, 1, 100, 1, 100))
block >> plane3

# Append and warp.
append_f = vtkAppendPolyData()
plane >> append_f
plane2 >> append_f
plane3 >> append_f

warp = vtkWarpScalar(use_normal=True, normal=(1.0, 0.0, 0.0), scale_factor=2.5)
append_f >> warp

normals = vtkPolyDataNormals(feature_angle=60)
warp >> normals

plane_mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
normals >> plane_mapper

plane_actor = vtkActor(mapper=plane_mapper)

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

cam1 = ren.active_camera
cam1.clipping_range = (3.95297, 50)
cam1.focal_point = (8.88908, 0.595038, 29.3342)
cam1.position = (-12.3332, 31.7479, 41.2387)
cam1.view_up = (0.060772, -0.319905, 0.945498)

iren.Initialize()
ren_win.Render()
iren.Start()
