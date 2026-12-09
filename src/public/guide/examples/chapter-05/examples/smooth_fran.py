#!/usr/bin/env python
"""Decimation followed by smoothing (Figure 5-12)."""
import os
from vtkmodules.vtkFiltersCore import (
    vtkDecimatePro,
    vtkPolyDataNormals,
    vtkSmoothPolyDataFilter,
)
from vtkmodules.vtkIOLegacy import vtkPolyDataReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkCamera,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Read the Cyberware data.
fran = vtkPolyDataReader(file_name=os.path.join(data_dir, "fran_cut.vtk"))

# Decimate then smooth.
deci = vtkDecimatePro(target_reduction=0.9, preserve_topology=True)
fran >> deci

smoother = vtkSmoothPolyDataFilter(number_of_iterations=50)
deci >> smoother

normals = vtkPolyDataNormals(flip_normals=True)
smoother >> normals

fran_mapper = vtkPolyDataMapper()
normals >> fran_mapper

fran_actor = vtkActor(mapper=fran_mapper, property=vtkProperty(color=(1.0, 0.49, 0.25)))

cam1 = vtkCamera(
    clipping_range=(0.0475572, 2.37786),
    focal_point=(0.052665, -0.129454, -0.0573973),
    position=(0.327637, -0.116299, -0.256418),
    view_up=(-0.0225386, 0.999137, 0.034901),
)

# Rendering.
ren = vtkRenderer(active_camera=cam1, background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(fran_actor)

iren.Initialize()
ren_win.Render()
iren.Start()
