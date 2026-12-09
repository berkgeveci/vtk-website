---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 16: Interfacing to VTK Data Objects

[Print edition, p. 327](/guide/VTKUsersGuide.pdf#page=341)

Start with the geometry you know. A CT volume on a regular lattice can store its geometry as an image extent, origin, spacing and direction. A simulation with mixed tetrahedra and hexahedra needs explicit coordinates and cell connectivity. The right representation determines how much memory you use and which filters can consume the data.

## Choose a representation

| Geometry or relationships | VTK type | What you supply |
| --- | --- | --- |
| Regular image lattice | `vtkImageData` | Extent, origin, spacing and optionally direction |
| Axis-aligned coordinates with uneven spacing | `vtkRectilinearGrid` | An array of positions per axis |
| Curved grid with structured connectivity | `vtkStructuredGrid` | Dimensions and explicit points |
| Surfaces, lines and vertices | `vtkPolyData` | Points and cell arrays by primitive type |
| Cells with arbitrary connectivity | `vtkUnstructuredGrid` | Points, cell types and connectivity |
| Named columns or vertex–edge relationships | `vtkTable` or `vtkGraph` | Columns of equal length, or vertices and edges |

On a dataset, point attributes have one tuple per point and cell attributes have one per cell. An RGB value has three components per tuple. Field data can hold arrays such as calibration constants that do not have either association. See [Data Model](/features/data-model) for a point-by-point comparison of these representations.

## Move an image from NumPy into VTK

A NumPy volume is often indexed as `volume[z, y, x]`. In contiguous C order, *x* varies fastest, matching the point ordering of a VTK image. This example sets the dimensions in VTK's *x, y, z* order and checks a specific voxel on both sides.

```python
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData

volume = np.arange(24, dtype=np.float32).reshape(2, 3, 4)
nz, ny, nx = volume.shape
image = vtkImageData(dimensions=(nx, ny, nz), spacing=(0.5, 0.5, 2.0))
image.point_data["signal"] = volume.ravel()

point_id = image.ComputePointId((2, 1, 1))
assert image.point_data["signal"][point_id] == volume[1, 1, 2]
restored = np.asarray(image.point_data["signal"]).reshape(volume.shape)
assert np.array_equal(restored, volume)
```

Assigning the array gives it a name and associates one sample with each image point. A contour filter can select this field with `input_arrays={"scalars": "signal"}`. Other filters on the same image can select their own fields. Compatible contiguous arrays can share memory. Use `volume.ravel().copy()` at assignment when the VTK image needs an independent copy. If you change the shared NumPy buffer directly, call `image.point_data["signal"].Modified()` before updating a dependent filter.

A point set can take an array of explicit coordinates directly. A C-contiguous `float32` or `float64` array keeps its precision. This triangle’s three vertices use 36 bytes of coordinate storage.

```python
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkPolyData

xyz = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
vertices = vtkPolyData(points=xyz)
assert np.asarray(vertices.points.data).dtype == np.float32
```

## Work with topology and attributes

Point IDs index coordinates. A cell records the IDs of its points and, for an unstructured grid, a type that tells VTK how to interpret them. Two adjacent cells can share a point while carrying different cell values. Converting cell data to point data averages contributions from incident cells. That is a meaningful choice for a smoothly varying field and may erase a sharp material boundary. [Working with data attributes](./visualization#working-with-data-attributes)

In C++, use the array API or array dispatch when writing a numerical loop that must support different memory layouts. A generic data array may store its components in separate buffers or generate values implicitly. For spatial searches, build a locator on the dataset and reuse it for successive queries. [Array dispatch](https://docs.vtk.org/en/latest/design_documents/ArrayDispatch.html) · [Static locators](./visualization#static-locators)

<details>
<summary>Sections in the original print chapter</summary>

- [16.1 Data Arrays (p. 327)](/guide/VTKUsersGuide.pdf#page=341)
- [16.2 Datasets (p. 333)](/guide/VTKUsersGuide.pdf#page=347)
- [16.3 Image Data (p. 339)](/guide/VTKUsersGuide.pdf#page=353)
- [16.4 Rectilinear Grids (p. 341)](/guide/VTKUsersGuide.pdf#page=355)
- [16.5 Point Sets (p. 343)](/guide/VTKUsersGuide.pdf#page=357)
- [16.6 Structured Grids (p. 344)](/guide/VTKUsersGuide.pdf#page=358)
- [16.7 Polygonal Data (p. 345)](/guide/VTKUsersGuide.pdf#page=359)
- [16.8 Unstructured Grids (p. 350)](/guide/VTKUsersGuide.pdf#page=364)
- [16.9 Cells (p. 352)](/guide/VTKUsersGuide.pdf#page=366)
- [16.10 Supporting Objects for Data Sets (p. 355)](/guide/VTKUsersGuide.pdf#page=369)
- [16.11 Field and Attribute Data (p. 362)](/guide/VTKUsersGuide.pdf#page=376)
- [16.12 Selections (p. 369)](/guide/VTKUsersGuide.pdf#page=383)
- [16.13 Graphs (p. 371)](/guide/VTKUsersGuide.pdf#page=385)
- [16.14 Tables (p. 377)](/guide/VTKUsersGuide.pdf#page=391)
- [16.15 Multi-Dimensional Arrays (p. 379)](/guide/VTKUsersGuide.pdf#page=393)

</details>
