---
title: VTK and trame gallery
description: Move streamline seeds in a wind tunnel, inspect medical image slices, and compare browser and server rendering with VTK and trame.
---

<script setup>
import { withBase } from 'vitepress'
import TrameExhibits from '../.vitepress/theme/TrameExhibits.vue'
</script>

# VTK and trame gallery

A trame application connects browser controls to a VTK pipeline in Python. In these examples, the control might be a line you drag through a flow field, a slice you scroll through a scan, or a switch that moves rendering between the browser and the server.

## Explore five VTK pipelines

Watch each pipeline in action or download its Python example and data. To run an individual example, extract its ZIP and run `uv run app.py` in the extracted folder. Each uses trame 4 and a VTK preview build.

<TrameExhibits />

<a :href="withBase('/gallery/trame/exhibits.zip')" download>Download all five exhibits, datasets and the turbine notebook (ZIP)</a>

## Trace the airflow around a motorcycle

<video controls playsinline preload="none" style="width: 100%" :poster="withBase('/gallery/trame/bike.jpg')" :src="withBase('/gallery/trame/bike.mp4')" aria-label="Demonstration of moving the streamline seeds around the motorcycle"></video>

Each streamline starts at a point on the seed line. Drag either end of the line in the 3D wind tunnel, or move it using the diagram beside the scene. The two controls follow one another, so you can use the diagram to place the seeds and then rotate the motorcycle to inspect the flow.

The Python application subclasses `TrameApp`. Its `@change("line_widget")` callback copies both endpoints into the VTK line source and requests a view update. The browser draws the new streamlines with `vtklocal.LocalView`. [Walk through the application](https://kitware.github.io/trame/examples/vtk/wasm.html) · [VTK.wasm widget guide](https://kitware.github.io/vtk-wasm/guide/trame/)

Run the example locally with uv. On first launch it downloads the motorcycle and wind-tunnel data.

```sh
uv run https://raw.githubusercontent.com/Kitware/trame/37c8535fcfef3d990e35e844a2fe3d00d1981814/examples/06_vtk/04_wasm/app.py
```

## Extract a knee surface in Jupyter {#jupyter}

<video controls playsinline preload="none" style="width: 100%" :poster="withBase('/gallery/trame/knee-jupyter.jpg')" aria-label="JupyterLab recording of extracting, rotating and updating a knee surface">
  <source :src="withBase('/gallery/trame/knee-jupyter.mp4')" type="video/mp4">
  <track kind="captions" srclang="en" label="English" :src="withBase('/gallery/trame/knee-jupyter.vtt')">
</video>

<a :href="withBase('/gallery/trame/knee-jupyter.mp4')" download>Download the JupyterLab recording (MP4)</a>

How much of the knee surface survives a higher intensity cutoff? The notebook reads a 3D scan and branches the pipeline. One branch extracts an isosurface. The other traces the bounds of the original image. Two representations in a single `vtkScivisView` let you rotate them together.

```python
surface = reader >> contour
view.show(surface, color="ivory")
view.show(reader >> vtkOutlineFilter(), color="steel_blue")
```

After importing the notebook’s bundled trame viewer, display the scientific view in one line:

```python
Viewer(view)
```

Rotate the knee, then raise the isovalue from 77.5 to 100 and call `view.Render()` in the next cell. The surface drops from 315,106 to 134,243 triangles. The fixed outline and camera angle make it easier to see where gaps opened.

<a :href="withBase('/learn/examples/knee-jupyter.zip')" download>Download the notebook, scan and viewer (ZIP)</a> · [Run the notebook with a VTK build that includes scientific views](/learn/jupyter#start-jupyterlab)

## Inspect a segmentation across slices

![The trame-slicer medical viewer shows colored segments in slice views alongside their three-dimensional shapes.](/gallery/trame/slicer.jpg)

In the trame-slicer medical viewer, scroll through a scan to see where a segment begins and ends. A 3D view shows how those contours fit together. The viewer combines 3D Slicer’s Python components with trame controls for painting a segment, adjusting the slice window and level, and rendering the volume. [Medical viewer and installation instructions](https://github.com/KitwareMedical/trame-slicer#getting-started) · [trame-slicer API](https://trame-slicer.readthedocs.io/)

## Switch renderers on the same scene

The local/remote example starts with one cone and one VTK render window. Rotate the cone in **Local**, switch to **Remote**, then change the resolution. Local mode uses `vtklocal.LocalView` to draw with VTK.wasm in the browser. Remote mode attaches the same render window to an `rca.RemoteControlledArea` and sends rendered images to the browser. The resolution slider updates the cone source in either mode. [Python source](https://github.com/Kitware/trame/blob/37c8535fcfef3d990e35e844a2fe3d00d1981814/examples/06_vtk/05_remote_local/demo.py) · [Remote rendering with trame-rca](https://github.com/Kitware/trame-rca)

```sh
uv run https://raw.githubusercontent.com/Kitware/trame/37c8535fcfef3d990e35e844a2fe3d00d1981814/examples/06_vtk/05_remote_local/demo.py
```

Video and screenshot courtesy of Kitware. [Original gallery media](https://github.com/Kitware/trame/tree/37c8535fcfef3d990e35e844a2fe3d00d1981814/docs/vitepress) · [License](https://github.com/Kitware/trame/blob/37c8535fcfef3d990e35e844a2fe3d00d1981814/LICENSE)
