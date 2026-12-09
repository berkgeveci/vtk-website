"""Extract and color connected regions of a dataset."""
import sys

from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter, vtkThreshold
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)

import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkInteractionStyle  # noqa: F401

# Create a 3D scalar field and threshold to get disconnected pieces.
quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(50, 50, 50),
    implicit_function=quadric,
    compute_normals=False,
)

# Threshold to create multiple disconnected regions.
thresh = vtkThreshold(
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.8,
    upper_threshold=1.5,
)
sample >> thresh

# Extract all connected regions and color by region ID.
conn = vtkConnectivityFilter(extraction_mode="AllRegions", color_regions=True)
thresh >> conn

surface = vtkGeometryFilter()
conn >> surface

regions = surface.update().output.point_data["RegionId"]
mapper = vtkPolyDataMapper(scalar_mode="UsePointFieldData", scalar_range=regions.range)
surface >> mapper
mapper.SelectColorArray("RegionId")

actor = vtkActor(mapper=mapper)

renderer = vtkRenderer(background=(0.2, 0.3, 0.4))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(500, 400))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
if "--non-interactive" not in sys.argv:
    interactor.Start()
