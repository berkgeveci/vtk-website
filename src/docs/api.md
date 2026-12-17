# API Reference

Links to VTK API documentation for all supported languages.

## C++ API

The C++ API is the primary interface to VTK. Auto-generated documentation is available via Doxygen:

- [VTK Nightly Doxygen](https://vtk.org/doc/nightly/html/) — Latest development API
- Class hierarchy, method signatures, and inheritance diagrams
- Search by class name or namespace

## Python API

VTK’s Python API is generated from the C++ headers, so it covers every class and means what the C++ API means. The C++ reference applies to Python too.

- Every `SetX()`/`GetX()` pair is also a snake_case property and a constructor keyword: `vtkSphereSource(theta_resolution=32)`
- Settings with named values take those names as strings, and a wrong value lists the valid ones
- VTK arrays work with NumPy, and datasets expose their fields by name
- Python-specific utilities in `vtkmodules.util`

[Pythonic VTK in the User’s Guide](/guide/pythonic-vtk)

## CMake API

VTK provides CMake functions for building applications:

- `find_package(VTK)` — Locate VTK installation
- `vtk_module_autoinit()` — Configure module initialization
- Module-based component selection
- Custom module development

## Conventions

- Class names start with `vtk` prefix (e.g., `vtkActor`)
- Set/Get methods for properties (e.g., `SetColor()`, `GetColor()`)
- Boolean methods use On/Off suffix (e.g., `VisibilityOn()`, `VisibilityOff()`)
- Factory methods via `New()` (C++) or class constructor (Python)
