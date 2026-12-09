---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 15: Managing Pipeline Execution

[Print edition, p. 317](/guide/VTKUsersGuide.pdf#page=331)

Connecting a source to a filter describes a calculation. Calling `pipeline()` asks the executive to produce the last algorithm’s output and returns the resulting data. A mapper can trigger an update in the same way when a render window draws a scene. This demand-driven behavior lets a long pipeline reuse intermediate results until one of their inputs changes.

## Watch a source execute

Attach an observer to the source below. The first call to `pipeline()` prints a message. The second reuses the sphere’s geometry. Changing the radius makes the source run again on the third call.

```python
from vtkmodules.vtkCommonCore import vtkCommand
from vtkmodules.vtkFiltersCore import vtkElevationFilter
from vtkmodules.vtkFiltersSources import vtkSphereSource

sphere = vtkSphereSource()
sphere.AddObserver(vtkCommand.StartEvent, lambda *_: print("Generating sphere"))
elevation = vtkElevationFilter()
pipeline = sphere >> elevation

pipeline()
pipeline()
sphere.radius = 2
pipeline()
```

Try changing only `elevation.high_point = (0, 0, 2)` before another update. The elevation values need to be recomputed, but the sphere's geometry is still current. If you connect a data object with `dataset >> filter`, the consumer sees that object without a connection back to the algorithm that created it.

## Follow a request

| Pass | What an algorithm does |
| --- | --- |
| `REQUEST_DATA_OBJECT` | Ensure that the output ports have data objects of the right types. |
| `REQUEST_INFORMATION` | Advertise metadata such as a whole image extent or available time steps. |
| `REQUEST_UPDATE_EXTENT` | Translate a downstream request into the input region, piece, or time the algorithm needs. |
| `REQUEST_DATA` | Read or compute the requested values and fill the output. |

For example, a filter that computes a centered difference needs a neighboring sample on each side. Its output extent may be a single image tile. During the update-extent pass it requests a larger input tile, clipped to the available image. During the data pass it can produce the requested interior without a seam at the tile boundary.

## Inspect the pipeline before allocating data

Call `UpdateInformation()` on a reader to obtain metadata before reading its full output. The executive stores keys in a `vtkInformation` object for each port. An image reader can advertise `WHOLE_EXTENT`. A temporal reader can advertise `TIME_STEPS`. Check whether a key is present before reading it.

A request for piece 2 of 8 tells a producer how its consumer wants the work partitioned. Whether the producer can read only that piece depends on the algorithm and the storage format. Ghost cells supply neighbors across piece boundaries. [Time Varying Data](./time-varying) · [Parallel processing](/features/parallel) · [Streaming executive API](https://vtk.org/doc/nightly/html/classvtkStreamingDemandDrivenPipeline.html)

<details>
<summary>Sections in the original print chapter</summary>

- [15.1 Information Objects (p. 318)](/guide/VTKUsersGuide.pdf#page=332)
- [15.2 Pipeline Execution Models (p. 319)](/guide/VTKUsersGuide.pdf#page=333)
- [15.3 Pipeline Information Flow (p. 320)](/guide/VTKUsersGuide.pdf#page=334)
- [15.4 Interface of Information Objects (p. 321)](/guide/VTKUsersGuide.pdf#page=335)
- [15.5 Standard Executives (p. 323)](/guide/VTKUsersGuide.pdf#page=337)
- [15.6 Choosing the Default Executive (p. 326)](/guide/VTKUsersGuide.pdf#page=340)

</details>
