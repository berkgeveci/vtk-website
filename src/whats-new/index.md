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

VTK X (version 10) changes how VTK draws, how you build a scene, and how VTK feels from Python.

- A new **WebGPU renderer** runs on Metal, Vulkan and Direct3D 12, and the same renderer runs in the browser.
- **Scientific views** replace the page of renderer, mapper and actor setup that every VTK program used to start with.
- The **Python API** covers every VTK class, gives VTK arrays NumPy’s operators and functions, and writes pipelines in the order they run.
- **VTK.wasm** runs VTK’s C++ pipelines in a browser tab.
- **Tack** runs slicing, contouring and gradients on the GPU inside a VTK pipeline, up to hundreds of times faster than VTK on the CPU.

[WebGPU](#web-rendering) · [Views and representations](#views-and-representations) · [Pythonic VTK](#pythonic-vtk) · [WebAssembly](#webassembly) · [Tack](#gpu-computing)

## WebGPU rendering {#web-rendering}

OpenGL drew VTK’s pictures for decades, but the platforms have moved on: Apple deprecated OpenGL in 2018, and new GPU features now arrive first in Metal, Vulkan and Direct3D 12. WebGPU is one modern API over all three, and browsers ship the same API. VTK X adds a renderer built on it, so one rendering backend serves both desktop applications and web pages, and drawing and GPU compute share the same buffers.

Explore a flight helmet under studio lighting, look through a scanned engine, or follow blood flow through an aneurysm. The [WebGPU example gallery](/gallery/webgpu) has eleven interactive scenes, four of them volumes, with full-resolution figures and the programs that produced them.

**Native on every desktop.** Through Dawn, VTK’s WebGPU backend targets Metal on macOS, Vulkan on Linux and Direct3D 12 on Windows, the APIs that today’s GPU drivers and tools are built around.

**The same renderer on the web.** VTK.wasm can draw with the browser’s WebGPU, so an improvement to VTK’s renderer reaches browser viewers as well as desktop applications. Feature support depends on the build and device.

**Built around compute.** The renderer organizes each frame into graphics and compute passes that share GPU buffers and textures. VTK uses that to test visibility on the GPU, composite translucent surfaces in depth order, and ray-cast structured volumes.

**Ready for scientific scenes.** Surfaces, volumes, color maps, scalar bars and text overlays all draw on WebGPU through the new scientific views. The [views gallery](/gallery/views) was rendered with it.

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

Every VTK program that draws something starts by building the same scaffolding: a renderer, a render window, an interactor, lights, and a mapper and an actor for each dataset. The new `ViewsScivis` module is that scaffolding, already built.

In Python, `shell = view.show(isosurface, color="ivory")` turns a pipeline into a **representation**, adds it to the view and returns it. The representation’s own API is small, but its properties reach the actor, mapper and geometry filter behind it. Setting `shell.opacity` changes how the surface is drawn, while changing the contour value on the filter changes the mesh itself. A misspelled keyword raises an error instead of being silently ignored.

The **view** owns what its representations share: the camera and its standard directions, the lights, one color map and one scalar bar per array, selection on screen, screenshots and glTF export. The same classes work in C++: connect a `vtkSurfaceRepresentation` to a filter’s output port and add it to a `vtkScivisView`.

Views add no new kind of picture. They make what VTK already draws much quicker to reach. The [views gallery](/gallery/views) shows them on real data, with the view code under each figure: a CT volume with organ surfaces, one color map shared across a turbine, grid axes, screen selection and overlapping volumes.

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

Python is where most people meet VTK now, in scripts, notebooks and AI workflows, and VTK X’s Python API is built for them. It is generated from VTK’s own headers, so it covers every class and means exactly what the C++ API means. Decades of documentation, examples and forum answers still apply, and a class added to VTK next month gets its properties and keyword arguments the day it compiles. VTK’s arrays aren’t NumPy arrays, but they implement NumPy’s protocols: operators and NumPy functions work on them directly, whatever their memory layout, and each array knows which mesh it belongs to.

- **Write a pipeline in the order it runs.** Configure a reader with `file_name=`, connect it to a filter with `reader >> filter`, and call the pipeline to get its result. You can also apply a single filter directly to a dataset.
- **Work with named fields in NumPy.** Read velocity through `mesh.point_data["U"]`, calculate speed with `np.linalg.norm`, and assign the result back as a field. Compatible arrays can share memory with NumPy, which matters when the field has millions of values.
- **Build meshes from arrays.** Pass the coordinate array as `points=` and give `vtkCellArray` the offsets and connectivity. The resulting VTK mesh can go straight into a filter or renderer.
- **Choose a field by its role.** Give a contour filter `input_arrays={"scalars": "Streamwise velocity"}` and a stream tracer `input_arrays={"vectors": "Velocity"}`. Both can work on the same mesh.
- **Get errors that say what to type.** Settings take the names VTK uses in C++, as in `vtkGlyph3D(scale_mode="ScaleByVector")`, and a wrong value lists the valid ones.
- **Calculate with the mesh geometry.** `functions.gradient(mesh.point_data["pressure"])` uses the mesh’s geometry and connectivity to compute spatial gradients, including on unstructured grids.
- **Work across partitions.** A named field on a partitioned dataset can span multiple pieces. A reduction such as `parts.point_data["speed"].mean()` works across those pieces while the dataset keeps its partitions.
- **Hand data to the rest of the Python world.** Turn a dataset into a pandas or xarray object and back, and share arrays with PyTorch and other libraries through DLPack.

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

Putting a VTK visualization on the web used to mean porting it to JavaScript or streaming images from a server. VTK.wasm compiles VTK’s C++ readers, filters and renderers to WebAssembly, so the code that runs on the desktop runs in a browser tab. Run a visualization entirely on the client, or let an application server send the scene and have the browser draw it. VTK.wasm draws with WebGL or WebGPU, depending on the build and browser.

The live scenes in the [WebGPU gallery](/gallery/webgpu) run this way: VTK.wasm draws them with the browser’s WebGPU implementation.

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

Simulations increasingly run on GPUs, and their meshes keep growing. Tack, Kitware’s new Python-first GPU compute framework, brings mesh processing to the same hardware. Slicing, sampling, contouring, thresholding and gradients run from the same Python code on CPUs and on CUDA, HIP, Level Zero and Metal devices.

Tack’s filters sit inside a VTK pipeline: VTK reads the solver files, Tack processes the fields, and VTK renders or writes the result. Compatible stages share array buffers instead of copying them. Install it with `pip install tack-dataset`.

The [Tack dataset gallery](/gallery/tack) shows those filters on real simulations: polyhedral OpenFOAM meshes, AMR hierarchies, octrees, MPI pieces and tracked particles.

<div class="news-example">
<div>

### Filter performance {#tack-performance}

On one GPU, Tack computes point gradients on a 20-million-cell mesh **181 times faster** than VTK does on 28 CPU threads.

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

The release notes list every change and requirement in VTK X. One more feature to try: symmetric log color scaling shows values that cross zero and span several orders of magnitude on a single color bar.

[Read the VTK release notes](https://docs.vtk.org/en/latest/release_details/index.html) · [See the symmetric log color-scaling example](https://www.kitware.com/coming-soon-in-vtk-10-symlog-color-scaling/)
