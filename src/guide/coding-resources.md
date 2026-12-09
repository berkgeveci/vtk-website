---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 19: Coding Resources

[Print edition, p. 437](/guide/VTKUsersGuide.pdf#page=451)

When you have the name of a class, its API page tells you which module supplies it, its base classes, and the methods it adds. When you have a task, start with a small example that uses a similar input. Trace its pipeline from the reader or source to the final mapper or writer.

## Read a class in context

Consider `vtkCutter`. Its job is to cut an input dataset with an implicit function and produce polygonal output. The input can be a mesh, the cut function can be a plane, and the result can be connected to a polygonal mapper. Check each connection's type when substituting a new filter. A cut through a volume produces a surface, while a cut through a surface produces lines. [Cutter API](https://vtk.org/doc/nightly/html/classvtkCutter.html) · [Cutting a combustor in Chapter 5](./visualization#cutting)

| Question | Where to look |
| --- | --- |
| Which class accepts these cells and attributes? | [Filter selection in Chapter 5](./visualization#filter-selection-guide) and [VTK Examples](https://examples.vtk.org/site/) |
| What is the difference between a dataset, a table and a graph? | [Interfacing to VTK Data Objects](./data-objects) |
| Which module do I import in Python or link in CMake? | [Module reference](/docs/modules) and the class's API page |
| Can a reader handle time steps or parallel pieces? | [File format catalog](/docs/formats) and [Reading and Writing Data](./reading-writing) |

## Check a file by writing and reading it

Use `.vtp` for XML polygonal data, `.vti` for image data and `.vtu` for an unstructured grid. Parallel XML files, such as `.pvtu`, refer to separate piece files. Keep the pieces with their manifest when moving a dataset. VTKHDF stores supported data types in HDF5 and has its own specification for geometry, attributes, partitions and time. [File format specifications](https://docs.vtk.org/en/latest/vtk_file_formats/index.html)

A round trip is a small, effective test for a writer or an adapter. This example uses a temporary directory so you can run it repeatedly. It checks the cell count and bounds after reading the file back.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader, vtkXMLPolyDataWriter

cone = vtkConeSource(resolution=12)
with TemporaryDirectory() as directory:
    filename = str(Path(directory) / "cone.vtp")
    writer = vtkXMLPolyDataWriter(file_name=filename)
    cone >> writer
    assert writer.Write() == 1

    reader = vtkXMLPolyDataReader(file_name=filename)
    reader.update()
    copy = reader.output
    assert copy.number_of_cells == cone.output.number_of_cells
    assert copy.bounds == cone.output.bounds
```

For an application dataset, also compare the names, components and associations of important arrays. A mesh can have the expected number of cells while carrying pressures at the wrong locations.

<details>
<summary>Sections in the original print chapter</summary>

- [19.1 Object Diagrams (p. 437)](/guide/VTKUsersGuide.pdf#page=451)
- [19.2 Summary Of Filters (p. 444)](/guide/VTKUsersGuide.pdf#page=458)
- [19.3 VTK File Formats (p. 469)](/guide/VTKUsersGuide.pdf#page=483)

</details>
