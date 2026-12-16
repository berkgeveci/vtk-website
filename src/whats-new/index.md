---
description: Explore WebGPU rendering, scientific views and representations, Pythonic VTK, WebAssembly and GPU processing with Tack in VTK X (version 10).
aside: false
pageClass: whats-new-page
---

<script setup>
import { withBase } from 'vitepress'
import EngineExample from '../.vitepress/theme/EngineExample.vue'
import KneeExample from '../.vitepress/theme/KneeExample.vue'
</script>

# What’s new in VTK X {#what-s-new-in-vtk}

WebGPU rendering is the headline feature of VTK X (version 10). Scientific views and representations simplify scene setup in C++ and Python. The Python API connects filters with `>>`, VTK.wasm runs compiled pipelines in the browser, and Tack processes meshes on the GPU.

[WebGPU](#web-rendering) · [Views and representations](#views-and-representations) · [Pythonic VTK](#pythonic-vtk) · [WebAssembly](#webassembly) · [Tack](#gpu-computing)

## WebGPU rendering {#web-rendering}

Explore a flight helmet under studio lighting, look through a scanned engine, or follow blood flow through an aneurysm. The [WebGPU example gallery](/gallery/webgpu) includes seven interactive scenes, full-resolution figures, and the programs that produced them.

**Modern graphics APIs.** VTK’s WebGPU backend can target Metal on macOS, Vulkan on Linux, and Direct3D 12 on Windows through Dawn. That gives VTK access to the graphics APIs supported by today’s GPU drivers and platform tools.

**The same backend on the web.** VTK.wasm can use the browser’s WebGPU implementation. Improvements to VTK’s renderer can carry over from a desktop application to a browser viewer, with feature support depending on the build and device.

**A new rendering implementation.** VTK’s WebGPU renderer organizes work into explicit graphics and compute passes that share GPU buffers and textures. VTK uses that design to test visibility on the GPU, composite translucent surfaces in depth order, and ray-cast structured volumes.

<div class="news-example">
<div>

### See inside an engine casting

Make the casing of a scanned engine translucent and the internal passages become visible. VTK’s WebGPU renderer collects translucent fragments in one geometry pass and composites them in depth order. The nearer surfaces obscure what’s behind them by the intended amount as the view changes.

In the engine benchmark on an Apple M4 Pro, the WebGPU deep framebuffer took **4.8 ms per frame**. OpenGL depth peeling, which also preserves layer order, took **26.2 ms**. OpenGL’s weighted blend took **2.9 ms** and approximated the layer ordering. These are timings for that scene and machine.

[See the engine images and benchmark](https://www.kitware.com/better-transparency-with-vtk-and-webgpu/) · [Build and configure WebGPU](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html)

</div>

<EngineExample />

</div>

## Views and representations {#views-and-representations}

VTK’s new `ViewsScivis` module brings the rendering objects for a scientific scene together. A **surface representation** connects a pipeline to a mapper, an actor and its material properties. A **view** supplies the renderer, camera, lighting, window and interaction. Add a second representation and both objects rotate together, while each keeps its own appearance.

In C++, connect a `vtkSurfaceRepresentation` to a filter’s output port and add it to a `vtkScivisView`. In Python, `shell = view.show(isosurface, color="ivory")` does both and returns the representation. Changing `shell.opacity` affects how the surface is drawn. Changing the contour value on the filter changes the mesh itself.

The [views gallery](/gallery/views) shows views on real data: a CT volume with organ surfaces, one color map shared across a turbine, grid axes, screen selection and overlapping volumes.

<div class="news-example">
<div>

### See a scalar field as a surface and a volume

The example generates a field and draws the surface where its value equals 200. To see how values vary throughout the image, keep the camera and outline in place and insert these lines before `view.Start()` in the script.

```python
shell.visibility = False
volume = view.show(field, "volume", scalar_opacity_unit_distance=1.5)
```

<a :href="withBase('/guide/examples/chapter-03/examples/wavelet_view.py')" download>Download the Python example</a> · [Build the scene in the User’s Guide](/guide/system-overview#views-and-representations)

</div>
<div>

![An ivory isosurface on the left and a translucent volume on the right, each inside the same blue outline.](../guide/figures/wavelet-surface-volume.webp)

*The blue box marks the image bounds. Both renderings use the same field and camera position.*

</div>
</div>

## Pythonic VTK {#pythonic-vtk}

VTK’s Python API lets you use NumPy alongside the toolkit’s mesh types and visualization algorithms. The examples here use the VTK 10 Python API.

- **Write a pipeline in the order it runs.** Configure a reader with `file_name=`, connect it to a filter with `reader >> filter`, and call the pipeline to get its result. You can also apply a single filter directly to a dataset.
- **Work with named fields in NumPy.** Read velocity through `mesh.point_data["U"]`, calculate speed with `np.linalg.norm`, and assign the result back as a field. Compatible arrays can share memory with NumPy, which matters when the field has millions of values.
- **Build meshes from arrays.** Pass the coordinate array as `points=` and give `vtkCellArray` the offsets and connectivity. The resulting VTK mesh can go straight into a filter or renderer.
- **Choose a field by its role.** Give a contour filter `input_arrays={"scalars": "Streamwise velocity"}` and a stream tracer `input_arrays={"vectors": "Velocity"}`. Both can work on the same mesh.
- **Display a pipeline.** Add an algorithm to a scientific view with `view.show(algorithm, color_array_name="Vorticity")`. The returned representation controls how the field is drawn.
- **Calculate with the mesh geometry.** `functions.gradient(mesh.point_data["pressure"])` uses the mesh’s geometry and connectivity to compute spatial gradients, including on unstructured grids.
- **Work across partitions.** A named field on a partitioned dataset can span multiple pieces. A reduction such as `parts.point_data["speed"].mean()` works across those pieces while the dataset keeps its partitions.

[Pythonic VTK in the User’s Guide](/guide/pythonic-vtk) · [Inspect and restore Python properties](/guide/system-overview#python) · [Math on meshes](https://www.kitware.com/math-on-meshes/)

<div class="news-example">
<div>

### See where flow reverses ahead of a fin {#blunt-fin-python}

As water approaches a blunt fin, some of it rolls back upstream along the plate. This center section from an OpenFOAM simulation cuts through the horseshoe vortex where it forms ahead of the fin.

The bundled section contains NumPy arrays for the coordinates, triangle connectivity, and velocity. The script builds a `vtkUnstructuredGrid` with triangle cells and computes vorticity from the velocity field on that mesh. A callable contour filter finds the reverse-flow boundary, and a `>>` pipeline traces streamlines from a second array of points and turns them into tubes for rendering.

</div>
<div>

![A cross section of water flowing left to right toward a fin. White streamlines curl just above the plate. A gold contour traces the upper edge of the reverse flow.](/whats-new/blunt-fin-flow.webp)

*Color shows how quickly the flow rotates in either direction. The white streamlines reveal the roll, and the gold contour marks where the streamwise velocity changes sign.*

</div>
</div>

<<< @/public/examples/blunt-fin-flow.py#analysis{python}

Download both files into the same directory and run the script to render the image. Move the seed points upstream or closer to the plate to see which paths reach the vortex.

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python blunt-fin-flow.py blunt-fin-section.npz
```

<a :href="withBase('/examples/blunt-fin-flow.py')" download>Download the Python script</a> · <a :href="withBase('/examples/blunt-fin-section.npz')" download>Download the section data (78 KB)</a> · [See the vortex in 3D](/showcases/fin)

[Read about Python’s dataset API](https://www.kitware.com/datasets-are-python-objects/) · [Browse more Pythonic examples](https://examples.vtk.org/site/PythonicAPI/) · [Learn how VTK pipelines work](https://book.vtk.org/en/latest/VTKBook/04Chapter4.html)

## VTK in the browser {#webassembly}

VTK.wasm compiles VTK’s C++ readers, filters, and renderers for the browser. You can run a visualization entirely on the client or send a scene from an application server and let the browser draw it. VTK.wasm offers WebGL and WebGPU rendering paths, with support depending on the build and browser.

The seven live scenes in the [WebGPU gallery](/gallery/webgpu) run this way: VTK.wasm draws them with the browser’s WebGPU implementation.

<div class="news-example">
<div>

### Follow a scan slice through the knee {#knee-scan}

Move the slice through the joint and watch the same cut move through the 3D volume. The grayscale slice shows the detail at the selected position. The cutaway shows where that detail sits between the thighbone and shinbone.

VTK.wasm reads the scan once in the browser, then updates the clipping plane and the slice from the same voxel data as you move the slider.

[Explore the knee showcase](/showcases/knee) · [Load VTK.wasm in your own app](https://kitware.github.io/vtk-wasm/guide/js/loading.html)

</div>

<KneeExample />

</div>

## GPU computing with Tack {#gpu-computing}

Tack runs mesh operations such as slicing, sampling, contouring, and gradient calculations on CPUs and supported GPUs. Its filters can sit inside a VTK pipeline, so VTK can read the solver files, Tack can process the fields, and VTK can render or write the result. Compatible stages can share array buffers.

The [Tack dataset gallery](/gallery/tack) shows those filters on real simulations: polyhedral OpenFOAM meshes, AMR hierarchies, octrees, MPI pieces and tracked particles.

<div class="news-example">
<div>

### Filter performance {#tack-performance}

Tack’s benchmark uses an unstructured mesh of **20 million hexahedra**. VTK and Tack use 28 CPU threads on an AMD EPYC 7453. The CUDA runs use an NVIDIA RTX 6000 Ada.

The mesh is already on the target device when timing starts. Tack’s times include building any additional connectivity the filter needs. The speedup compares Tack CUDA with VTK CPU.

[See Tack’s full benchmark and methodology](https://kitware.github.io/tack/latest/performance/#running-times)

</div>
<div class="tack-benchmark" role="region" aria-labelledby="tack-performance" tabindex="0">

| Filter | VTK CPU (ms) | Tack CPU (ms) | Tack CUDA (ms) | CUDA speedup |
| --- | ---: | ---: | ---: | ---: |
| Contour | 94.1 | 92.5 | 7.65 | **12.3×** |
| Slice | 122 | 102 | 7.43 | **16.4×** |
| Threshold | 630 | 199 | 7.43 | **84.8×** |
| Point gradient | 4,228 | 760 | 23.3 | **181×** |
| Cell gradient | 625 | 47.8 | 2.21 | **283×** |

</div>
</div>

<div class="news-example">
<div>

### See how flow changes around a duct bend

In Tack’s OpenFOAM example, VTK reads a simulation of flow through a square duct. Tack uses the velocity gradients to calculate the **Q-criterion** and slices the duct down the middle. The rendered slice shows where rotation dominates strain as the flow rounds the bend.

Try the CPU run or select CUDA on a supported setup. The interop guide explains which stages can share buffers and when a workflow transfers data between devices.

[Run the OpenFOAM example](https://github.com/Kitware/tack/blob/main/packages/tack-dataset/examples/51_vtk_openfoam.py) · [Read the VTK–Tack interop guide](https://kitware.github.io/tack/latest/visualization/vtk/) · [See the blunt-fin flow showcase](/showcases/fin)

</div>
<div>

![A slice through the simulated duct. The color changes sharply along the inside of the bend.](/whats-new/tack-square-bend.webp)

*The squareBend test case, colored by Q on the center slice. Tack computed the field on the CPU for this run, using the same example that offers a CUDA option.*

</div>
</div>

## Release details

For version-specific changes and requirements, see the release notes. To see another VTK X feature in action, compare how symmetric log scaling shows positive and negative values that span several orders of magnitude.

[Read the VTK release notes](https://docs.vtk.org/en/latest/release_details/index.html) · [See the symmetric log color-scaling example](https://www.kitware.com/coming-soon-in-vtk-10-symlog-color-scaling/)
