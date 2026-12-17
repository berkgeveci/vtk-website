---
description: Explore the applications, language integrations, and deployment tools that build on VTK.
aside: false
pageClass: ecosystem-page
---

<script setup>
import { withBase } from 'vitepress'
</script>

# VTK ecosystem

Follow VTK from a simulation mesh to a medical image, a laser scan, or an ocean model. Explore what each project does with VTK and try it on real data.

[Featured workflows](#featured-workflows) · [Applications and research](#applications-and-research) · [Python tools](#python-tools) · [GPU computing](#gpu-computing) · [Web and deployment](#web-and-deployment) · [Language integrations](#language-integrations)

## Featured workflows

<div class="ecosystem-workflows">
  <article>
    <a :href="withBase('/ecosystem/paraview.html')" aria-labelledby="ecosystem-paraview">
      <img :src="withBase('/showcase/fin.webp')" width="1100" height="860" alt="Turquoise streamlines and an orange vortex surface wrap around the nose of a fin.">
      <h3 id="ecosystem-paraview">ParaView</h3>
    </a>
    <p>Trace where flow reverses ahead of a blunt fin in an OpenFOAM simulation.</p>
  </article>
  <article>
    <a :href="withBase('/ecosystem/slicer.html')" aria-labelledby="ecosystem-slicer">
      <img :src="withBase('/showcase/knee.webp')" width="1100" height="860" alt="An ivory volume rendering shows how the bones fit together at a knee joint.">
      <h3 id="ecosystem-slicer">3D Slicer</h3>
    </a>
    <p>Use a knee scan to connect a grayscale slice with a 3D view of the bones.</p>
  </article>
  <article>
    <a :href="withBase('/ecosystem/point-cloud-library.html')" aria-labelledby="ecosystem-pcl">
      <img :src="withBase('/ecosystem/pcl-terrain.webp')" width="1200" height="720" loading="lazy" alt="Two views of the same airborne laser scan show all returns and the ground-only reference points.">
      <h3 id="ecosystem-pcl">Point Cloud Library</h3>
    </a>
    <p>Compare an airborne laser scan with its ground-only reference to see which features sit above the terrain.</p>
  </article>
  <article>
    <a :href="withBase('/ecosystem/geovista.html')" aria-labelledby="ecosystem-geovista">
      <img :src="withBase('/ecosystem/geovista-wave-height.webp')" width="1200" height="720" loading="lazy" alt="Waves in the Southern Ocean are colored by height around Antarctica.">
      <h3 id="ecosystem-geovista">GeoVista</h3>
    </a>
    <p>Map wave height from WAVEWATCH III onto a global ocean mesh.</p>
  </article>
</div>

## Applications and research

<div class="ecosystem-directory">

- [**VisIt**](https://hpc.llnl.gov/software/visualization-software/visit) uses VTK in an interactive, parallel visualization application developed at Lawrence Livermore National Laboratory.
- [**FreeCAD FEM**](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_Workbench.md#menu-results) uses VTK filters to inspect finite-element results in the FEM workbench.
- [**VolView**](https://kitware.github.io/VolView/) uses vtk.js to render medical volumes and linked image slices in the browser.
- [**Tomviz**](https://tomviz.org/) builds on ParaView and VTK to reconstruct and analyze nanoscale materials from electron tomography.
- [**MITK**](https://docs.mitk.org/latest/) combines ITK image processing with VTK rendering and interaction in a framework for medical imaging applications.
- [**SimVascular**](https://simvascular.github.io/documentation/python_interface.html) uses VTK in workflows that turn medical images into vessel models and simulation meshes.

</div>

## Python tools

<div class="ecosystem-directory">

- [**PyVista**](/ecosystem/pyvista) wraps VTK’s data structures and filters for mesh analysis and interactive plotting.
- [**vedo**](/ecosystem/vedo) uses VTK to work with meshes, point clouds, and volumes, including animated scenes.
- [**Mayavi**](https://docs.enthought.com/mayavi/) uses its TVTK wrapper to build interactive visualization pipelines for scientific data.
- [**MNE-Python**](https://mne.tools/stable/generated/mne.viz.set_3d_backend.html) uses PyVistaQt in its desktop 3D backend to display brain surfaces, sensors, and estimated neural activity.
- [**PyAnsys DPF**](https://dpf.docs.pyansys.com/version/stable/introduction.html) uses VTK and PyVista to visualize finite-element meshes and results from Ansys files.
- [**DOLFINx**](https://docs.fenicsproject.org/dolfinx/main/python/demos/demo_pyvista.html) exposes finite-element meshes to PyVista for interactive plots of fields and deformations.

</div>

## GPU computing

<div class="ecosystem-directory">

- [**Tack**](/whats-new/#gpu-computing) brings CPU and GPU mesh processing into a VTK pipeline, from the same Python code on CUDA, HIP, Level Zero and Metal devices. [See it on real simulations](/gallery/tack).
- [**Viskores**](https://docs.vtk.org/en/latest/release_details/9.5/transition-from-vtkm-to-viskores.html) provides data-parallel algorithms used by VTK’s accelerator filters.

</div>

## Web and deployment

<div class="ecosystem-directory">

- [**VTK.wasm**](https://kitware.github.io/vtk-wasm/) runs compiled VTK C++ in the browser, drawing with WebGL or WebGPU. [Try the interactive knee viewer](/whats-new/#knee-scan) or the [live WebGPU scenes](/gallery/webgpu).
- [**vtk.js**](/ecosystem/vtk-js) is a JavaScript visualization library with browser-native rendering, interaction, and volume views.
- [**trame**](/ecosystem/trame) connects Python applications to a browser interface with support for local and remote rendering.

</div>

## Language integrations

VTK has a native C++ API and generated Python and Java bindings. The VTK.wasm JavaScript API also provides TypeScript types.

<div class="ecosystem-directory">

- [**ActiViz**](https://www.kitware.eu/activiz/) provides commercial .NET bindings for languages such as C# and F#, plus an integration for Unity.
- **Julia and Ruby** can call VTK’s Python API through their respective PyCall packages. **Clojure and Groovy** can use the Java bindings on the JVM. [See examples in all four languages](https://www.kitware.com/vtk-the-polyglot/).
- [**rvtk**](https://cran.r-project.org/package=rvtk) supplies headers and libraries so the C++ code in an R package can link against VTK.

</div>

### Exchange VTK files

Julia and Rust have packages for reading and writing VTK datasets. Go has a VTK XML writer. [WriteVTK.jl](https://juliavtk.github.io/WriteVTK.jl/stable/) · [ReadVTK.jl](https://juliavtk.github.io/ReadVTK.jl/stable/) · [Rust vtkio](https://docs.rs/vtkio/latest/vtkio/) · [Go govtk](https://github.com/MaxvdKolk/govtk)
