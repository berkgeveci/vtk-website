# Python compatibility for the January 2027 website release

The download checks ran December 9–13, 2026 on macOS arm64 with CPython 3.13.11. The table combines the original checks with the December 13 gallery rerun. The Python quick-start sphere and the Chapter 1 sphere-and-cutter scene rendered on both builds. The cutter produced geometry in the requested plane.

| Build tested | Downloadable scripts passing | Failing |
| --- | ---: | ---: |
| Public nightly wheel `9.7.20261206.dev0` | 84 | 42 |
| Local `pythonic-integration` builds with Boost Graph | 126 | 0 |

Each of the 88 Python scripts in the chapter ZIPs matched its source file. The table covers those scripts, 25 standalone Learn VTK scripts and 13 other website downloads. The Jupyter notebook and its viewer helper are tracked separately below. The original 126 downloads passed on the local build at `2ec0c76087`. The gallery rerun used integration revision [`afb41bbbb2`](https://gitlab.kitware.com/berkgeveci/vtk/-/tree/afb41bbbb2a434b114317deb1e4f91c1a90f1e8c). The [per-example results](python-example-results.csv) record the first observed failure for each script. A later failure may become visible after the first one is fixed.

### Learn gallery downloads

On December 13 the 24 Pythonic gallery scripts passed all 38 comparisons (24 defaults and 14 alternate settings). Each run checked printed results and applicable numerical or file outputs against the corresponding PyVista script. Graphical lessons also rendered offscreen. The checks include the 384 exported torus segments, the ordered streamline coordinates, the terrain CSV, and row IDs for an empty car selection. All 38 comparisons passed again on December 15. The landmark script also ran directly in a fresh Python process and predicted (0, 4, 7) with zero error.

The 15 lessons that specify a full camera pose now set `position`, `focal_point` and `view_up` by name in a single `camera.pose` assignment. The hill curvature, lake GPS and CT lens lessons define their color stops through `vtkColorTransferFunction(node_values=...)`. In 34 checks made when the named setters were introduced, the native eye position, focal point, view-up, clipping range, view angle, projection and parallel scale matched. For custom maps, all nodes, NaN colors and 17 evenly spaced RGB samples matched. The camera regression also rendered on WebGPU with Dawn.

The integration build returned the same colors for all 285 catalog names in renderer backgrounds, transfer-function nodes, and RGBA lookup-table entries. Byte alpha 64 read back as 64/255. The CT gallery script uses the name `White` for the high-intensity endpoint.

The spring now uses a fixed camera pose across side counts. The mesh connectivity, mesh quality, boundary edges and GPS track downloads take their cell connectivity directly from rows of point IDs.

### Open issues in downloadable examples

| First failure | Nightly | Local | What to verify before publication |
| --- | ---: | ---: | --- |
| Filter constructors reject `input_arrays` | 17 | 0 | Run the affected scripts with their named point, cell and vector inputs. In the Learn collection, the reversed-flow selection returned 308 cells covering 11.97 mm² and the stream tracer produced three circular arcs on the local build. The kitchen example should produce 20 lines at each seed height, reaching z = 1.21 and 2.49 respectively. For the beam, switching from mode 1 to mode 3 at scale 1.5 should change the free-end y displacement from +1.50 throughout to a range of −1.49 to +1.50. |
| Filter constructors reject `contour_values` | 7 | 0 | Run the two Chapter 5 cutter examples. Run `parallel-knee.py` on four MPI ranks with the supplied knee scan and check for 315,106 triangles in total. The nightly failed in `vtkFlyingEdges3D` with MPI and `mpi4py` installed. For the [labeled image](../src/learn/label-surfaces.md), check that `vtkDiscreteFlyingEdges3D` accepts both `contour_values` and the `scalars` input role. Its two shells should have x bounds [0.5, 3.5] and [6.5, 9.5]. The wheel-specific instructions on the lesson page rendered both shells with those bounds. On the frog volume, verify that tissues 13, 6 and 11 produce 741,028, 30,396 and 44,932 triangles. |
| Surface representations reject `color_array_name` | 4 | 0 | Render Chapter 5’s `python_source.py`, `python_filter.py` and `vis_quad.py` with their named color arrays. On the protein, verify direct RGB coloring for both atom positions and ribbons. |
| Color transfer function rejects `node_values` | 1 | 0 | The hills lesson stops at the constructor. Check the hill’s diverging curvature and sequential elevation maps, including the gray NaN boundary. The GPS track has stops at the start, half the elapsed time and the finish. The CT lens also uses grayscale nodes after its contour step. |
| Camera accepts `pose` without updating the native camera | 5 | 0 | The Armadillo, horse path, pine root, point load and spring scripts can render from the wrong direction. Read `GetPosition()`, `GetFocalPoint()` and `GetViewUp()` immediately after the assignment, before fitting the scene. |
| Polygonal mesh rejects rows of point IDs | 4 | 0 | The December 6 wheel stops at `polys` in mesh connectivity, mesh quality and boundary edges, and at `lines` in the GPS track. Check the two region sizes (2 and 1), element ID 108, the three open boundary edges, and a single 760-point polyline. |
| Plane widget ignores property assignments | 1 | 0 | The nightly opens the knee example with the native plane at the origin and plane drawing enabled. Check that it starts at the scan center (74.469, 89.2905, 100) with plane drawing disabled and that moving the widget updates the image slice. The same API appears in Chapter 13. [Repeatable widget test](../scripts/check-plane-widget.py) |
| Public wheel lacks the optional Boost graph wrappers | 3 | 0 | Check whether the January wheel supplies `vtkInfovisBoostGraphAlgorithms`. The [Chapter 8 build instructions](../src/guide/info-vis.md#84-graph-algorithms) give the CMake option for a source build. |

**Visual Learn examples.** The Armadillo and pine-root defaults rendered on both builds before adopting `camera.pose`. The local build rendered all six new examples, including the atom and ribbon views, two seed heights and the isolated frog organs. At 64³, 128³ and 192³ the Armadillo reconstruction produced 21,783, 79,476 and 175,072 polygons. At absolute errors 0.0005, 0.05 and 0.5 the pine root retained 227,750, 84,931 and 42,834 triangles. The horse path and point-load measurements agreed on both builds. The 228-vertex hoof-to-hoof path was 1.85 times the direct distance. Moving from slice 3 to slice 0 reduced maximum effective stress from 2.547 to 0.102. All measurements used the data linked in the lessons.

**Interactive Learn lessons.** Before adopting `camera.pose`, the spring tube rendered on both Python builds and produced 722, 1,932 and 5,804 triangles with 3, 8 and 24 sides. The pinned VTK.wasm runtime recomputed beam coordinates and stress glyphs in Chromium at desktop and mobile viewport sizes. Changing modes and slices changed the rendered geometry and reproduced the Python measurements above. Both canvases could be closed and reopened. To retest with Playwright and Chromium installed, run `python scripts/check-learn-wasm.py <site-root>`. [Browser regression check](../scripts/check-learn-wasm.py)

After enabling Boost Graph on the local build, all three Chapter 8 downloads rendered at 800 × 800. Breadth-first search returned the expected distances for all 10 vertices. Brandes centrality produced values for 50 vertices and 60 edges. The 49 highlighted edges formed a spanning tree with the independently verified maximum total weight. The inline centrality and spanning-tree snippet also ran in a fresh process after adding its OpenGL backend import.

**CT, cars, frequency filtering and Lorenz occupancy.** All four Python downloads passed on the local build. The car chart and Fourier example also passed on the nightly wheel. Its flying-edges constructor rejected `contour_values` in the CT and Lorenz scripts. With the published inputs, check for 13,610 and 21,476 lens triangles at the two ends of the slider, and 29,516 and 18,528 Lorenz triangles at visit thresholds 2 and 7. The car selection should return 80, 64 and zero cars at weight limits of 2,500, 2,200 and 1,500 lb with a 30 mpg minimum. Removing the ±64 pair from the 16-pixel stripes should reduce RMS error from 28.284 to 0.040. [Browser regression checks](../scripts/check-learn-wasm.py)

**Working with optional dependencies.** Tack’s CPU example wrote 315,106 triangles on both builds with `tack-core` and `tack-vis` 0.6.0. The Chapter 3 Qt widget, trame remote-view construction and ImGui rendering also worked with their dependencies present. The Chapter 3 checks covered construction of the trame remote view. Coverage of interactive event loops, optional command-line modes and rendering backends varies by example.

**Learn VTK Jupyter notebook.** The [notebook, viewer helper and scan](../src/public/learn/examples/knee-jupyter.zip) were extracted from the published ZIP and tested with JupyterLab 4.5.4 and trame-vtk 2.11.1 on both builds, separately from the script totals above. Chromium displayed `Viewer(view)` and dragging rotated the knee. Changing the isovalue from 77.5 to 100 and calling `view.Render()` refreshed the same output cell and reduced the mesh from 315,106 triangles to 134,243. Three consecutive render calls produced one frame request and the viewer stayed idle afterward. Redisplaying the same view and using the earlier render-window API also passed. [Repeatable render and redisplay test](../scripts/check-notebook-viewer.py)

On December 10, the VTK 9.7.2 release wheel also passed the notebook in JupyterLab using the render-window cell linked from the [Learn VTK lesson](../src/learn/jupyter.md). Both that setup and the scientific view on the local build displayed the initial 315,106 triangles, responded to a mouse drag, and refreshed the same output at 134,243 triangles.

**Client-side rendering to recheck before publication.** On both builds, using `VtkLocalView` with the knee surface failed during initial scene serialization. The polydata serializer in trame-vtk 2.11.1 calls `vtkCellArray.GetData()`, which is absent on both builds. Retest the client-side widget with the release candidates by displaying the surface and refreshing it after changing the isovalue.

Chapter 5’s `image_warp.py` passed with `vtkMergeFilter` warnings about absent attribute arrays. On both builds the warped mesh retained all 65,536 input RGB tuples, verified against the source image.

The [Chapter 5 contouring example](../src/guide/visualization.md#contouring) produced 8,892 polygonal cells on both builds using `vtkRTAnalyticSource` and `vtkContourFilter`. The output contained both requested scalar levels, 150 and 200.

The [knee volume example](../src/public/examples/knee-volume.py) uses the representation’s built-in `vtkSmartVolumeMapper`. It requests GPU mode and sets the sample distance to 0.35. The updated download rendered the scan to an 1100 × 860 PNG on both builds using OpenGL. The knee occupies more of the frame on the local build, so compare framing again with the January candidate.

### Open issues in the book text

These findings come from running Python code blocks in fresh processes. The totals above cover downloads only. Blocks that depend on preceding code, an external service or user input need to be checked in context.

| Where | Finding | January check |
| --- | --- | --- |
| [Views and representations](../src/guide/system-overview.md#color-a-slice-by-a-point-array) | The isosurface and volume rendered on both builds. The December 6 wheel rejected `color_array_name` for the colored slice. | Render the slice with the point array `RTData` and its scalar bar. At `z = 0` the point values span 75.73 to 286.34. |
| [Pythonic VTK migration guide](../src/guide/pythonic-vtk.md#work-with-named-arrays-and-filter-roles) | The compiled C++ tube and both Python versions produced 84 points and 14 strips. The nightly requires the classic per-filter array selection for the contour example. The Pythonic build also accepts the named `scalars` role. | Verify that both array-selection forms cut 24 line segments at `z = 0.75` in the release wheel. |
| [Chapter 3 property inspection](../src/guide/system-overview.md#python) and [Chapter 4 camera state](../src/guide/basics.md#savingrestoring-camera-state) | The public nightly lacks `vtkmodules.util.properties`. The local build ran the `describe`, `state` and `apply` examples. | Inspect a property, apply a nested state update and restore a camera using the published wheel. |
| [Chapter 4 text](../src/guide/basics.md#2d-text-annotation) and [Chapter 7 volume rendering](../src/guide/volume-rendering.md) | In fresh processes both builds report a missing text renderer, a missing ray-cast display helper or a GPU volume mapper with no concrete implementation. Registering the rendering implementations resolved those errors. Two volume fragments also require a reader or renderer from the surrounding example. | Make the required imports and surrounding setup available, then render the text and volume and construct the cropping mapper in fresh processes. |
| [Chapter 8 graph views](../src/guide/info-vis.md) | The random-graph layout, rendered-sphere view and vertex-degree snippets exited with SIGSEGV on both builds as printed. With macOS graphics access and explicit rendering imports, all three ran. The medal examples also ran on the local build with a sample table and those imports. The nightly first rejected `input_arrays`. | Include the rendering imports and rerun the examples in fresh processes. The successful control registered `vtkRenderingOpenGL2`, `vtkRenderingFreeType`, `vtkInteractionStyle` and `vtkRenderingVolumeOpenGL2` together. Make `medals.txt`, `vtkclasses.xml` and `vtklibrary.xml` available for the data-driven examples. |
| [Chapter 12 importers](../src/guide/reading-writing.md#123-importers) | The example logs a VTK error opening `iflamigm.3ds`. The site does not supply that input. | Provide a data link or a bundled input and confirm that the importer creates actors. |
| [Chapter 12 field data](../src/guide/reading-writing.md#127-working-with-field-data) | The local build produced a 50 × 50 × 50 volume from the financial data. The December 6 wheel rejected `input_arrays` on `vtkGaussianSplatter`. | Run the published calculation with the Chapter 10 `financial.txt` file and check that the maximum is about 122.81. |

### Wheel availability

The December 6 registry contained the following files. Only the Apple Silicon installation has been exercised here. [VTK wheel registry](https://wheels.vtk.org/vtk/) · [Official wheel instructions](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html)

| Interpreter tag | Published platforms | Runtime coverage |
| --- | --- | --- |
| `cp311-abi3` (standard CPython 3.11+) | macOS 11+ arm64 and x86_64, Linux glibc 2.28+ aarch64 and x86_64, Windows x64 | CPython 3.13 on macOS arm64 |
| `cp314-cp314t` (free-threaded CPython 3.14) | Intel macOS 10.15+, Linux glibc 2.28+ aarch64 and x86_64 | Pending on all three |

December 6 had no CPython 3.10 wheel. The registry still listed November 29 wheels for 3.10. Check the resolved version before attributing an example failure to the current nightly.

**WebGPU wheel rollout, December 10.** The public macOS arm64 wheel `9.7.20261206.dev0` tested with CPython 3.13 omitted `vtkmodules.vtkRenderingWebGPU` and the Dawn shared library. Recheck a newer wheel by initializing `vtkWebGPUConfiguration` and rendering a frame using the WebGPU backend. [Wheel instructions](https://docs.vtk.org/en/latest/advanced/available_python_wheels.html)

**Rechecked December 24.** The five `9.7.20261220.dev0` wheels for `cp311-abi3` contain `vtkRenderingWebGPU`, `vtkRenderingVolumeWebGPU` and `vtkRenderingImageWebGPU`, and they install Dawn through `vtkdawn-binaries`. On macOS arm64 with CPython 3.13, all three WebGPU examples on the [Rendering page](../src/features/rendering.md) drew with `vtkWebGPURenderWindow`. OpenGL is the default until a script or `VTK_FACTORY_PREFER` asks for WebGPU. Still to check: rendering on macOS x86_64, Linux and Windows, and the default renderer in the release wheel.

### Retesting a release candidate

In a fresh virtual environment, run the following from the website checkout. Record the package version, module path, Python version and platform alongside any new results.

```sh
python -m pip install --upgrade --pre --no-cache-dir --extra-index-url https://wheels.vtk.org vtk
python -c "import vtkmodules, platform; from importlib.metadata import version; print(version('vtk'), vtkmodules.__file__, platform.python_version(), platform.platform())"
python scripts/check-plane-widget.py
```

Run the affected downloads from their chapter’s `examples` directory with the adjacent `data` directory intact. For the site’s MPI example, use `mpiexec -n 4 python src/public/examples/parallel-knee.py src/public/whats-new/knee-scan.vti` from the website checkout. Update the per-example results and the dated build totals together. Close a wheel issue when the public candidate passes its behavior check.
