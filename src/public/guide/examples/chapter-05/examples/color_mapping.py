#!/usr/bin/env python
"""Custom lookup table for color mapping (Figure 5-1)."""
import os
import numpy as np
from vtkmodules.vtkCommonCore import vtkLookupTable, vtkUnsignedCharArray
from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
)
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Create a sampled quadric to provide scalar data.
quadric = vtkQuadric(coefficients=(0.5, 1, 0.2, 0, 0.1, 0, 0, 0.2, 0, 0))

sample = vtkSampleFunction(sample_dimensions=(30, 30, 30), implicit_function=quadric)

contours = vtkContourFilter()
sample >> contours
contours.GenerateValues(5, 0.0, 1.2)

# Build a custom lookup table.
# Repeat four opaque RGBA colors across the 64 entries.
palette = np.array([
    [255, 0, 0, 255], [0, 255, 0, 255], [0, 0, 255, 255], [0, 0, 0, 255],
], dtype=np.uint8)
lut = vtkLookupTable(table=vtkUnsignedCharArray(np.tile(palette, (16, 1))))

plane_mapper = vtkPolyDataMapper(lookup_table=lut, scalar_range=(0.197813, 0.710419))
contours >> plane_mapper

plane_actor = vtkActor(mapper=plane_mapper)

# Rendering.
ren = vtkRenderer(background=(1, 1, 1))
ren_win = vtkRenderWindow()
ren_win.AddRenderer(ren)
iren = vtkRenderWindowInteractor(render_window=ren_win)

ren.AddActor(plane_actor)

iren.Initialize()
ren_win.Render()
iren.Start()
