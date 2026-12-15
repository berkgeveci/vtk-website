---
title: From C++ and classic Python to Pythonic VTK
description: Translate VTK C++ and classic Python examples into constructor properties, connected pipelines, named filter inputs, and scientific views.
pageClass: book-chapter
outline: [2, 3]
---

# From C++ and classic Python to Pythonic VTK

If you can read `tube->SetRadius(0.2)` in a C++ example, you already know which VTK object and setting you need. Classic Python spells it `tube.SetRadius(0.2)`. Pythonic VTK lets you construct `vtkTubeFilter(radius=0.2)` or change an existing filter with `tube.radius = 0.2`. All three configure the same C++ filter.

You can port a working script a piece at a time. Start with the object properties, then translate the pipeline connections. Keep an output count or a scalar range from the original as a check. For a first Python installation, follow the [Python quick start](/getting-started/python#installation).

## Translate one complete pipeline

This example turns a line into a capped tube. Choose a tab to see the same source, filter settings, connection and output check. Both Python versions run as complete scripts, without data files or a display.

::: code-group

```cpp [C++]
#include <vtkLineSource.h>
#include <vtkNew.h>
#include <vtkPolyData.h>
#include <vtkTubeFilter.h>
#include <iostream>

int main()
{
  vtkNew<vtkLineSource> line;
  line->SetPoint1(0, 0, 0);
  line->SetPoint2(0, 0, 2);
  line->SetResolution(4);

  vtkNew<vtkTubeFilter> tube;
  tube->SetRadius(0.2);
  tube->SetNumberOfSides(12);
  tube->CappingOn();
  tube->SetInputConnection(line->GetOutputPort());
  tube->Update();
  auto* mesh = tube->GetOutput();
  std::cout << mesh->GetNumberOfPoints() << " "
            << mesh->GetNumberOfStrips() << "\n";
}
```

```python [Classic Python]
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkFiltersSources import vtkLineSource

line = vtkLineSource()
line.SetPoint1(0, 0, 0)
line.SetPoint2(0, 0, 2)
line.SetResolution(4)

tube = vtkTubeFilter()
tube.SetRadius(0.2)
tube.SetNumberOfSides(12)
tube.CappingOn()
tube.SetInputConnection(line.GetOutputPort())
tube.Update()
mesh = tube.GetOutput()
print(mesh.GetNumberOfPoints(), mesh.GetNumberOfStrips())
```

```python [Pythonic VTK]
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkFiltersSources import vtkLineSource

line = vtkLineSource(point1=(0, 0, 0), point2=(0, 0, 2), resolution=4)
tube = vtkTubeFilter(radius=0.2, number_of_sides=12, capping=True)
pipeline = line >> tube
mesh = pipeline()
print(mesh.number_of_points, mesh.number_of_strips)
```

:::

All three print `84 14` for 84 points and 14 triangle strips. The sides account for 12 strips and the two end caps add one each. With `capping=False`, the strip count drops to 12. Run the Pythonic tab with the original settings to define `line`, `tube`, `pipeline` and `mesh` for the examples below. The C++ example uses the `FiltersSources` and `FiltersCore` modules. [C++ build instructions](/getting-started/cpp) · [vtkTubeFilter class reference](https://vtk.org/doc/nightly/html/classvtkTubeFilter.html)

## Look up a C++ method

Start with the class name from the C++ reference. The Python wrapper keeps the `vtk` prefix and exposes the wrapped method names, so you can call a familiar method while translating the code around it. For a setting, look for a **snake_case property**. Supply its initial value as a constructor keyword and use assignment for a later change.

**Which module do I import?** Given the C++ header `vtkTubeFilter.h`, look up the class in your Python installation with `python -c "import vtk; print(vtk.vtkTubeFilter.__module__)"`. It prints `vtkmodules.vtkFiltersCore`, the import path used in the example.

| C++ | Classic Python | Pythonic VTK |
| --- | --- | --- |
| `vtkNew<vtkTubeFilter> tube;` | `tube = vtkTubeFilter()` | `tube = vtkTubeFilter()` |
| `tube->SetNumberOfSides(16)` | `tube.SetNumberOfSides(16)` | `tube.number_of_sides = 16` |
| `line->SetPoint2(0, 0, 3)` | `line.SetPoint2(0, 0, 3)` | `line.point2 = (0, 0, 3)` |
| `tube->CappingOff()` | `tube.CappingOff()` | `tube.capping = False` |
| `mesh->GetNumberOfPoints()` | `mesh.GetNumberOfPoints()` | `mesh.number_of_points` (read-only) |
| `double b[6]; mesh->GetBounds(b);` | `mesh.GetBounds()` | `mesh.bounds` (a six-value tuple) |
| `actor->GetProperty()->SetOpacity(0.6)` | `actor.GetProperty().SetOpacity(0.6)` | `actor.property.opacity = 0.6` |
| `prop->SetRepresentationToWireframe()` | `prop.SetRepresentationToWireframe()` | `prop.representation = "wireframe"` |

In Python, constructing a wrapped object gives you a Python reference. Python and VTK manage the reference counts, so you can omit the `New()`/`Delete()` bookkeeping from older C++ examples.

**How do I know the spelling?** Inspect the property on the **class**. Its documentation identifies the C++ accessors and whether you can write it. This also catches a typo before it becomes an ordinary Python attribute on a wrapper.

```python
from vtkmodules.vtkFiltersCore import vtkTubeFilter
from vtkmodules.vtkRenderingCore import vtkProperty

print(vtkTubeFilter.number_of_sides.__doc__)
print(vtkProperty.representation.__doc__)
```

The first reports `GetNumberOfSides/SetNumberOfSides`. The second lists the choices `Points`, `Wireframe` and `Surface`. Use `help(vtkTubeFilter)` to browse the class, including inherited methods. For builds with `vtkmodules.util.properties`, Chapter 3 also shows how to query defaults and save changed settings. [Inspect and restore properties](./system-overview#python) · [VTK Python wrapper reference](https://docs.vtk.org/en/latest/advanced/PythonWrappers.html)

**What stays a method?** Calls such as `mesh.GetPoint(i)` look up a value by argument. Use methods for operations such as framing the scene with `view.ResetCamera()`, writing a file with `writer.Write()`, or registering a callback with `tube.AddObserver("EndEvent", callback)`.

## Connect algorithms or pass data

A C++ output **port** identifies the producer and lets downstream filters request fresh results. An output **data object** holds the mesh or image produced by an update. Preserve that distinction when translating a pipeline.

| Intent | C++ | Pythonic VTK |
| --- | --- | --- |
| Keep a connection to the source | `tube->SetInputConnection(line->GetOutputPort())` | `pipeline = line >> tube` |
| Execute the pipeline and read the result | `tube->Update(); auto* mesh = tube->GetOutput();` | `mesh = pipeline()` |
| Keep an existing dataset as input | `tube->SetInputData(lines)` | `tube.input_data = lines` |
| Write from a connected filter | `writer->SetInputConnection(tube->GetOutputPort()); writer->Write();` | Connect with `tube >> writer`, then call `writer.Write()` |

Continue with the Pythonic tube example. Changing the radius marks the filter as modified. Call the same pipeline again to get the wider tube.

```python
tube.radius = 0.4
mesh = pipeline()
print(round(mesh.bounds[1], 2))  # maximum x is now 0.4
```

You can also pass a dataset directly to a filter. For example, `lines = line()` generates the input mesh and `mesh = tube(lines)` applies the tube filter to it. The filter restores its previous input connection after the call. Both `pipeline()` and `tube(lines)` return a shallow copy of the result. The copy shares array storage with the filter’s output. If you plan to edit the arrays independently, create `saved = vtkPolyData()` and call `saved.DeepCopy(mesh)`.

**Multiple input ports.** A probe needs sample locations on its first port and a field on its second. C++ uses `probe->SetSourceConnection(field->GetOutputPort())` for the field. The Pythonic constructor accepts `source_connection=field.output_port`. Where an API identifies ports by number, `select_ports` makes that choice explicit.

```python
from vtkmodules.util.execution_model import select_ports
from vtkmodules.vtkFiltersCore import vtkProbeFilter
from vtkmodules.vtkImagingCore import vtkRTAnalyticSource

field = vtkRTAnalyticSource()
probe = vtkProbeFilter()
transect = line >> probe
field >> select_ports(1, probe)
samples = transect()
print(samples.number_of_points)  # five locations from the line
```

## Work with named arrays and filter roles

Translate the **association** first. `mesh->GetPointData()` becomes `mesh.point_data`, `GetCellData()` becomes `mesh.cell_data`, and `GetFieldData()` becomes `mesh.field_data`. These containers support named lookup. For the tube, `mesh.GetPointData().GetArray("TubeNormals")` becomes `mesh.point_data["TubeNormals"]`.

To add a field, assign one tuple per point or cell. Here the tube surface’s *z* coordinates become a scalar point array called `height`. Named assignment takes care of naming and adding the VTK array. In classic code those steps typically involve `SetName()` and `AddArray()`.

```python
import numpy as np

coordinates = np.asarray(mesh.points.data)
mesh.point_data["height"] = coordinates[:, 2].copy()
print(list(mesh.point_data.keys()))
```

Older examples often call `SetActiveScalars("height")` to make one filter read that field. That changes a dataset-wide default for that association. When the choice belongs to one filter, select its input array there. In C++ the contour filter takes the array name, association and input slot. Pythonic VTK gives the slot a **role** named `scalars`. Other consumers of the same mesh can select their own fields.

::: code-group

```cpp [C++]
vtkNew<vtkContourFilter> contour;
contour->SetValue(0, 0.75);
contour->SetInputArrayToProcess(
  0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, "height");
contour->SetInputData(mesh);
contour->Update();
auto* section = contour->GetOutput();
```

```python [Classic Python]
from vtkmodules.vtkCommonDataModel import vtkDataObject
from vtkmodules.vtkFiltersCore import vtkContourFilter

contour = vtkContourFilter()
contour.SetValue(0, 0.75)
contour.SetInputArrayToProcess(0, 0, 0, vtkDataObject.FIELD_ASSOCIATION_POINTS, "height")
contour.SetInputData(mesh)
contour.Update()
section = contour.GetOutput()
```

```python [Pythonic VTK]
from vtkmodules.vtkFiltersCore import vtkContourFilter

contour = vtkContourFilter(
    contour_values=[0.75], input_arrays={"scalars": ("height", "points")},
)
section = contour(mesh)
print(section.bounds[4:])  # (0.75, 0.75)
```

:::

Each form cuts 24 line segments at `z = 0.75`. The role is filter-specific. On builds with named array roles, `vtkContourFilter().input_arrays.describe()` lists the choices and what each means. To change one role later, assign its entry in the mapping, for example `contour.input_arrays["scalars"] = ("height", "points")`. If the installed wrapper rejects the `input_arrays` keyword, the classic tab shows the per-filter selection for the same calculation. [Measure an area using a cell field](/learn/reverse-flow-cells) · [Trace a named vector field](/learn/seeded-streamlines)

## Construct a triangle mesh

For triangles, each row of `polys` contains the three point IDs of one face. Reusing a point ID joins faces at that vertex. The same convention works for `verts`, `lines`, and triangle `strips`.

```python
from vtkmodules.vtkCommonDataModel import vtkPolyData

mesh = vtkPolyData(
    points=[[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]],
    polys=[[0, 1, 2], [1, 3, 2]],
)
```

VTK infers the cell offsets from the row width. For cells with different numbers of points, pass a `vtkCellArray` with explicit offsets and connectivity. Both forms support constructor keywords and later assignment, and `mesh.polys` returns the underlying `vtkCellArray`. [Count disconnected pieces of a mesh](/learn/mesh-connectivity)

## Translate a rendering example

Classic C++ often connects a source to a mapper, assigns the mapper to an actor, and adds the actor to a renderer. You can port those objects individually with assignments such as `actor.mapper = mapper` and `actor.property.opacity = 0.6`. For a scientific scene, `vtkScivisView.show()` takes a connected algorithm or pipeline and returns its **representation**. Put appearance settings on that representation and camera settings on the view’s camera.

```python
from vtkmodules.vtkViewsScivis import vtkScivisView

view = vtkScivisView(window_title="Tube")
surface = view.show(pipeline, color="steel_blue", opacity=0.8)
view.camera.parallel_projection = True
view.ViewIsometric()
view.ResetCamera()
view.Start()
```

To change the tube’s thickness, assign `tube.radius`. To make the same mesh more transparent, assign `surface.opacity`. The first change affects the geometry available to every consumer, including a writer. The second affects how this view draws it. [Views and representations](./system-overview#views-and-representations) · [Display two branches of a pipeline](/learn/first-pipeline#show-two-branches-in-one-view)

| When the C++ scene does this | With the scientific view |
| --- | --- |
| `actor->GetProperty()->SetOpacity(0.6)` | `surface.opacity = 0.6` |
| `renderer->GetActiveCamera()->ParallelProjectionOn()` | `view.camera.parallel_projection = True` |
| `renderer->ResetCamera()` | `view.ResetCamera()` |
| `renderWindow->Render()` | `view.Render()` |

### Inspect and restore a camera pose

The camera’s `pose` groups its `position`, `focal_point` and `view_up`. Reading it gives three vectors in that order. You can save the result, interact with the scene, then restore the same camera in one change.

```python
from vtkmodules.util.properties import apply, describe

camera = view.camera
saved = camera.pose
print(describe(camera, instance=False)["pose"]["writes"])
# ['Position', 'FocalPoint', 'ViewUp']
camera.pose = dict(position=(4, 3, 2), focal_point=(0, 0, 0), view_up=(0, 0, 1))
apply(camera, {"pose": saved})
```

A full `state(camera)` snapshot records the three component properties individually. The spring example sets `view.camera.pose` to keep the same framing as the tube geometry changes. [Frame a spring in a scientific view](/learn/spring-tube)

### Use named colors in a scene and a transfer function

A color name such as `"SteelBlue"` uses the case-insensitive `vtkNamedColors` dictionary. The same name gives the same RGB on a surface, in the view background, on scalar-bar text, and at a transfer-function node. A diverging map can use names for its endpoints and white for zero.

```python
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction

colors = vtkColorTransferFunction(
    node_values=[(-1, "SteelBlue"), (0, "White"), (1, "Tomato")],
    nan_color="SlateGray",
)
```

For a measured or custom color, pass a normalized `(r, g, b)` triple or a `vtkColor3d`. You can also pass the `vtkColor3ub` returned by `vtkColorSeries.GetColor(i)` directly. VTK converts its byte channels to the unit range. If you have added a name to your own `vtkNamedColors` instance, pass the result of `catalog.GetColor3d(name)`.

For a lookup table, `nan_color` includes opacity. Assigning `vtkColor4ub(255, 0, 0, 64)` gives missing values a red color at about 25% opacity.

When porting older Python, `"green"` means CSS green (0, 128, 0 in bytes). Use `"lime"` or the original `vtkmodules.util.colors.green` tuple for bright green. [CT tissue lens](/learn/ct-tissue-lens) · [VTK named colors](https://examples.vtk.org/site/ColorNamesSeries/ColorNamePatches/)
