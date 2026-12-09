---
aside: false
pageClass: interaction-page
description: Drag a slicing plane and clipping box in VTK.wasm, explore linked 2D and 3D views, and learn how VTK widgets and picking work.
---

<script setup>
import { withBase } from 'vitepress'
import KneeExample from '../.vitepress/theme/KneeExample.vue'
import WidgetExamples from '../.vitepress/theme/WidgetExamples.vue'
</script>

# Interaction

VTK applications let you change how you look at scientific data and what you measure in it. Rotate an assembly, drag a plane through a scan, or select a mesh cell and read the field values attached to it. A control can also update several views together, so you can see a detail in one view and locate it in another.

## Try two 3D widgets in your browser

Use the **slicing plane** to cut through a knee scan at an angle. Switch to the **clipping box** to expose parts of an engine casting and its internal passages. The controls in both views are native VTK widgets compiled to WebAssembly. [Plane widget reference](https://vtk.org/doc/nightly/html/classvtkImplicitPlaneWidget2.html) · [Box widget reference](https://vtk.org/doc/nightly/html/classvtkBoxWidget2.html)

<WidgetExamples />

The slicing plane determines where VTK resamples the scan. Each face of the box defines a clipping plane that keeps the geometry inside the box.

## Follow a slice through the knee

Open the scan and move **Slice position**. The grayscale view shows the selected cross-section. The 3D view cuts the joint at the same location, so you can see where that section lies between the bones. Turn off **Clip the 3D view** to see the whole joint while moving through the slices.

<KneeExample />

Both views use the same image data. One slider sets the displayed slice and moves the clipping plane to the corresponding physical position. Dragging to rotate the 3D view changes the camera while preserving the selected slice. [See how the scan is rendered](/showcases/knee)

## 3D widgets

Widgets give users handles they can move in the scene. A **plane** can position a slice or clip a model. A **box** or **sphere** can set the region where a filter runs. A **line** or **spline** can define where to sample a field. Applications can use the same widget events to update a filter, a measurement, or an annotation. [VTK widget reference](https://vtk.org/doc/nightly/html/classvtkAbstractWidget.html)

### Move a slice directly in Python

This desktop example uses the same knee dataset as the browser viewer. Drag the plane to move the section and drag its normal handle to tilt it. The scientific view draws the scan outline and places the widget around it. As you drag, the widget passes its plane to `vtkImageResliceMapper`, which updates the grayscale section. [Plane widget reference](https://vtk.org/doc/nightly/html/classvtkImplicitPlaneWidget2.html) · [Image reslice mapper](https://vtk.org/doc/nightly/html/classvtkImageResliceMapper.html)

<a :href="withBase('/examples/knee-slice-widget.py')" download>Download the Python script</a> · <a :href="withBase('/whats-new/knee-scan.vti')" download>Download the knee scan (.vti)</a>

Run in a [VTK 10 Python environment](/getting-started/python#installation).

```bash
python knee-slice-widget.py knee-scan.vti
```

<<< @/public/examples/knee-slice-widget.py#interaction{python}

## Picking and selection {#picking}

**Pick an object** to select a part in an assembly. **Pick a point or cell** to inspect a data value at a specific location. For instance, a click on a finite-element surface can identify the rendered cell and the position of the hit for a stress readout. **Select an area** to collect visible points or cells within a screen rectangle and highlight them in another view. [Cell picking](https://vtk.org/doc/nightly/html/classvtkCellPicker.html) · [Hardware selection](https://vtk.org/doc/nightly/html/classvtkHardwareSelector.html)

## Interactor styles

An interactor style maps input events to actions. The trackball camera style gives a 3D scene rotation, pan, and zoom. An image style is suited to inspecting a slice, with controls for brightness and contrast through window and level. Applications can customize the bindings and use interaction events to keep related views in sync. For example, a CFD viewer could update a slice while you drag a plane, then calculate a more expensive integral when you release it. [Trackball camera controls](https://vtk.org/doc/nightly/html/classvtkInteractorStyleTrackballCamera.html) · [Try an interactive flow measurement](/features/filters#measure-reverse-flow-ahead-of-a-fin)

## Desktop and browser applications {#integration}

On the desktop, a Qt application can embed a VTK view alongside its own controls. In the browser, VTK.wasm can handle interaction and rendering on the client, as the knee example does. Trame apps can also render on a server and send the resulting images to the browser, which is useful when the full dataset already lives on a remote machine. [VTK’s Qt widget](https://vtk.org/doc/nightly/html/classQVTKOpenGLNativeWidget.html) · [VTK.wasm](/whats-new/#webassembly) · [Trame](/ecosystem/trame)
