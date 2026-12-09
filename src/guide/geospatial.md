---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 9: Geospatial Visualization

[Download chapter examples (ZIP)](/guide/examples/chapter-09.zip) · [Print edition, p. 207](/guide/VTKUsersGuide.pdf#page=221)

VTK provides support for geospatial visualization through cartographic projections and coordinate transforms. The vtkGeoProjection class wraps the PROJ library, giving access to over 180 cartographic projections. The vtkGeoTransform class transforms points between any two projections, and because it inherits from vtkAbstractTransform, it integrates directly with VTK's transform filters.

## 9.1 Cartographic Projections

The vtkGeoProjection class represents a cartographic projection from a sphere to a plane. VTK includes over 180 projections from the PROJ library, a few of which are shown in Figure 9–1.

<img src="./figures/Figure_9-1.png" alt="Some interesting cartographic projections provided by the PROJ library" width="1185" height="505" loading="lazy" decoding="async">

*Figure 9–1 Some interesting cartographic projections provided by the PROJ library.*

By default, new vtkGeoProjection instances are set to the natural cartographic transform named "latlong" (no projection at all). To use a specific projection, set the `name` property to a PROJ projection identifier such as "robin" (Robinson), "moll" (Mollweide), "wintri" (Winkel Tripel), or "eck1" (Eckert I). You can also specify a full PROJ4 parameter string through `proj4_string`. Some projections accept additional parameters such as `central_meridian`.

Note that many projections are not intended for use over the entire globe, but rather over a small lat-long region. If you attempt to use these projections on a domain that is too large, the results will often be confusing and incoherent.

```python
from vtkmodules.vtkGeovisCore import vtkGeoProjection

# List all available projections
num = vtkGeoProjection.GetNumberOfProjections()
for i in range(num):
    name = vtkGeoProjection.GetProjectionName(i)
    desc = vtkGeoProjection.GetProjectionDescription(i)
    print(f"  {name:12s}  {desc}")

# Create a specific projection
proj = vtkGeoProjection(name="robin")
print(proj.description)
```

## 9.2 Coordinate Transforms

The vtkGeoTransform class moves points from one projection to another by applying the inverse of the source projection followed by the forward projection of the destination. Because vtkGeoTransform inherits from vtkAbstractTransform, it can be used with vtkTransformFilter to transform any VTK dataset between coordinate systems.

The following example creates a graticule (grid of constant-latitude and constant-longitude lines) in lat-long coordinates, then projects it through a Mollweide projection using vtkGeoTransform and vtkTransformFilter. The result is shown in Figure 9–2.

<img src="./figures/Figure_9-2.png" alt="A grid of equal latitude/longitude lines sent through a 2D projection" width="884" height="563" loading="lazy" decoding="async">

*Figure 9–2 A grid of equal latitude/longitude lines sent through a 2D projection.*

```python
import math

from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkGeovisCore import vtkGeoProjection, vtkGeoTransform
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

# Build a graticule in lat-long coordinates (radians)
points = vtkPoints()
lines = vtkCellArray()
for lat in range(-90, 91, 15):
    lat_rad = math.radians(max(-89.9, min(89.9, lat)))
    ids = []
    for i in range(101):
        lon_rad = math.radians(-180 + i * 3.6)
        ids.append(points.InsertNextPoint(lon_rad, lat_rad, 0.0))
    lines.InsertNextCell(len(ids), ids)
for lon in range(-180, 181, 15):
    lon_rad = math.radians(lon)
    ids = []
    for i in range(101):
        lat_rad = math.radians(-89.9 + i * 1.798)
        ids.append(points.InsertNextPoint(lon_rad, lat_rad, 0.0))
    lines.InsertNextCell(len(ids), ids)

graticule = vtkPolyData(points=points, lines=lines)

# Set up projections
source_proj = vtkGeoProjection(proj4_string="+proj=latlong")

dest_proj = vtkGeoProjection(proj4_string="+proj=moll +R=1")

# Transform the graticule
transform = vtkGeoTransform(source_projection=source_proj, destination_projection=dest_proj)

transform_filter = vtkTransformFilter(transform=transform)
graticule >> transform_filter

# Visualize
mapper = vtkPolyDataMapper()
transform_filter >> mapper
actor = vtkActor(mapper=mapper, property=vtkProperty(color=(0.2, 0.4, 0.8)))

renderer = vtkRenderer(background=(1.0, 1.0, 1.0))
renderer.AddActor(actor)

render_window = vtkRenderWindow(size=(1000, 600))
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor(render_window=render_window)
renderer.ResetCamera()
render_window.Render()
interactor.Start()
```
