---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 1: Welcome

[Print edition, p. 3](/guide/VTKUsersGuide.pdf#page=17)

A visualization starts with a question about data. Where does a field cross a threshold? How does blood flow around a bend? Which surface encloses a particular tissue in a scan? In VTK you build a pipeline to answer that question, then connect the result to a view so you can examine it.

## Follow one object through a pipeline

With [VTK installed](./installation), run this example in a Python interpreter. It builds a sphere, slices it through the equator and measures the bounds of the resulting lines. You can run it without opening a window.

```python
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter
from vtkmodules.vtkFiltersSources import vtkSphereSource

sphere = vtkSphereSource(radius=2, theta_resolution=64, phi_resolution=65)
plane = vtkPlane(normal=(0, 0, 1))
cut = sphere >> vtkCutter(cut_function=plane)

section = cut.update().output
print(section.number_of_lines, section.bounds)

plane.origin = (0, 0, 1)
section = cut.update().output
print(section.bounds)
```

Read `sphere >> vtkCutter(...)` from left to right. The sphere supplies the surface, the cutter intersects it with the plane, and `update().output` gives you the resulting lines. At the equator, the bounds run from −2 to 2 in both *x* and *y*. Moving the plane to *z* = 1 shrinks that span to about −1.73 to 1.73. Changing the plane updates the same pipeline.

To see where the section lies, display the sphere as a translucent surface and the cutter output as a line. Both representations share a camera.

```python
from vtkmodules.vtkViewsScivis import vtkScivisView

view = vtkScivisView(window_title="A cut through a sphere")
view.show(sphere, color="steel_blue", opacity=0.25)
view.show(cut, color="tomato", line_width=4)
view.ViewIsometric()
view.Start()
```

## Find your way through the book

Part I covers installation and the object model. Part II builds scenes from scientific data, beginning with a source and its representation in a view. You can follow an example from its figure to a script and run it with the accompanying data. Part III explains what happens inside those objects and how to extend them with your own algorithms.

- For a first application, continue with [Installation](./installation) and [System Overview](./system-overview).
- For a worked example with a dataset, use a plane to [cut the combustor mesh](./visualization#cutting) or [explore a volume](./volume-rendering).
- To extend VTK, start with [Managing Pipeline Execution](./pipeline-execution) and [How to Write an Algorithm for VTK](./writing-algorithms).

## Source, examples and reference

VTK's source is organized into modules. For example, `Filters/Sources` contains `vtkSphereSource`, and `Filters/Core` contains `vtkCutter`. The same organization appears in Python imports and the CMake targets that a C++ application links. Module directories contain implementation files and tests showing how the classes are used. [VTK source tree](https://gitlab.kitware.com/vtk/vtk) · [Module reference](/docs/modules)

The chapter downloads keep the examples and the data they read together. For a wider choice of worked problems, browse the [VTK Examples](https://examples.vtk.org/site/). For the algorithms and mathematics behind them, read the companion [VTK Book](/docs/textbook).

<details>
<summary>Sections in the original print chapter</summary>

- [1.1 User Guide Organization (p. 4)](/guide/VTKUsersGuide.pdf#page=18)
- [1.2 How to Learn VTK (p. 4)](/guide/VTKUsersGuide.pdf#page=18)
- [1.3 Software Organization (p. 4)](/guide/VTKUsersGuide.pdf#page=18)
- [1.4 Additional Resources (p. 6)](/guide/VTKUsersGuide.pdf#page=20)

</details>
