---
aside: false
pageClass: rendering-page
description: Explore the VTK X WebGPU renderer on desktop and in the browser, from physically based materials and depth-ordered transparency to overlapping volumes.
---

<script setup>
import { withBase } from 'vitepress'
import EngineExample from '../.vitepress/theme/EngineExample.vue'
</script>

# Rendering

**WebGPU is the centerpiece of rendering in VTK X.** OpenGL drew VTK’s pictures for decades, but the platforms have moved on: Apple deprecated it in 2018, and new GPU features arrive first in Metal, Vulkan and Direct3D 12. WebGPU is one modern API over all three, and browsers ship it too. The new renderer uses graphics and compute passes on the GPU to draw scientific surfaces and volumes. On desktop, WebGPU can target **Metal on macOS**, **Vulkan on Linux**, and **Direct3D 12 on Windows** through Dawn. In compatible browsers, VTK.wasm uses the browser’s WebGPU implementation. The same VTK scene concepts apply in both environments. [VTK WebGPU documentation](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html) · [Native graphics API defaults](https://docs.vtk.org/en/latest/release_details/9.4/add-graphics-backend-preference-for-webgpu-rendering.html)

[Explore the WebGPU example gallery](/gallery/webgpu) to change materials and lighting in live scenes, or compare how several transparency techniques draw the same geometry. The [views gallery](/gallery/views) shows scientific views drawing real data with WebGPU.

The Python examples on this page run with VTK’s preview wheels. [Set up WebGPU in Python](#webgpu-in-python)

## See inside an engine casting {#webgpu-transparency}

<div class="news-example">
<div>

The violet casing and green passages come from a CT scan of an engine cylinder head. Rotate the casting in the WebGPU viewer and watch the passages move behind different walls as the viewing angle changes.

Several transparent surfaces can cover the same pixel. VTK’s **deep framebuffer** stores multiple fragments at each pixel in one geometry pass. A second pass sorts the retained fragments by depth before blending them, so the layers appear in the right order from the current viewpoint. [See the transparency comparisons](https://www.kitware.com/better-transparency-with-vtk-and-webgpu/)

</div>

<EngineExample />

</div>

### Measure the cost of transparency

Kitware compared the same geometry, colors, camera, and lighting across all three methods. These are median completed-frame times at 1,000 × 800 pixels on an Apple M4 Pro.

| Scene | Triangles | WebGPU deep framebuffer | OpenGL depth peeling | OpenGL weighted blending |
| --- | ---: | ---: | ---: | ---: |
| Boston Teapot | 573,892 | **2.9 ms** | 21.0 ms | 2.3 ms |
| Engine casting | 723,952 | **4.8 ms** | 26.2 ms | 2.9 ms |
| Bonsai | 1,100,146 | **4.3 ms** | 31.9 ms | 1.7 ms |
| Deep Water Impact | 1,574,252 | **5.4 ms** | 40.8 ms | 2.2 ms |

Depth peeling resolves layers over successive rendering passes. Weighted blending is faster in these tests and approximates how overlapping surfaces contribute to the final color. The WebGPU comparison retains up to 16 fragments per pixel. [Kitware transparency benchmark](https://www.kitware.com/better-transparency-with-vtk-and-webgpu/#performance)

### Check that no layer is missing {#transparency-layers}

The renderer blends the 16 nearest fragments in each pixel by default. You can set the limit from 1 to 64. `RenderWithCheckedDeepFramebuffer()` waits for the GPU and reports whether the frame kept every fragment, which is worth knowing before you publish a picture of a dense assembly.

<<< @/public/examples/webgpu-transparency.py#layers{python}

For the engine, the script stops at 32 layers. The limit matters much less than that suggests, because the farthest layers add little color. From this viewpoint, the default of 16 changed 67 of the picture’s 1.47 million pixels, each by one level out of 255. A limit of 4 changed about 262,000 pixels, by up to 31 levels.

<a :href="withBase('/examples/webgpu-transparency.py')" download>Download the Python script</a> · <a :href="withBase('/whats-new/engine-casing.vtp')" download>Casing (1.7 MB)</a> · <a :href="withBase('/whats-new/engine-passages.vtp')" download>Passages (0.2 MB)</a>

```bash
python webgpu-transparency.py engine-casing.vtp engine-passages.vtp
```

Fragments live in a pool of GPU memory that starts with room for an average of 8 layers per pixel and grows when a frame needs more. `deep_framebuffer_maximum_memory_in_bytes` puts a ceiling on it. [Transparency controls](https://vtk.org/doc/nightly/html/classvtkWebGPURenderer.html)

## Tell the parts apart by material {#materials}

<div class="news-example">
<div>

A cutaway is easier to read when the metal looks like metal. This one gives the engine casing the look of rough cast aluminum. The passages get a green base under a smooth clear coat, like enamel.

Physically based materials take their appearance from what surrounds them. The script builds its own surroundings, an image with three soft boxes, so it needs no lighting file. To use a photographed environment, read an HDR image with `vtkHDRReader` instead.

</div>
<div>

![An engine casting cut in half. The gray metal reflects soft light from its curved channels. Glossy green passages stand out against the flat cut face.](/capabilities/webgpu-materials.webp)

*The same meshes as the viewer above, cut through the middle and seen from below. All the light comes from the environment image.*

</div>
</div>

<<< @/public/examples/webgpu-materials.py#materials{python}

WebGPU supports base color, metallic, roughness, occlusion, normal and emissive textures, along with clear coat and anisotropy. To see why a material looks wrong, set the renderer’s `pbr_debug_view` to show one ingredient, such as the normals or the roughness, in place of the shaded result.

<a :href="withBase('/examples/webgpu-materials.py')" download>Download the Python script</a>, which uses the same casing and passages. [Physically based rendering with WebGPU](https://www.kitware.com/coming-soon-in-vtk-10-physically-based-rendering-with-webgpu/) · [How VTK shades these materials](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/doc/webgpu-pbr-dev.html)

```bash
python webgpu-materials.py engine-casing.vtp engine-passages.vtp
```

## Overlap several volumes {#volume-rendering}

<div class="news-example">
<div>

Ray casting samples a 3D grid along each viewing ray. Transfer functions turn the samples into color and opacity, revealing structures inside a scan or a simulated field.

This scene holds three volumes: a CT scan, a heart and an aorta. Each has its own grid, spacing and transfer function. The WebGPU mapper samples all three together along every ray, so ribs, heart and aorta hide one another correctly wherever they overlap. Run the script with `--reverse` to add them in the opposite order. The image comes out the same.

</div>
<div>

![A CT scan of a torso rendered as a volume. A red heart and a yellow aorta sit inside the rib cage, with ribs passing in front of them.](/capabilities/webgpu-overlapping-volumes.webp)

*Data: TotalSegmentator 2.0.1, Wasserthal et al., CC BY 4.0. The heart and aorta masks were smoothed for display.*

</div>
</div>

<<< @/public/examples/webgpu-overlapping-volumes.py#volumes{python}

<a :href="withBase('/examples/webgpu-overlapping-volumes.py')" download>Download the Python script</a>. It fetches 7.8 MB of data the first time it runs.

```bash
python webgpu-overlapping-volumes.py
```

The mapper skips regions that the transfer functions make fully transparent. It keeps the data in a bounded pool of blocks on the GPU, and readers that support reading subregions can supply those blocks on demand, so a volume doesn’t have to fit in GPU memory. Volumes and translucent surfaces aren’t yet blended together in depth order. [How VTK renders volumes with WebGPU](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/VolumeWebGPU/README.html) · [Two mantle fields in one view](/gallery/views)

## More of the WebGPU renderer {#more-webgpu}

- **Skip what’s hidden.** In a large assembly, the parts facing the camera may hide hundreds of components behind them. The occlusion culler tests objects against the depth buffer on the GPU and doesn’t draw the hidden ones. [How WebGPU occlusion culling works](https://docs.vtk.org/en/latest/release_details/9.4/webgpu-occlusion-culler.html)
- **Slice an image at any angle.** `vtkImageResliceMapper` uploads the image once and computes the slice on the GPU, so moving the plane or changing the window and level no longer resamples the image on the CPU. [Image reslice mapper](https://vtk.org/doc/nightly/html/classvtkImageResliceMapper.html)
- **Pick points and cells.** `vtkHardwareSelector` works with WebGPU, including on composite datasets. [Picking and selection](/features/interaction#picking)
- **Finish the image.** FXAA smooths edges, `vtkToneMappingPass` maps bright lighting to the display, and `vtkHexagonalBokehBlurPass` adds depth of field. They use the same classes as the OpenGL renderer. [Tone mapping](https://vtk.org/doc/nightly/html/classvtkToneMappingPass.html) · [Depth of field](https://vtk.org/doc/nightly/html/classvtkHexagonalBokehBlurPass.html)
- **View in stereo.** Anaglyph, interlaced, checkerboard and split-screen modes are composed on the GPU.
- **Embed in Qt.** `QVTKWebGPUWidget` places a WebGPU view in a Qt window beside ordinary widgets. [WebGPU in a Qt application](https://www.kitware.com/embedding-next-gen-graphics-vtks-hardware-windows-webgpu-and-qvtkwebgpuwidget/)

## Use WebGPU in an application

OpenGL is still the default when both renderers are available, so ask for WebGPU before you create any VTK objects. VTK loads a WebGPU implementation, such as Dawn or wgpu-native, when it starts rendering, so the same VTK build can run against either. If none is found, the application can fall back to OpenGL.

### Python {#webgpu-in-python}

VTK’s preview wheels include the WebGPU renderer and install Dawn alongside it. On a Mac, WebGPU needs macOS 12 or later. [Install the preview](/download/#python) · [Python wheels](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html)

```python
from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU,OpenGL")

import vtkmodules.vtkRenderingWebGPU
import vtkmodules.vtkRenderingVolumeWebGPU  # for volumes
```

To switch a script that already imports those modules without editing it, set the preference in the environment. This works for the programs in the [views gallery](/gallery/views#examples).

```sh
VTK_FACTORY_PREFER="RenderingBackend=WebGPU" python my-script.py
```

### C++ {#webgpu-in-cpp}

Build VTK with `VTK_ENABLE_WEBGPU=ON` and link with `VTK::RenderingWebGPU`. Add `VTK::RenderingVolumeWebGPU` to draw volumes and `VTK::RenderingImageWebGPU` for image slices. Dawn isn’t needed to build VTK. Point `VTK_WEBGPU_LIBRARY` at a WebGPU library if VTK doesn’t find one when the program runs. [WebGPU build and backend selection](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html) · [VTK build settings](https://docs.vtk.org/en/latest/build_instructions/build_settings.html)

```sh
VTK_FACTORY_PREFER="RenderingBackend=WebGPU" ./my-vtk-application
```

### Browser {#webgpu-in-a-browser}

Load a VTK.wasm build with WebGPU support. Available rendering features depend on the VTK build, browser, and GPU adapter. [Load VTK.wasm with WebGPU](https://kitware.github.io/vtk-wasm/guide/js/loading.html)

### Machines without a display or a GPU {#webgpu-offscreen}

Set `off_screen_rendering` on the render window to draw without a display, as the examples above do. On a machine with no GPU, such as a test server, VTK can ask for a software adapter that renders on the CPU. Dawn’s is SwiftShader, a separate library that the wheels don’t include. [WebGPU configuration](https://vtk.org/doc/nightly/html/classvtkWebGPUConfiguration.html)

```sh
VTK_WEBGPU_BACKEND=vulkan VTK_WEBGPU_FORCE_FALLBACK_ADAPTER=1 python my-script.py
```

## In review for VTK X {#in-review}

These changes are open merge requests as of December 24, 2026. They aren’t in the preview wheels, and details may change before they’re merged.

| Feature | What it adds | Merge request |
| --- | --- | --- |
| Shadows | Shadows from directional lights and spotlights through `vtkRenderer`’s existing `UseShadows` setting. Translucent parts cast tinted shadows. | [!14228](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14228) |
| Ambient occlusion | `vtkSSAOPass` and `UseSSAO` darken the creases and contact areas of opaque surfaces. | [!14279](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14279) |
| Volumetric scattering | Light is absorbed and scattered on its way through a volume, so volumes cast shadows on themselves and on each other. | [!14269](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14269) |
| Faster overlapping volumes | A three-volume chest scene drops from 10.7 ms to 5.7 ms per frame with identical images. | [!14280](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14280) |
| Shared textures | A render window draws directly into a texture owned by another graphics API, with no copy after each frame. | [!14296](https://gitlab.kitware.com/vtk/vtk/-/merge_requests/14296) |

## OpenGL rendering

VTK’s OpenGL backend supports scalar coloring, physically based materials, surface transparency, and GPU volume ray casting. It also supports offscreen rendering for batch pipelines. On supported systems, EGL or OSMesa can provide an OpenGL context without a desktop display. [OpenGL runtime settings](https://docs.vtk.org/en/latest/advanced/runtime_settings.html)

Choose OpenGL if you need one of these, which WebGPU doesn’t draw yet:

- Gaussian splats for points, molecules, or contour lines with labels, from `vtkPointGaussianMapper`, `vtkMoleculeMapper` and `vtkLabeledContourMapper`
- Volumes on rectilinear grids
- 3D charts from `vtkChartXYZ`
- Vector export to PDF or SVG with GL2PS
- OpenXR headsets and quad-buffer stereo

The knee showcase renders the Visible Woman scan. Its Python script shows how to set up the transfer functions, light the volume, position the camera, and save a PNG. [Render the knee in Python](/showcases/knee#render-the-scan-in-python) · [GL2PS export](https://vtk.org/doc/nightly/html/classvtkOpenGLGL2PSExporter.html)

### Ray tracing

Applications built with VTK’s OSPRay integration can use ray tracing or path tracing for effects such as shadows and ambient occlusion. This is available through the optional ray-tracing module. [VTK OSPRay render pass](https://vtk.org/doc/nightly/html/classvtkOSPRayPass.html)

### Distributed rendering and stereo {#additional-capabilities}

For a distributed simulation, each rank can render its portion of the data and contribute its image to the final frame. VTK also supports stereo views and OpenXR applications through its rendering modules. [Parallel processing](/features/parallel) · [VTK OpenXR](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/OpenXR/README.html)
