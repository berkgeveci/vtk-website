#!/usr/bin/env python
"""Generate texture coordinates on a Delaunay triangulation (Section 5.2)."""
import os
from vtkmodules.vtkFiltersCore import vtkDelaunay3D
from vtkmodules.vtkFiltersTexture import (
    vtkTextureMapToCylinder,
    vtkTransformTextureCoords,
)
from vtkmodules.vtkFiltersSources import vtkPointSource
from vtkmodules.vtkIOImage import vtkBMPReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
    vtkTexture,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

# Generate 25 random points and triangulate.
sphere = vtkPointSource(number_of_points=25)

delny = vtkDelaunay3D(tolerance=0.01)
sphere >> delny

# Generate texture coordinates.
tmapper = vtkTextureMapToCylinder(prevent_seam=True)
delny >> tmapper

# Scale texture coords for repeats.
xform = vtkTransformTextureCoords(scale=(4, 4, 1))
tmapper >> xform

mapper = vtkDataSetMapper()
xform >> mapper

# Load a texture map.
bmp_reader = vtkBMPReader(file_name=os.path.join(data_dir, "masonry.bmp"))

atext = vtkTexture(interpolate=True)
bmp_reader >> atext

triangulation = vtkActor(mapper=mapper, texture=atext)

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow(size=(800, 800))
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(triangulation)

iren.Initialize()
ren_win.Render()
iren.Start()
