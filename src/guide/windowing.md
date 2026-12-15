---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 18: Integrating with the Windowing System

[Print edition, p. 421](/guide/VTKUsersGuide.pdf#page=435)

A standalone VTK program can create a window, attach an interactor and start its event loop. In an existing application, the host toolkit already owns a window and processes input. The integration needs to give VTK a drawing surface, deliver events at the correct pixel coordinates, and schedule a render when the scene or window changes.

## Embed a render window in Qt

In a C++ Qt Widgets application, pair `QVTKOpenGLNativeWidget` with `vtkGenericOpenGLRenderWindow`. Qt owns the OpenGL context. Set the default surface format before constructing the application so its windows use a compatible format.

```cpp
#include <QApplication>
#include <QSurfaceFormat>
#include <QVTKOpenGLNativeWidget.h>
#include <vtkGenericOpenGLRenderWindow.h>
#include <vtkNew.h>
#include <vtkRenderer.h>

int main(int argc, char* argv[])
{
  QSurfaceFormat::setDefaultFormat(QVTKOpenGLNativeWidget::defaultFormat());
  QApplication app(argc, argv);

  QVTKOpenGLNativeWidget view;
  vtkNew<vtkGenericOpenGLRenderWindow> window;
  view.setRenderWindow(window);
  vtkNew<vtkRenderer> renderer;
  window->AddRenderer(renderer);
  renderer->SetBackground(0.1, 0.2, 0.3);

  view.resize(640, 480);
  view.show();
  window->Render();
  return app.exec();
}
```

Qt's event loop dispatches events to the widget and its interactor. To reproduce the complete cone application with its CMake project, unpack the Chapter 3 examples and open `examples/QtConeCxx/`. [Qt application walkthrough](./system-overview#c-qt-vtk) · [Chapter 3 examples (ZIP)](/guide/examples/chapter-03.zip) · [Qt widget API](https://vtk.org/doc/nightly/html/classQVTKOpenGLNativeWidget.html)

## Route an interaction

A press enters through the host toolkit. The interactor translates it into a VTK event. An interactor style might rotate the camera, while a widget might move a measurement handle. Observe `InteractionEvent` to update a readout during the drag. Save expensive downstream work for `EndInteractionEvent` if the application only needs the final position. [Interaction, Widgets and Selections](./interaction) · [Try the widgets](/features/interaction)

When implementing a custom adapter, account for both the host's coordinate origin and the ratio of physical to logical pixels. For example, a window that is 640 logical pixels wide on a display with scale factor two may have a 1280-pixel framebuffer. Convert once at the boundary. Test picking near all four corners after resizing the window.

## Use a browser canvas

In a browser, the page owns the canvas and JavaScript's event loop. Register the canvas with a VTK.wasm session, connect a hardware window and render window to it, and attach an interactor. WebGPU uses the browser's GPU implementation. When a view is removed from a single-page application, release its session resources and input handlers. [Browser example in Chapter 3](./system-overview#_3-5-javascript-and-webassembly) · [VTK.wasm loading and execution modes](https://kitware.github.io/vtk-wasm/guide/js/loading.html) · [Interactive WebGPU scenes](/gallery/webgpu#interactive-scenes)

<details>
<summary>Sections in the original print chapter</summary>

- [18.1 vtkRenderWindow Interaction Style (p. 421)](/guide/VTKUsersGuide.pdf#page=435)
- [18.2 General Guidelines for GUI Interaction (p. 423)](/guide/VTKUsersGuide.pdf#page=437)
- [18.3 X Windows, Xt, and Motif (p. 427)](/guide/VTKUsersGuide.pdf#page=441)
- [18.4 Microsoft Windows / Microsoft Foundation Classes (MFC) (p. 432)](/guide/VTKUsersGuide.pdf#page=446)
- [18.5 Tcl/Tk (p. 433)](/guide/VTKUsersGuide.pdf#page=447)
- [18.6 Java (p. 434)](/guide/VTKUsersGuide.pdf#page=448)
- [18.7 Using VTK with Qt (p. 434)](/guide/VTKUsersGuide.pdf#page=448)

</details>
