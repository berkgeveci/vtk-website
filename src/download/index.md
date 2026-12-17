# Get VTK

## Install the VTK X preview {#python}

Everything on this site is written for VTK X. Until it is released, install the preview: weekly wheels built from VTK’s development branch, with the scientific views, the new Python API and the lessons and galleries on this site.

```bash
python -m pip install --upgrade --pre --no-cache-dir --extra-index-url https://wheels.vtk.org vtk numpy
```

The preview’s version number contains `.dev`. Depending on your platform and Python version, pip may pick a stable release instead, so [check the installed version](/getting-started/python#installation). The wheels don’t include WebGPU rendering yet; to try it, [build VTK from source](https://docs.vtk.org/en/latest/build_instructions/index.html) with WebGPU enabled.

Explore WebGPU rendering and scientific views, or read through the first pipeline to see how VTK turns a knee scan into a surface. [What’s new in VTK X](/whats-new/) · [Write your first pipeline](/learn/first-pipeline) · [WebGPU example gallery](/gallery/webgpu)

## Install the stable release {#stable}

VTK 9.7 is the current release on PyPI. The examples on this site use VTK X, so many of them won’t run with it.

```bash
python -m pip install vtk numpy
```

**Try it on a flow simulation.** Sample a plane through the mesh and save the flow speed as a NumPy array. With VTK 9.7.2 and the supplied data, the script reports `15,268 of 17,808 samples lie in the fluid mesh`. [Get the script and mesh](/showcases/model-inputs#sample-the-mesh-in-python) · [Find a Python wheel for your platform](https://pypi.org/project/vtk/#files)

## Try VTK in your browser {#browser}

Open the interactive spring, rotate it, and move the slider from 3 to 24 sides to see how VTK builds a tube around a line. The example runs with VTK.wasm and needs no Python installation. [Try the spring](/learn/spring-tube)

For your own web application, use [VTK.wasm](https://kitware.github.io/vtk-wasm/) to run compiled VTK modules or [vtk.js](https://kitware.github.io/vtk-js/) to work in JavaScript.

## Source, data and offline documentation {#source-releases}

These archives are for **VTK 9.7.2**. Start with the source to build VTK. Choose the named data files to explore example datasets, or the data object stores to run VTK’s regression tests.

| Use | Download |
| --- | --- |
| Build VTK | [Source archive](https://vtk.org/files/release/9.7/VTK-9.7.2.tar.gz) · [Build instructions](https://docs.vtk.org/en/latest/build_instructions/index.html) |
| Browse datasets by filename | [Data files](https://vtk.org/files/release/9.7/VTKDataFiles-9.7.2.tar.gz) · [Large data files](https://vtk.org/files/release/9.7/VTKLargeDataFiles-9.7.2.tar.gz) |
| Run regression tests | [Test data](https://vtk.org/files/release/9.7/VTKData-9.7.2.tar.gz) · [Large test data](https://vtk.org/files/release/9.7/VTKLargeData-9.7.2.tar.gz) |
| Read the C++ API offline | [Doxygen HTML archive](https://vtk.org/files/release/9.7/vtkDocHtml-9.7.2.tar.gz) |

To verify a download, compare its SHA-256 checksum with the entry for that filename in the release manifest. [SHA-256 checksums for 9.7.2](https://vtk.org/files/release/9.7/v9.7.2-artifacts.json) · [All release archives](https://vtk.org/files/release/) · [Git tags](https://gitlab.kitware.com/vtk/vtk/-/tags)

For more ways to install, including wheels for headless machines, see VTK’s [wheel instructions](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html).
