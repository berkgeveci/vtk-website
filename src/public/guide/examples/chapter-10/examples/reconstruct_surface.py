#!/usr/bin/env python3
"""Surface reconstruction from an unorganized point cloud.

Reads cactus.3337.pts and uses vtkSurfaceReconstructionFilter
to build a surface, then contours and corrects normals for display.
"""

import os

from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkImagingHybrid import vtkSurfaceReconstructionFilter
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkReverseSense
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# Read points from file
points = vtkPoints()
with open(os.path.join(data_dir, "cactus.3337.pts")) as f:
    for line in f:
        tokens = line.split()
        if tokens and tokens[0] == "p":
            x, y, z = float(tokens[1]), float(tokens[2]), float(tokens[3])
            points.InsertNextPoint(x, y, z)

point_cloud = vtkPolyData(points=points)

# Construct the surface and create isosurface
surf = vtkSurfaceReconstructionFilter()
point_cloud >> surf

cf = vtkContourFilter(contour_values=[0.0])
surf >> cf

# Reverse normals (they may point inward)
reverse = vtkReverseSense(reverse_cells=True, reverse_normals=True)
cf >> reverse

mapper = vtkPolyDataMapper(scalar_visibility=False)
reverse >> mapper

surface_actor = vtkActor(
    mapper=mapper,
    property=vtkProperty(
        diffuse_color=(1.0, 0.39, 0.28), specular_color=(1, 1, 1), specular=0.4,
        specular_power=50,
    ),
)

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(surface_actor)
renderer.ResetCamera()

render_window.Render()
interactor.Start()
