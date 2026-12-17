---
aside: false
pageClass: rendering-page
description: Explore the VTK X WebGPU renderer on desktop and in the browser, from depth-ordered transparency to GPU volume rendering.
---

<script setup>
import EngineExample from '../.vitepress/theme/EngineExample.vue'
</script>

# Rendering

**WebGPU is the centerpiece of rendering in VTK X.** OpenGL drew VTK’s pictures for decades, but the platforms have moved on: Apple deprecated it in 2018, and new GPU features arrive first in Metal, Vulkan and Direct3D 12. WebGPU is one modern API over all three, and browsers ship it too. The new renderer uses graphics and compute passes on the GPU to draw scientific surfaces and volumes. On desktop, WebGPU can target **Metal on macOS**, **Vulkan on Linux**, and **Direct3D 12 on Windows** through Dawn. In compatible browsers, VTK.wasm uses the browser’s WebGPU implementation. The same VTK scene concepts apply in both environments. [VTK WebGPU documentation](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html) · [Native graphics API defaults](https://docs.vtk.org/en/latest/release_details/9.4/add-graphics-backend-preference-for-webgpu-rendering.html)

[Explore the WebGPU example gallery](/gallery/webgpu) to change materials and lighting in seven live scenes, or compare how several transparency techniques draw the same geometry. The [views gallery](/gallery/views) shows scientific views drawing real data with WebGPU.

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

| Scene | WebGPU deep framebuffer | OpenGL depth peeling | OpenGL weighted blending |
| --- | ---: | ---: | ---: |
| Engine casting | **4.8 ms** | 26.2 ms | 2.9 ms |
| Deep Water Impact | **5.4 ms** | 40.8 ms | 2.2 ms |

Depth peeling resolves layers over successive rendering passes. Weighted blending is faster in these tests and approximates how overlapping surfaces contribute to the final color. The WebGPU comparison retains up to 16 fragments per pixel. [Kitware transparency benchmark](https://www.kitware.com/better-transparency-with-vtk-and-webgpu/#performance)

## What WebGPU can do in a scientific scene

### 3D surface rendering

Color a finite-element mesh by stress or assign realistic material properties to a mechanical assembly. WebGPU maps point or cell data to color and supports physically based materials, including roughness, metallic response, and environment lighting. [WebGPU surface rendering](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html) · [Physically based materials](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/doc/webgpu-pbr-dev.html)

### GPU visibility tests

In a large assembly, the parts facing the camera may hide hundreds of components behind them. VTK’s WebGPU occlusion culler uses the depth buffer to test which objects are hidden and can skip drawing those objects. It updates the visibility test as the camera moves. [How WebGPU occlusion culling works](https://docs.vtk.org/en/latest/release_details/9.4/webgpu-occlusion-culler.html)

### Volume rendering

Ray casting samples a 3D grid along each viewing ray. Transfer functions turn the samples into color and opacity, revealing structures inside a scan or a simulated field. The WebGPU volume renderer can sample overlapping volumes together and skip regions that the transfer functions make fully transparent. It uses a bounded pool of volume blocks on the GPU. Data sources that support reading subregions can supply those blocks on demand. [How VTK renders volumes with WebGPU](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/VolumeWebGPU/README.html)

## Use WebGPU in an application

VTK loads a WebGPU implementation, such as Dawn or wgpu-native, when it starts rendering, so the same VTK build can run against either. If none is found, the application can fall back to OpenGL. The Python wheels don’t include WebGPU yet; for now, build VTK from source with WebGPU enabled. [Python wheels](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html)

For a C++ application, build VTK with `VTK_ENABLE_WEBGPU=ON` and link with `VTK::RenderingWebGPU`. If you link both renderers, select WebGPU before creating the scene. [WebGPU build and backend selection](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/WebGPU/README.html) · [VTK build settings](https://docs.vtk.org/en/latest/build_instructions/build_settings.html)

```sh
VTK_FACTORY_PREFER="RenderingBackend=WebGPU" ./my-vtk-application
```

For a browser application, load a VTK.wasm build with WebGPU support. Available rendering features depend on the VTK build, browser, and GPU adapter. [Load VTK.wasm with WebGPU](https://kitware.github.io/vtk-wasm/guide/js/loading.html)

## OpenGL rendering

VTK’s OpenGL backend supports scalar coloring, physically based materials, surface transparency, and GPU volume ray casting. It also supports offscreen rendering for batch pipelines. On supported systems, EGL or OSMesa can provide an OpenGL context without a desktop display. [OpenGL runtime settings](https://docs.vtk.org/en/latest/advanced/runtime_settings.html)

The knee showcase uses OpenGL to render the Visible Woman scan. Its Python script shows how to set up the transfer functions, light the volume, position the camera, and save a PNG. VTK also provides a GL2PS exporter for formats such as PDF and SVG. [Render the knee in Python](/showcases/knee#render-the-scan-in-python) · [GL2PS export](https://vtk.org/doc/nightly/html/classvtkOpenGLGL2PSExporter.html)

### Ray tracing

Applications built with VTK’s OSPRay integration can use ray tracing or path tracing for effects such as shadows and ambient occlusion. This is available through the optional ray-tracing module. [VTK OSPRay render pass](https://vtk.org/doc/nightly/html/classvtkOSPRayPass.html)

### Distributed rendering and stereo {#additional-capabilities}

For a distributed simulation, each rank can render its portion of the data and contribute its image to the final frame. VTK also supports stereo views and OpenXR applications through its rendering modules. [Parallel processing](/features/parallel) · [VTK OpenXR](https://docs.vtk.org/en/latest/modules/vtk-modules/Rendering/OpenXR/README.html)
