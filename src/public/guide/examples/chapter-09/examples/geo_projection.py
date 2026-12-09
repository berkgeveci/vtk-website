#!/usr/bin/env python3
"""Visualize several cartographic projections side by side.

Creates a graticule (grid of lat/long lines) and projects it through
multiple cartographic projections, displaying each in its own viewport
with a label. Demonstrates vtkGeoProjection, vtkGeoTransform, and
vtkTransformFilter.

Requires VTK built with GeovisCore support (libproj).
"""

import math

from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkGeovisCore import vtkGeoProjection, vtkGeoTransform
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkProperty,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkTextActor,
    vtkTextProperty,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkRenderingFreeType  # noqa: F401


def create_graticule(lat_step=15, lon_step=15, samples_per_line=80):
    """Create a polydata graticule (grid of lat/long lines) in radians."""
    points = vtkPoints()
    lines = vtkCellArray()

    for lat in range(-90, 91, lat_step):
        lat_rad = math.radians(max(-89.9, min(89.9, lat)))
        ids = []
        for i in range(samples_per_line + 1):
            lon_rad = math.radians(-180 + i * 360.0 / samples_per_line)
            ids.append(points.InsertNextPoint(lon_rad, lat_rad, 0.0))
        lines.InsertNextCell(len(ids), ids)

    for lon in range(-180, 181, lon_step):
        lon_rad = math.radians(lon)
        ids = []
        for i in range(samples_per_line + 1):
            lat_rad = math.radians(-89.9 + i * 179.8 / samples_per_line)
            ids.append(points.InsertNextPoint(lon_rad, lat_rad, 0.0))
        lines.InsertNextCell(len(ids), ids)

    poly = vtkPolyData(points=points, lines=lines)
    return poly


def create_projected_actor(graticule, proj_string):
    """Project a graticule and return an actor for the result."""
    source_proj = vtkGeoProjection(proj4_string="+proj=latlong")

    dest_proj = vtkGeoProjection(proj4_string=proj_string)

    transform = vtkGeoTransform(source_projection=source_proj, destination_projection=dest_proj)

    transform_filter = vtkTransformFilter(transform=transform)
    graticule >> transform_filter

    mapper = vtkPolyDataMapper()
    transform_filter >> mapper

    actor = vtkActor(mapper=mapper, property=vtkProperty(color=(0.2, 0.4, 0.8), line_width=1.5))
    return actor


# Projections to display: (label, PROJ4 string)
projections = [
    ("Robinson", "+proj=robin +R=1"),
    ("Mollweide", "+proj=moll +R=1"),
    ("Hammer", "+proj=hammer +R=1"),
    ("Sinusoidal", "+proj=sinu +R=1"),
    ("Eckert IV", "+proj=eck4 +R=1"),
    ("Winkel Tripel", "+proj=wintri +R=1"),
    ("Aitoff", "+proj=aitoff +R=1"),
    ("Natural Earth", "+proj=natearth +R=1"),
    ("Goode Homolosine", "+proj=goode +R=1"),
]

graticule = create_graticule()

# Layout: 3 columns x 3 rows
cols, rows = 3, 3
render_window = vtkRenderWindow(
    size=(1200, 900),
    window_name="Cartographic Projections - vtkGeoProjection",
)

for idx, (label, proj_string) in enumerate(projections):
    col = idx % cols
    row = rows - 1 - idx // cols  # top to bottom

    x0 = col / cols
    x1 = (col + 1) / cols
    y0 = row / rows
    y1 = (row + 1) / rows

    renderer = vtkRenderer(viewport=(x0, y0, x1, y1), background=(1.0, 1.0, 1.0))

    actor = create_projected_actor(graticule, proj_string)
    renderer.AddActor(actor)

    # Add projection name as a label
    text_actor = vtkTextActor(
        input=label, position=(10, 10),
        text_property=vtkTextProperty(font_size=16, color=(0, 0, 0), bold=True),
    )
    renderer.AddViewProp(text_actor)

    renderer.ResetCamera()
    render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)

render_window.Render()
interactor.Start()
