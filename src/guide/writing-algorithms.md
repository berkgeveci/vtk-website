---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 17: How to Write an Algorithm for VTK

[Print edition, p. 385](/guide/VTKUsersGuide.pdf#page=399)

An algorithm makes a promise at its ports. A source produces data. A filter accepts one or more inputs and produces an output. A writer consumes data and sends it to a file. Choose a specific input type when your calculation depends on that type's structure, and document what happens to the geometry and existing arrays.

## A filter that measures height

This Python filter accepts `vtkPolyData` and adds a point array giving each point's height above a reference plane at a chosen *z*. The shallow copy carries the existing geometry, topology and attributes into the output. A downstream contour filter can select the derived array with `input_arrays={"scalars": "HeightAbovePlane"}`.

```python
import numpy as np
from vtkmodules.util.vtkAlgorithm import VTKPythonAlgorithmBase
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersSources import vtkSphereSource


class HeightAbovePlane(VTKPythonAlgorithmBase):
    def __init__(self, reference_z=0.0):
        super().__init__(nInputPorts=1, inputType="vtkPolyData",
                         nOutputPorts=1, outputType="vtkPolyData")
        self._reference_z = float(reference_z)

    @property
    def reference_z(self):
        return self._reference_z

    @reference_z.setter
    def reference_z(self, value):
        value = float(value)
        if self._reference_z != value:
            self._reference_z = value
            self.Modified()

    def RequestData(self, request, in_info, out_info):
        mesh = vtkPolyData.GetData(in_info[0])
        result = vtkPolyData.GetData(out_info)
        result.ShallowCopy(mesh)
        points = mesh.points
        if points is None:
            heights = np.empty(0, dtype=np.float64)
        else:
            xyz = np.asarray(points.data)
            heights = xyz[:, 2] - self._reference_z
        result.point_data["HeightAbovePlane"] = heights
        return 1


sphere = vtkSphereSource(radius=1)
height = HeightAbovePlane(reference_z=2)
pipeline = sphere >> height
output = pipeline.update().output
assert output.point_data["HeightAbovePlane"].range == (-3.0, -1.0)
assert "HeightAbovePlane" not in sphere.output.point_data
```

The first assertion checks the numeric result at the poles. The second checks that attaching the result left the input's attributes intact. Shallow copying shares array storage, so allocate a new array before changing any values that must remain independent of the input.

## Decide which requests to implement

Here the result has the same topology and piece requirements as the input. The data pass is enough. An image filter that changes dimensions should also advertise its output extent in `RequestInformation`. A neighborhood filter should request the extra input samples it needs in `RequestUpdateExtent`. A temporal algorithm may need several upstream updates to produce one result. [Managing Pipeline Execution](./pipeline-execution) · [Time Varying Data](./time-varying)

In C++, derive from a suitable class such as `vtkPolyDataAlgorithm` or `vtkImageAlgorithm`, declare the input and output types, and implement the corresponding request methods. Test an empty input, verify a small analytical result, then plug the output into a downstream filter. The same pipeline contract applies to both language implementations. [Python algorithm API](https://docs.vtk.org/en/latest/api/python/vtkmodules/vtkmodules.util.vtkAlgorithm.html) · [A source and filter with rendered output](./visualization#_5-7-custom-python-filters)

<details>
<summary>Sections in the original print chapter</summary>

- [17.1 Overview (p. 385)](/guide/VTKUsersGuide.pdf#page=399)
- [17.2 Laws of VTK Algorithms (p. 390)](/guide/VTKUsersGuide.pdf#page=404)
- [17.3 Example Algorithms (p. 394)](/guide/VTKUsersGuide.pdf#page=408)

</details>
