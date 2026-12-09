#!/usr/bin/env python3
"""Transform a lat-long grid through a cartographic projection.

Creates a regular grid in latitude-longitude space, applies the
Mollweide projection using vtkGeoTransform, and visualizes the
projected grid.

Requires VTK built with GeovisCore support (libproj).
"""

import math

from vtkmodules.vtkCommonCore import vtkDoubleArray, vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkGeovisCore import vtkGeoProjection, vtkGeoTransform
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401


def create_graticule(lat_step=10, lon_step=10, samples_per_line=100):
    """Create a polydata graticule (grid of lat/long lines) in radians."""
    points = vtkPoints()
    lines = vtkCellArray()

    # Lines of constant latitude (avoid exact poles for projection stability)
    for lat in range(-90, 91, lat_step):
        lat_clamped = max(-89.9, min(89.9, lat))
        lat_rad = math.radians(lat_clamped)
        line_ids = []
        for i in range(samples_per_line + 1):
            lon_rad = math.radians(-180 + i * 360.0 / samples_per_line)
            pid = points.InsertNextPoint(lon_rad, lat_rad, 0.0)
            line_ids.append(pid)
        lines.InsertNextCell(len(line_ids), line_ids)

    # Lines of constant longitude (avoid exact poles for projection stability)
    for lon in range(-180, 181, lon_step):
        lon_rad = math.radians(lon)
        line_ids = []
        for i in range(samples_per_line + 1):
            lat_deg = -89.9 + i * 179.8 / samples_per_line
            lat_rad = math.radians(lat_deg)
            pid = points.InsertNextPoint(lon_rad, lat_rad, 0.0)
            line_ids.append(pid)
        lines.InsertNextCell(len(line_ids), line_ids)

    poly = vtkPolyData(points=points, lines=lines)
    return poly


# Create graticule in lat-long (radian) coordinates
graticule = create_graticule(lat_step=15, lon_step=15)

# Set up source projection (lat-long in radians)
source_proj = vtkGeoProjection(proj4_string="+proj=latlong")

# Set up destination projection (Mollweide)
dest_proj = vtkGeoProjection(proj4_string="+proj=moll +R=1")

# Create the transform
transform = vtkGeoTransform(source_projection=source_proj, destination_projection=dest_proj)

# Apply the transform to the graticule
transform_filter = vtkTransformFilter(transform=transform)
graticule >> transform_filter

# Create visualization pipeline
mapper = vtkPolyDataMapper()
transform_filter >> mapper

actor = vtkActor(mapper=mapper, property=vtkProperty(color=(0.2, 0.4, 0.8), line_width=1.5))

renderer = vtkRenderer(background=(1.0, 1.0, 1.0))
renderer.AddActor(actor)
renderer.ResetCamera()

render_window = vtkRenderWindow(
    size=(1000, 600), window_name="Mollweide Projection - vtkGeoTransform",
)
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
interactor.Start()
