# Getting Started with C++

Display a sphere with visible mesh edges using a scientific view and a surface representation. The view supplies the renderer, window, interactor and lights, so your program only says what to show and how.

## Prerequisites

- A C++17-compatible compiler (GCC, Clang, or MSVC)
- [CMake](https://cmake.org/) 3.12 or later
- VTK version 10 or a development build that includes `ViewsScivis`. [Build VTK from source](/docs/building)

## CMakeLists.txt

```cmake
cmake_minimum_required(VERSION 3.12)
project(MyVTKApp)

find_package(VTK REQUIRED COMPONENTS
  FiltersSources
  RenderingOpenGL2
  ViewsScivis
)

add_executable(MyVTKApp main.cpp)
target_link_libraries(MyVTKApp PRIVATE ${VTK_LIBRARIES})
vtk_module_autoinit(TARGETS MyVTKApp MODULES ${VTK_LIBRARIES})
```

## Your First Program (main.cpp)

```cpp
#include <vtkNew.h>
#include <vtkScivisView.h>
#include <vtkSphereSource.h>
#include <vtkSurfaceRepresentation.h>

int main()
{
  vtkNew<vtkSphereSource> sphere;
  sphere->SetRadius(1.0);
  sphere->SetThetaResolution(32);
  sphere->SetPhiResolution(32);

  vtkNew<vtkSurfaceRepresentation> surface;
  surface->SetInputConnection(sphere->GetOutputPort());
  surface->SetColor(1.0, 0.3882, 0.2784);
  surface->SetRepresentationToSurfaceWithEdges();

  vtkNew<vtkScivisView> view;
  view->SetWindowTitle("Sphere");
  view->SetWindowSize(800, 600);
  view->AddRepresentation(surface);
  view->Start();
}
```

## Build and Run

```bash
mkdir build && cd build
cmake ..
cmake --build .
./MyVTKApp
```

## Next Steps

- See [Building from Source](/docs/building) for compiling VTK itself
- Browse [C++ examples](https://examples.vtk.org) for more code
- See what views do on real data in the [views gallery](/gallery/views)
- Read the [User's Guide](/guide/) for in-depth tutorials
