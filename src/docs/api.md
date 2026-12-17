# API Reference

VTK has more than three thousand classes, and you rarely need to remember any of them. You need to find the one that does what you want, see what it can be told, and know what it gives back. The API references are generated from VTK’s own source, so they cover every class and stay in step with the code.

## C++: Doxygen {#cpp}

The C++ reference is built from the comments in VTK’s headers every night. Each class page starts with what the class does and when to use it, then lists every method with its signature, the classes it inherits from, and links to examples that use it.

![The Doxygen page for vtkTubeFilter: a description of the filter, warnings about the number of sides and duplicate points, related classes, and links to examples.](/docs/doxygen-vtkTubeFilter.webp)

*The vtkTubeFilter page in the nightly C++ reference.*

- [Class list](https://vtk.org/doc/nightly/html/classes.html): every class, alphabetically. Type a name in the search box at the top of any page to jump straight to it.
- [Nightly C++ reference](https://vtk.org/doc/nightly/html/): the development branch, rebuilt every night.
- The C++ reference also describes the Python API: `vtkTubeFilter.SetNumberOfSides()` is the same method in both languages.

## Python {#python}

VTK’s Python API is generated from the same headers, so it covers every class and means what the C++ API means. On top of the C++ methods, each class gets Pythonic names.

- Every `SetX()` and `GetX()` pair is also a snake_case property and a constructor keyword: `vtkTubeFilter(radius=0.2, number_of_sides=12)`.
- Settings with named values take those names as strings, and a wrong value lists the valid ones.
- Filters connect with `>>`, and a filter can be called on a dataset to get its output.
- VTK arrays work with NumPy, and datasets expose their fields by name.

A **Python API reference** is new for VTK X. It documents each class the way Python sees it: the import line, the constructor keywords, every property with the C++ accessors behind it, the fields a filter accepts in `input_arrays`, and examples that run in CI against the wheel the pages were built from.

![The Python reference page for vtkTubeFilter: a constructor example, the input array roles for scalars and vectors, and Pythonic properties such as capping and default_normal with their C++ accessors.](/docs/python-reference-vtkTubeFilter.webp)

*A preview of the vtkTubeFilter page in the Python API reference.*

From Python itself, `help(vtkTubeFilter.SetNumberOfSides)` prints the method’s signature and its C++ description, and the type stubs that ship with the wheels give editors completion for every method and property.

[Pythonic VTK in the User’s Guide](/guide/pythonic-vtk) · [Pythonic examples](/gallery/)

## CMake {#cmake}

VTK is built from modules, and an application asks for the ones it uses. `find_package(VTK COMPONENTS ...)` finds an installed VTK and the modules named in the list, and `vtk_module_autoinit()` registers the implementations, such as the rendering backend, that those modules need at run time. The same module system lets you write your own VTK modules.

[VTK’s module system](https://docs.vtk.org/en/latest/api/cmake/ModuleSystem.html) · [Build and link a C++ program](/getting-started/cpp)

## Conventions

A few patterns hold across the whole API, so once you know them you can read any class.

- Class names start with `vtk`, such as `vtkActor`.
- Values are set and read with `SetX()` and `GetX()`; in Python, the same value is the property `x`.
- Boolean settings also have `XOn()` and `XOff()`, such as `VisibilityOn()`.
- Settings with a fixed set of values have `SetXToY()` methods and `GetXAsString()`; in Python, assign the name as a string.
- C++ objects are created with `New()` and held in `vtkNew` or `vtkSmartPointer`; in Python, call the class.
