#!/usr/bin/env python
"""Subsample a structured grid (Section 5.3)."""
import os
from vtkmodules.vtkFiltersExtraction import vtkExtractGrid
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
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

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read PLOT3D combustor data.
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name=os.path.join(data_dir, "combxyz.bin"),
    q_file_name=os.path.join(data_dir, "combq.bin"),
    scalar_function_number=100,
    vector_function_number=202,
)
block = pl3d().GetBlock(0)

# Subsample the grid.
extract = vtkExtractGrid(
    voi=(30, 30, -1000, 1000, -1000, 1000), sample_rate=(1, 2, 3), include_boundary=True,
)
block >> extract

mapper = vtkDataSetMapper(scalar_range=(0.18, 0.7))
extract >> mapper

actor = vtkActor(mapper=mapper)

# Outline.
from vtkmodules.vtkFiltersCore import vtkStructuredGridOutlineFilter

outline = vtkStructuredGridOutlineFilter()
block >> outline
outline_mapper = vtkPolyDataMapper()
outline >> outline_mapper
outline_actor = vtkActor(mapper=outline_mapper, property=vtkProperty(color=(0, 0, 0)))

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(1200, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(outline_actor)
ren.AddActor(actor)

cam1 = ren.active_camera
cam1.clipping_range = (2.64586, 47.905)
cam1.focal_point = (8.931, 0.358127, 31.3526)
cam1.position = (29.7111, -0.688615, 37.1495)
cam1.view_up = (-0.268328, 0.00801595, 0.963294)

iren.Initialize()
ren_win.Render()
iren.Start()
