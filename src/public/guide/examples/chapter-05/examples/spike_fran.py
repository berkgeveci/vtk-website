#!/usr/bin/env python
"""Glyphing surface normals with cones (Figure 5-3)."""
import os
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkGlyph3D, vtkMaskPoints
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkIOLegacy import vtkPolyDataReader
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

# Read the Cyberware data and generate normals.
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals

fran = vtkPolyDataReader(file_name=os.path.join(data_dir, "fran_cut.vtk"))

normals = vtkPolyDataNormals(flip_normals=True)
fran >> normals

fran_mapper = vtkPolyDataMapper()
normals >> fran_mapper

fran_actor = vtkActor(mapper=fran_mapper, property=vtkProperty(color=(1.0, 0.49, 0.25)))

# Subsample points for glyphing.
pt_mask = vtkMaskPoints(on_ratio=10, random_mode=True)
normals >> pt_mask

# Cone glyph, translated so its base is at the origin.
cone = vtkConeSource(resolution=6)

transform = vtkTransform()
transform.Translate(0.5, 0.0, 0.0)

transform_f = vtkTransformFilter(transform=transform)
cone >> transform_f

# Create glyphs oriented by surface normals.
glyph = vtkGlyph3D(
    source_connection=transform_f.output_port, vector_mode="UseNormal",
    scale_mode="ScaleByVector", scale_factor=0.004,
)
pt_mask >> glyph

spike_mapper = vtkPolyDataMapper()
glyph >> spike_mapper

spike_actor = vtkActor(mapper=spike_mapper, property=vtkProperty(color=(0.0, 0.79, 0.34)))

# Rendering.
ren = vtkRenderer(background=(0.1, 0.2, 0.4))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(fran_actor)
ren.AddActor(spike_actor)

ren.ResetCamera()
ren.active_camera.Zoom(1.4)
ren.active_camera.Azimuth(110)

iren.Initialize()
ren_win.Render()
iren.Start()
