#!/usr/bin/env python
"""Color an isosurface with another scalar (Figure 5-8)."""
import os
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkPolyDataNormals
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
)
from vtkmodules.vtkRenderingLOD import vtkLODActor
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read PLOT3D data; add function 153 (VelocityMagnitude).
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name=os.path.join(data_dir, "combxyz.bin"),
    q_file_name=os.path.join(data_dir, "combq.bin"),
    scalar_function_number=100,
    vector_function_number=202,
)
pl3d.AddFunction(153)
block = pl3d().GetBlock(0)

# Generate an isosurface colored by VelocityMagnitude.
iso = vtkContourFilter(contour_values=[0.24])
block >> iso

normals = vtkPolyDataNormals(feature_angle=45)
iso >> normals

iso_mapper = vtkPolyDataMapper(
    scalar_visibility=True, scalar_range=(0, 1500), scalar_mode="UsePointFieldData",
)
normals >> iso_mapper
iso_mapper.ColorByArrayComponent("VelocityMagnitude", 0)

iso_actor = vtkLODActor(mapper=iso_mapper, number_of_cloud_points=1000)

# Outline.
from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter

outline = vtkStructuredGridOutlineFilter()
block >> outline
outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper
outline_actor = vtkActor(mapper=outline_mapper)

# Rendering.
ren = vtkRenderer(background=(0.1, 0.2, 0.4))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(outline_actor)
ren.AddActor(iso_actor)

cam1 = ren.active_camera
cam1.clipping_range = (3.95297, 50)
cam1.focal_point = (9.71821, 0.458166, 29.3999)
cam1.position = (2.7439, -37.3196, 38.7167)
cam1.view_up = (-0.16123, 0.264271, 0.950876)

iren.Initialize()
ren_win.Render()
iren.Start()
