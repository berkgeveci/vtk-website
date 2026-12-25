---
aside: false
pageClass: rendering-page
description: Change how VTK's WebGPU renderer draws surfaces and volumes with short, type-checked Slang shaders, from per-pixel contour lines to a spherical cutaway.
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Custom shaders with Slang

Sometimes the picture you need isn’t one of VTK’s options. You may want contour lines that stay crisp when you zoom in, or a cutaway shaped like a sphere instead of a plane. With VTK X’s WebGPU renderer, you can write that step as a few lines of [Slang](https://shader-slang.org), a shading language that looks like HLSL, and VTK does the rest of the drawing as usual.

VTK’s OpenGL renderer customizes shaders by replacing strings in its source, which can break when that source changes. A Slang customization is a type that fills in named methods, so the compiler checks it and VTK’s own shader can change around it.

Slang support is in VTK’s development branch and needs a [build with Slang turned on](#build). The preview wheels don’t include it.

## Draw contour lines in the shader {#contours}

<div class="news-example">
<div>

This terrain of Mount St. Helens has one point every 30 meters. The brown lines aren’t part of the mesh. For each pixel, the shader works out how far the surface is from the nearest multiple of 50 meters and colors the pixel brown when it’s close enough.

Measuring that distance in pixels keeps the lines the same width on steep and gentle slopes, and at any zoom.

</div>
<div>

![Mount St. Helens seen from the north. Thin brown contour lines wrap around the crater, the lava dome inside it and the ridges on either side.](/capabilities/slang-contour-lines.webp)

*Contours every 50 meters, evaluated per pixel. The elevations are the crater section used on the [charts page](/features/charts).*

</div>
</div>

The type implements `IShaderHooks` and overrides `color()`, which runs before lighting. The contours are therefore shaded with the terrain.

<<< @/public/examples/slang-contour-lines.py#shader{hlsl}

Give the module to the actor’s shader property and choose the type. The fields of the type become parameters that you set by name.

<<< @/public/examples/slang-contour-lines.py#actor{python}

Set `hooks.interval` again and render to change the spacing. VTK updates the value without compiling the shader again, so a slider can drive it.

<a :href="withBase('/examples/slang-contour-lines.py')" download>Download the Python script</a> · <a :href="withBase('/examples/st-helens-crater.vti')" download>Download the crater elevation grid (.vti)</a>

```bash
python slang-contour-lines.py st-helens-crater.vti --interval 100
```

## Carve a sphere out of a volume {#cutaway}

<div class="news-example">
<div>

This is a simulation of magnetic reconnection, in which a sheet of electric current breaks up into twisted tubes called flux ropes. A clipping plane would cut away everything on one side of it. To look into one rope and keep the rest of the scene, the shader leaves out every sample inside a sphere. The cut shows the layers wound around the rope’s core.

`IVolumeShaderHooks` does for volumes what `IShaderHooks` does for surfaces. Here `clip()` decides which samples to keep, and `color()` adds a pale tint just behind the cut, so its edge stands out.

</div>
<div>

![A volume rendering of three long blue tubes joined by a rippled sheet. A round cutaway in the far tube, outlined in white, exposes gold layers around a dark blue core.](/capabilities/slang-volume-cutaway.webp)

*A sphere with a radius of 100 grid cells, removed from a 512³ simulation drawn at a third of its resolution. Colors follow the logarithm of the data values. Data: Bill Daughton (LANL) and Berk Geveci (Kitware), from Open SciVis Datasets. [Guo et al., 2014](https://doi.org/10.1103/PhysRevLett.113.155005).*

</div>
</div>

<<< @/public/examples/slang-volume-cutaway.py#shader{hlsl}

<<< @/public/examples/slang-volume-cutaway.py#volume{python}

<a :href="withBase('/examples/slang-volume-cutaway.py')" download>Download the Python script</a>

The script needs NumPy, and it downloads the volume (2.9 MB) the first time it runs.

```bash
python slang-volume-cutaway.py --radius 80
```

## Choose a method to override {#hooks}

Override only the methods you need. The others leave VTK’s result alone.

| To change | Surfaces: `IShaderHooks` | Volumes: `IVolumeShaderHooks` |
| --- | --- | --- |
| Where the points are | `vertex()`, `position()` | |
| What to leave out | `clip()` | `clip()` |
| Color before lighting | `color()` | `color()`, after the color transfer function |
| Opacity | `color()` | `opacity()`, after the opacity transfer function |
| Normals | `normal()` | |
| Color after lighting | `lit()` | `lit()` |
| The final value | `output()` | `output()`, once per ray |

For surfaces, you can also replace a whole step. `IMaterial` supplies the material, `ILightingModel` computes the lighting, and `INormalModifier`, `IVertexModifier` and `ISurfaceOutput` cover the steps around them. VTK’s source includes a C++ example that swaps in a toon lighting model. [Custom shading example](https://gitlab.kitware.com/vtk/vtk/-/tree/master/Examples/Slang/Cxx/CustomShading)

A shader can read more than numbers. `SetSlangTexture()` gives it a texture, and `SetSlangBuffer()` gives it a VTK data array, so it can evaluate a field at each pixel instead of blending colors between points. To build controls for a shader, call `GetSlangParameterSchema()` on the actor after the first render. It returns the names and types of the parameters as JSON. [Shader property reference](https://vtk.org/doc/nightly/html/classvtkWebGPUShaderProperty.html)

## Try it in your browser {#playground}

The interfaces come from [SlangKit](https://github.com/sankhesh/SlangKit), the open source library that compiles these shaders for VTK. Its playground runs in the browser with no installation. Edit a hook and see the result on a surface or a volume before you try it in VTK. [Open the SlangKit playground](https://sankhesh.github.io/SlangKit/)

## Build VTK with Slang {#build}

Get SlangKit from its [releases](https://github.com/sankhesh/SlangKit/releases) or build it from source, then point VTK at it.

```sh
cmake -S vtk -B vtk-build -G Ninja \
  -DVTK_ENABLE_WEBGPU=ON \
  -DVTK_USE_SLANG=ON \
  -DVTK_WRAP_PYTHON=ON \
  -DSlangKit_DIR="$HOME/slangkit/lib/cmake/SlangKit"
cmake --build vtk-build
```

VTK looks for a WebGPU library such as Dawn when the program runs. If it doesn’t find one, set `VTK_WEBGPU_LIBRARY` to the library’s path. [WebGPU build instructions](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html)

## What to know before you start {#limits}

- **Physically based materials** still use VTK’s built-in shaders. On an actor with PBR shading, VTK logs a warning and leaves out the hooks.
- **One type draws all the volumes in a renderer.** Use `VolumeSample::volume` to tell them apart.
- **Transparent regions of a volume are skipped** before any hook runs, so `opacity()` can’t bring back what the transfer function hides.
- **VTK.wasm** doesn’t support these customizations yet.
- **If a shader doesn’t compile,** VTK logs the compiler’s message, with the line it points to, and draws with its default shading. A VTK built without Slang says so and does the same.
- **SlangKit is at version 0.1**, and its interfaces may change before 1.0.

Several extensions are in review as of December 24, 2026. One would let hooks work on physically based actors and compile VTK’s own surface shaders when VTK is built ([!14290](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14290)). Two others would add hooks for shadows ([!14228](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14228)) and for light scattered inside a volume ([!14269](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14269)).
