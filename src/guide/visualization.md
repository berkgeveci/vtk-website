---
pageClass: book-chapter
outline: [2, 3]
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Chapter 5: Visualization Techniques

[Download chapter examples (ZIP)](/guide/examples/chapter-05.zip) · [Print edition, p. 89](/guide/VTKUsersGuide.pdf#page=103)

A contour finds a surface of constant scalar value. A glyph can show a vector at a point, while a streamline follows that field through space. Start with the question you want the image to answer, then choose a filter that accepts your dataset and produces the geometry you need.

**Reproduce Figure 5–6.** Unpack the [chapter examples and data](/guide/examples/chapter-05.zip). From the directory containing `examples/` and `data/`, run:

```sh
python -m pip install vtk
python examples/cut_combustor.py
```

The script reads the combustor’s grid coordinates from `combxyz.bin` and its solution arrays from `combq.bin`. It draws a colored slice through the volume and overlays a wireframe surface from a constant grid index. In the script, change `normal=(-0.287, 0, 0.9579)` to `normal=(1, 0, 0)` and rerun it. Only the geometric cut changes orientation. [See the figure and pipeline](#cutting) · <a :href="withBase('/guide/examples/chapter-05/examples/cut_combustor.py')" download>Download the script</a>

## 5.1 Visualizing vtkDataSet (and Subclasses)

In this section, we'll show you how to perform some common visualization operations on data objects of type vtkDataSet. Common vtkDataSet subclasses include vtkPolyData, vtkImageData, vtkStructuredGrid, vtkRectilinearGrid and vtkUnstructuredGrid. Check the filter’s required attributes and cell types when choosing an input.

### Working With Data Attributes

A scalar field assigns one number to each point or cell. A vector field assigns several components to each. The two associations are independent. For example, a mesh can carry a height at each vertex and a material ID on each face.

```python
import numpy as np
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkFiltersSources import vtkSphereSource

mesh = vtkSphereSource()()
xyz = np.asarray(mesh.points.data)
mesh.point_data["height"] = xyz[:, 2].copy()
mesh.cell_data["material"] = np.ones(mesh.number_of_cells, dtype=np.int32)

contour = vtkContourFilter(contour_values=[0], input_arrays={"scalars": ("height", "points")})
equator = contour(mesh)
```

The contour filter reads point heights through its `scalars` role. Its zero contour traces the equator. Another filter on the same mesh can select the cell material IDs independently. In the blow-molding example below, the reader loads the wall thickness and displacement at each point. The first filter averages thickness over the vertices of each cell and keeps the original point arrays. The warp moves the vertices using point displacement. The threshold then keeps cells whose average thickness lies between 0.25 and 0.75.

<<< @/public/guide/examples/chapter-05/examples/point_to_cell_data.py#threshold{python}

The surface representation colors the result by the same cell field used to select it. Each cell has one color, so the boundaries between thickness values stay visible. The script finds `blow.vtk` in the chapter download’s `data` directory. <a :href="withBase('/guide/examples/chapter-05/examples/point_to_cell_data.py')" download>Download the threshold example</a>

### Color Mapping

Probably the single most used visualization technique is coloring objects via scalar value, or color mapping. The ideas behind this technique is simple: scalar values are mapped through a lookup table to obtain a color, and the color is applied during rendering to modify the appearance of points or cells. Before proceeding with this section, make sure that you understand how to control the color of an actor (see [Controlling 3D Props](./basics#_4-7-controlling-3d-props)).

<img src="./figures/Figure_5-1.png" alt="Color mapping" width="613" height="616" loading="lazy" decoding="async">

*Figure 5–1 Color mapping.*

In VTK, color mapping is typically controlled by scalars, which we assume you've created or read from a data file, and the lookup table, which is used by instances of vtkMapper to perform color mapping. It is also possible to use any data array to perform the coloring by using the method ColorByArrayComponent(). If not specified, a default lookup table is created by the mapper, but you can create your own (see <a :href="withBase('/guide/examples/chapter-05/examples/color_mapping.py')" download><code>examples/color_mapping.py</code></a> and Figure 5–1).

```python
import numpy as np
from vtkmodules.vtkCommonCore import vtkLookupTable, vtkUnsignedCharArray
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper

# Repeat four opaque RGBA colors across the 64 entries.
palette = np.array([
    [255, 0, 0, 255], [0, 255, 0, 255], [0, 0, 255, 255], [0, 0, 0, 255],
], dtype=np.uint8)
lut = vtkLookupTable(table=vtkUnsignedCharArray(np.tile(palette, (16, 1))))

plane_mapper = vtkPolyDataMapper(lookup_table=lut, scalar_range=(0.197813, 0.710419))
plane >> plane_mapper

plane_actor = vtkActor(mapper=plane_mapper)
```

Each row of the lookup table is an RGBA color with four unsigned bytes. The mapper maps its scalar range across the 64 rows and clamps values outside that range to the nearest end. For a continuous palette, set the lookup table’s hue, saturation, value and alpha ranges and call `Build()`.

The mapper’s `color_mode` controls how it interprets the input. With `"Default"`, it displays unsigned-byte RGB or RGBA tuples as colors. Use `"MapScalars"` to map values through the lookup table. To select a named point or cell array on a surface representation, pass `color_array_name` and `color_array_association` to `view.show()`. Point colors interpolate across the surface. Cell colors are constant within each cell.

On a mapper, `scalar_mode="Default"` tries point scalars first, then cell scalars. Choose `"UsePointData"` or `"UseCellData"` to fix the association. To color by another named array, choose `"UsePointFieldData"` or `"UseCellFieldData"` and call `SelectColorArray(name)`.

### Contouring

Another common visualization technique is generating contours. Contours are lines or surfaces of constant scalar value. In VTK, the filter vtkContourFilter is used to perform contouring as shown in the following Python example (see <a :href="withBase('/guide/examples/chapter-05/examples/vis_quad.py')" download><code>examples/vis_quad.py</code></a> and Figure 5–2).

<img src="./figures/Figure_5-2.png" alt="Generating contours" width="605" height="572" loading="lazy" decoding="async">

*Figure 5–2 Generating contours.*

<<< @/public/guide/examples/chapter-05/examples/vis_quad.py#contours{python}

The sampled quadric supplies the point array named `scalars`. Each entry in `contour_values` specifies one level surface. To draw just two, assign `contours.contour_values = [0.3, 0.9]` and call `view.Render()`. The outline shows the extent of the sampled field.

To extract contours from an image, connect `vtkRTAnalyticSource` to `vtkContourFilter`. Calling the pipeline returns a `vtkPolyData` containing both isosurfaces of the source’s `RTData` scalar field.

```python
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkImagingCore import vtkRTAnalyticSource

source = vtkRTAnalyticSource()
contour = vtkContourFilter(contour_values=[150, 200])
surface = (source >> contour)()
print(surface.number_of_cells)
```

The implementation behind `vtkContourFilter` depends on the input's grid type, scalar type, and filter settings. Section 5.6 explains how to select Flying Edges for images.

### Glyphing

Glyphing is a visualization technique that represents data by using symbols, or glyphs (Figure 5–3). The symbols can be simple or complex, ranging from oriented cones to show vector data, to complex, multi-variate glyphs such as Chernoff faces (symbolic representations of the human face whose expression is controlled by data values).

In VTK, the vtkGlyph3D class allows you to create glyphs that can be scaled, colored, and oriented along a direction. The glyphs are copied to each point of the input dataset. The glyph itself is defined using the second input connection to the filter. (It accepts datasets of type vtkPolyData). The following script demonstrates the use of vtkGlyph3D (see <a :href="withBase('/guide/examples/chapter-05/examples/spike_fran.py')" download><code>examples/spike_fran.py</code></a>).

<img src="./figures/Figure_5-3.png" alt="Glyphs showing surface normals" width="609" height="599" loading="lazy" decoding="async">

*Figure 5–3 Glyphs showing surface normals.*

```python
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkGlyph3D, vtkMaskPoints, vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkIOLegacy import vtkPolyDataReader
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkProperty

fran = vtkPolyDataReader(file_name="data/fran_cut.vtk")

normals = vtkPolyDataNormals(flip_normals=True)
fran >> normals

fran_mapper = vtkPolyDataMapper()
normals >> fran_mapper

fran_actor = vtkActor(mapper=fran_mapper, property=vtkProperty(color=(1.0, 0.49, 0.25)))

pt_mask = vtkMaskPoints(on_ratio=10, random_mode=True)
normals >> pt_mask

# Cone glyph, translated so its base is at the origin.
cone = vtkConeSource(resolution=6)

transform = vtkTransform()
transform.Translate(0.5, 0.0, 0.0)

transform_f = vtkTransformFilter(transform=transform)
cone >> transform_f

glyph = vtkGlyph3D(
    source_connection=transform_f.output_port, vector_mode="UseNormal",
    scale_mode="ScaleByVector", scale_factor=0.004,
)
pt_mask >> glyph

spike_mapper = vtkPolyDataMapper()
glyph >> spike_mapper

spike_actor = vtkActor(mapper=spike_mapper, property=vtkProperty(color=(0.0, 0.79, 0.34)))
```

The purpose of the script is to indicate the direction of surface normals using small, oriented cones. An input dataset (from a Cyberware laser digitizing system) is read and displayed. Next, the filter vtkMaskPoints is used to subsample the points (and associated point attribute data) from the Cyberware data. This serves as the input to the vtkGlyph3D instance. A vtkConeSource is used as the Source for the glyph instance. Notice that the cone is translated (with vtkTransformFilter) so that its base is on the origin (0,0,0) (since vtkGlyph3D rotates the source object around the origin).

The vtkGlyph3D object glyph is configured to use the point attribute normals as the orientation vector. (Alternatively, use SetVectorModeToUseVector() to use the vector data instead of the normals.) It also scales the cones by the magnitude of the vector value there, with the given scale factor. (You can scale the glyphs by scalar data or turn data scaling off with the methods SetScaleModeToScaleByScalar() and SetScaleModeToDataScalingOff().)

It is also possible to color the glyphs with scalar or vector data, or by the scale factor. You can also create a table of glyphs, and use scalar or vector data to index into the table. Refer to the online documentation for more information.

### Streamlines

A streamline can be thought of as the path that a massless particle takes in a vector field (e.g., velocity field). Streamlines are used to convey the structure of a vector field. Usually multiple streamlines are created to explore interesting features in the field (Figure 5–4). Streamlines are computed via numerical integration (integrating the product of velocity times Δt), and are therefore only approximations to the actual streamlines.

<img src="./figures/Figure_5-4.png" alt="Streamline wrapped with a tube" width="685" height="436" loading="lazy" decoding="async">

*Figure 5–4 Streamline wrapped with a tube.*

Creating a streamline requires specifying a starting point (or points, if multiple streamlines), an integration direction (along the flow, or opposite the flow direction, or in both directions), and other parameters to control its propagation. The following script shows how to create a single streamline. The streamline is wrapped with a tube whose radius is proportional to the inverse of velocity magnitude. This indicates where the flow is slow (fat tube) and where it is fast (thin tube). This Python script is adapted from <a :href="withBase('/guide/examples/chapter-05/examples/office_tube.py')" download><code>examples/office_tube.py</code></a>.

<<< @/public/guide/examples/chapter-05/examples/office_tube.py#streamtube{python}

The tracer integrates forward and backward from the seed at (0.1, 2.1, 0.5). Its initial step is 0.05 cell lengths. The tube reads point velocities through the `vectors` role. Where the flow speeds up the tube narrows. The surface representation independently uses the point array named `scalars` for color. The full example also adds a solid-colored representation for each piece of furniture.

Assign a seed source’s output port to `streamer.source_connection` to trace one streamline from each seed point (see <a :href="withBase('/guide/examples/chapter-05/examples/office_tubes.py')" download><code>examples/office_tubes.py</code></a>).

```python
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersSources import vtkPointSource

seeds = vtkPointSource(radius=0.15, center=(0.1, 2.1, 0.5), number_of_points=6)

streamer = vtkStreamTracer(
    source_connection=seeds.output_port, maximum_propagation=500,
    initial_integration_step=0.05, integration_step_unit=vtkStreamTracer.CELL_LENGTH_UNIT,
    integration_direction="Both", integrator_type="RungeKutta4",
)
reader >> streamer
```

Notice that the example uses the source object vtkPointSource to create a spherical cloud of points, which are then set as the source to streamer. For every point (inside the input dataset) a streamline will be computed.

### Evenly-Spaced Streamlines

Choosing good seed positions for streamlines can be difficult. `vtkEvenlySpacedStreamlines2D` automates this process for 2D flows: given a single starting point, it generates a set of streamlines that are approximately uniformly spaced across the flow field. This produces coverage of the entire domain without manual seed placement.

The following example creates a vortex vector field and uses evenly-spaced streamlines to visualize it (see <a :href="withBase('/guide/examples/chapter-05/examples/evenly_spaced_streamlines.py')" download><code>examples/evenly_spaced_streamlines.py</code></a>).

```python
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersFlowPaths import vtkEvenlySpacedStreamlines2D, vtkStreamTracer

# Create a 2D vortex vector field on a 64x64 grid.
nx, ny = 64, 64
image = vtkImageData(dimensions=(nx, ny, 1), spacing=(1 / (nx - 1), 1 / (ny - 1), 1))
x, y = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
# VTK image point IDs advance along x first.
image.point_data["Velocity"] = np.column_stack((
    0.5 - y.ravel(), x.ravel() - 0.5, np.zeros(nx * ny),
))

streamer = vtkEvenlySpacedStreamlines2D(
    input_arrays={0: ("Velocity", "points")}, start_position=(0.5, 0.1, 0.0),
    separating_distance=0.1, initial_integration_step=0.5,
    integration_step_unit=vtkStreamTracer.LENGTH_UNIT, maximum_number_of_steps=500,
)
image >> streamer
```

The filter reads point velocities through input array slot 0. The `separating_distance` property controls the minimum spacing between adjacent streamlines — smaller values produce denser coverage. For time-varying vector fields, `vtkParticleTracer` traces particle paths through a sequence of time steps, which is useful for transient flow visualization.

> **See also:** [StreamLines](https://examples.vtk.org/site/Python/Visualization/StreamLines/) and [BluntStreamlines](https://examples.vtk.org/site/Python/VisualizationAlgorithms/BluntStreamlines/) on the VTK Examples site.

### Stream Surfaces

Advanced users may want to use VTK's stream surface capability. Stream surfaces are generated in two parts. First, a rake or series of ordered points are used to generate a series of streamlines. Then, vtkRuledSurfaceFilter is used to create a surface from the streamlines. It is very important that the points (and hence streamlines) are ordered carefully because the vtkRuledSurfaceFilter assumes that the lines lie next to one another, and are within a specified distance (DistanceFactor) of the neighbor to the left and right. Otherwise, the surface tears or you can obtain poor results. The following script demonstrates how to create a stream surface (see <a :href="withBase('/guide/examples/chapter-05/examples/stream_surface.py')" download><code>examples/stream_surface.py</code></a> and Figure 5–5).

<img src="./figures/Figure_5-5.png" alt="Stream surface" width="513" height="367" loading="lazy" decoding="async">

*Figure 5–5 Stream surface.*

```python
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersModeling import vtkRuledSurfaceFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper

rake = vtkLineSource(point1=(15, -5, 32), point2=(15, 5, 32), resolution=21)

rake_mapper = vtkPolyDataMapper()
rake >> rake_mapper
rake_actor = vtkActor(mapper=rake_mapper)

sl = vtkStreamTracer(
    source_connection=rake.output_port, integrator_type="RungeKutta4",
    maximum_propagation=100, initial_integration_step=0.1,
    integration_step_unit=vtkStreamTracer.CELL_LENGTH_UNIT, integration_direction="Backward",
)
block >> sl

scalar_surface = vtkRuledSurfaceFilter(
    offset=0, on_ratio=2, pass_lines=True, ruled_mode="PointWalk", distance_factor=30,
)
sl >> scalar_surface

mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
scalar_surface >> mapper

actor = vtkActor(mapper=mapper)
```

A nice feature of the vtkRuledSurfaceFilter is the ability to turn off strips if multiple lines are provided as input to the filter (the method SetOnRatio()). This helps understand the structure of the surface.

Modern VTK also provides `vtkStreamSurface`, which directly generates a stream surface from a line seed without requiring the separate `vtkRuledSurfaceFilter` step. It uses a line source as the seed and produces a triangulated surface in a single filter.

### Cutting

Cutting, or slicing, a dataset in VTK entails creating a "cross-section" through the dataset using any type of implicit function. For example, we can slice through a dataset with a plane to create a planar cut. The cutting surface interpolates the data as it cuts, which can then be visualized using any standard visualization technique. The result of cutting is always of type vtkPolyData. (Cutting a n-dimensional cell results in a (n-1)-dimensional output primitive. For example, cutting a tetrahedron creates either a triangle or quadrilateral.) In the following example, a combustor (structured grid) is cut with a plane as shown in Figure 5–6 (see <a :href="withBase('/guide/examples/chapter-05/examples/cut_combustor.py')" download><code>examples/cut_combustor.py</code></a>).

<img src="./figures/Figure_5-6.png" alt="Cutting a combustor" width="646" height="373" loading="lazy" decoding="async">

*Figure 5–6 Cutting a combustor.*

<<< @/public/guide/examples/chapter-05/examples/cut_combustor.py#cut{python}

The zero contour of the plane passes through the center of the combustor. The cut interpolates the point field `Density` on the slice. The wireframe follows a constant grid index and stays in place when you move or rotate the cutting plane. The third representation traces the boundaries of the curved grid.

You can also cut with multiple planes simultaneously. The following example creates three orthogonal cutting planes through the center of a sampled dataset (see <a :href="withBase('/guide/examples/chapter-05/examples/cut_unstructured.py')" download><code>examples/cut_unstructured.py</code></a>).

```python
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter, vtkAppendPolyData

# Assume 'sample' is a vtkSampleFunction producing a 3D scalar field.
center = sample.output.center
append = vtkAppendPolyData()

for normal in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
    plane = vtkPlane(origin=center, normal=normal)

    cutter = vtkCutter(cut_function=plane)
    sample >> cutter
    cutter >> append
```

For large datasets, consider `vtkPlaneCutter` as a modern, high-performance alternative to `vtkCutter` when cutting with a plane. `vtkPlaneCutter` is optimized for plane cuts specifically and can take advantage of SMP (multithreading) acceleration. It accepts any `vtkDataSet` as input and produces `vtkPolyData` on output.

> **See also:** [Cutter](https://examples.vtk.org/site/Python/VisualizationAlgorithms/Cutter/) and [CutStructuredGrid](https://examples.vtk.org/site/Python/VisualizationAlgorithms/CutStructuredGrid/) on the VTK Examples site.

### Clipping Volume Meshes

While `vtkClipPolyData` (described in Section 5.2) only accepts polygonal data, `vtkTableBasedClipDataSet` clips any `vtkDataSet` — `vtkImageData`, `vtkStructuredGrid`, `vtkUnstructuredGrid`, and others. It is the modern, high-performance replacement for `vtkClipDataSet`, using pre-computed triangulation tables for fast clipping of all standard cell types.

The following example clips a sampled quadric function (on a regular 3D grid) with a plane (see <a :href="withBase('/guide/examples/chapter-05/examples/clip_volume.py')" download><code>examples/clip_volume.py</code></a>).

```python
from vtkmodules.vtkCommonDataModel import vtkPlane, vtkQuadric
from vtkmodules.vtkFiltersGeneral import vtkTableBasedClipDataSet
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction

quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)
sample.update()

plane = vtkPlane(origin=sample.output.center, normal=(1, 0, 0))

clipper = vtkTableBasedClipDataSet(clip_function=plane, value=0.0)
sample >> clipper

# Convert to polydata for rendering
surface = vtkGeometryFilter()
clipper >> surface
```

The output is always a `vtkUnstructuredGrid`, so follow with `vtkGeometryFilter` or use `vtkDataSetMapper` to render it. `vtkTableBasedClipDataSet` also supports `generate_clipped_output=True` to retrieve the clipped-away portion, just like `vtkClipPolyData`.

> **See also:** [ClipVolume](https://examples.vtk.org/site/Python/Meshes/ClipDataSetWithPolyData/) and [SolidClip](https://examples.vtk.org/site/Python/Meshes/SolidClip/) on the VTK Examples site.

### Merging Data

Up to this point we have seen simple, linear visualization pipelines. However, it is possible for pipelines to branch, merge and even have loops. It is also possible for pieces of data to move from one leg of the pipeline to another. In this section and the following, we introduce two filters that allow you to build datasets from other datasets. We'll start with vtkMergeFilter. vtkMergeFilter merges pieces of data from several datasets into a new dataset. For example, you can take the structure (topology and geometry) from one dataset, the scalars from a second, and the vectors from a third dataset, and combine them into a single dataset. Here's an example of its use (see <a :href="withBase('/guide/examples/chapter-05/examples/image_warp.py')" download><code>examples/image_warp.py</code></a>). (Please ignore those filters that you don't recognize, focus on the use of vtkMergeFilter. We'll describe more fully the details of the script in Section 6.2.)

```python
from vtkmodules.vtkFiltersCore import vtkMergeFilter
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkImageDataGeometryFilter
from vtkmodules.vtkIOImage import vtkBMPReader
from vtkmodules.vtkImagingColor import vtkImageLuminance
from vtkmodules.vtkRenderingCore import vtkActor, vtkDataSetMapper

reader = vtkBMPReader(file_name="data/masonry.bmp")

luminance = vtkImageLuminance()
reader >> luminance

geometry = vtkImageDataGeometryFilter()
luminance >> geometry

warp = vtkWarpScalar(scale_factor=-0.1)
geometry >> warp

# Use merge to put back scalars from image file
merge = vtkMergeFilter(geometry_connection=warp.output_port, scalars_connection=reader.output_port)

mapper = vtkDataSetMapper(scalar_range=(0, 255))
merge >> mapper

actor = vtkActor(mapper=mapper)
```

What's happening here is that the dataset (or geometry) from vtkWarpScalar (which happens to be of type vtkPolyData) is combined with the scalar data from the vtkBMPReader. The pipeline has split and rejoined because the geometry had to be processed separately (in the imaging pipeline) from the scalar data.

When merging data, the number of tuples found in the data arrays that make up the point attribute data must equal the number of points. This is also true for the cell data.

### Appending Data

Like vtkMergeFilter, vtkAppendFilter (and its specialized cousin vtkAppendPolyData) builds a new dataset by appending datasets. The append filters take a list of inputs, each of which must be the same type. During the append operation, only those data attributes that are common to all input datasets are appended together. A great example of its application is shown in the example in the following section.

### Probing

Probing is a process of sampling one dataset with another dataset. In VTK, you can use any dataset as a probe geometry onto which point data attributes are mapped from another dataset. For example, the following Python script (see <a :href="withBase('/guide/examples/chapter-05/examples/probe_comb.py')" download><code>examples/probe_comb.py</code></a>) creates three planes (which serve as the probe geometry) used to sample a structured grid dataset. The planes are then processed with vtkContourFilter to generate contour lines.

<img src="./figures/Figure_5-7.png" alt="Probing data" width="626" height="498" loading="lazy" decoding="async">

*Figure 5–7 Probing data.*

```python
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkContourFilter, vtkProbeFilter
from vtkmodules.vtkFiltersGeneral import vtkTransformFilter
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkFiltersSources import vtkPlaneSource
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper

# Read PLOT3D combustor data
pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name="data/combxyz.bin",
    q_file_name="data/combq.bin",
    scalar_function_number=100,
    vector_function_number=202,
)
block = pl3d().GetBlock(0)

# Create the probes. Transform them into right place.
plane = vtkPlaneSource(resolution=(50, 50))

transP1 = vtkTransform()
transP1.Translate(3.7, 0.0, 28.37)
transP1.Scale(5, 5, 5)
transP1.RotateY(90)
tpd1 = vtkTransformFilter(transform=transP1)
plane >> tpd1

# ... similar for tpd2 and tpd3 ...

append_f = vtkAppendPolyData()
tpd1 >> append_f
tpd2 >> append_f
tpd3 >> append_f

probe = vtkProbeFilter(source_data=block)
append_f >> probe

contour = vtkContourFilter()
probe >> contour
contour.GenerateValues(50, block.scalar_range)

contour_mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
contour >> contour_mapper

plane_actor = vtkActor(mapper=contour_mapper)
```

Notice that the probe is set using the SetInputConnection() method of vtkProbeFilter, and the dataset to probe is set using the SetSourceData() method.

Another useful application of probing is resampling data. For example, if you have an unstructured grid and wish to visualize it with tools specific to vtkImageData (such as volume rendering— see [Chapter 7](./volume-rendering), "Volume Rendering"), you can use vtkProbeFilter to sample the unstructured grid with a volume, and then visualize the volume. It is also possible to probe data with lines (or curves) and use the output to perform x-y plotting.

One final note: cutting and probing can give similar results, although there is a difference in resolution. Similar to the example described in "Cutting" above, vtkProbeFilter could be used with a vtkPlaneSource to generate a plane with data attributes from the structured grid. However, cutting creates surfaces with a resolution dependent on the resolution of the input data. Probing creates surfaces (and other geometries) with a resolution independent of the input data. Care must be taken when probing data to avoid under- or oversampling. Undersampling can result in errors in visualization, and oversampling can consume excessive computation time.

### Color An Isosurface With Another Scalar

A common visualization task is to generate an isosurface and then color it with another scalar. While you might do this with a probe, there is a much more efficient way when the dataset that you isosurface contains the data you wish to color the isosurface with. This is because the vtkContourFilter (which generates the isosurface) interpolates all data to the isosurface during the generation process. The interpolated data can then be used during the mapping process to color the isosurface. Here's an example (see <a :href="withBase('/guide/examples/chapter-05/examples/color_isosurface.py')" download><code>examples/color_isosurface.py</code></a>).

<img src="./figures/Figure_5-8.png" alt="Coloring an isosurface with another scalar" width="672" height="379" loading="lazy" decoding="async">

*Figure 5–8 Coloring an isosurface with another scalar.*

```python
from vtkmodules.vtkFiltersCore import vtkContourFilter, vtkPolyDataNormals
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import vtkPolyDataMapper
from vtkmodules.vtkRenderingLOD import vtkLODActor

pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name="data/combxyz.bin",
    q_file_name="data/combq.bin",
    scalar_function_number=100,
    vector_function_number=202,
)
pl3d.AddFunction(153)
block = pl3d().GetBlock(0)

iso = vtkContourFilter(contour_values=[0.24])
block >> iso

normals = vtkPolyDataNormals(feature_angle=45)
iso >> normals

iso_mapper = vtkPolyDataMapper(
    scalar_visibility=True, scalar_range=(0, 1500), scalar_mode="UsePointFieldData",
)
normals >> iso_mapper
iso_mapper.ColorByArrayComponent("VelocityMagnitude", 0)

iso_actor = vtkLODActor(mapper=iso_mapper, number_of_cloud_points=1000)
```

First, the dataset is read with a vtkMultiBlockPLOT3DReader. Here we add a function to be read (function number 153) which we know to be named "Velocity Magnitude." An isosurface is generated which also interpolates all its input data arrays including the velocity magnitude data. We then use the velocity magnitude to color the contour by invoking the method SetScalarModeToUsePointFieldData() and specifying the data array to use to color with the ColorByArrayComponent() method.

### Extract Subset of Cells

Visualization data is often large and processing such data can be quite costly in execution time and memory requirements. As a result, the ability to extract pieces of data is important. Many times only a subset of the data contains meaningful information, or the resolution of the data can be reduced without significant loss of accuracy.

The Visualization Toolkit offers several tools to extract portions of, or subsample data. We've already seen how vtkProbeFilter can be used to subsample data (see "Probing" above). Other tools include classes to subsample data, and tools to extract cells within a region in space. (Subsampling tools are specific to a type of dataset. See Section 6.2 for information about subsampling image datasets, and "Subsampling Structured Grids" below for information about subsampling structured grids.) In this section, we describe how to extract pieces of a dataset contained within a region in space.

<img src="./figures/Figure_5-9.png" alt="Extracting cells" width="611" height="598" loading="lazy" decoding="async">

*Figure 5–9 Extracting cells.*

The class vtkExtractGeometry extracts all cells in a dataset that lie either inside or outside of a vtkImplicitFunction (remember, implicit functions can consist of boolean combinations of other implicit functions). The following script creates a boolean combination of two ellipsoids that is used as the extraction region. A vtkShrinkFilter is also used to shrink the cells so you can see what's been extracted. (See <a :href="withBase('/guide/examples/chapter-05/examples/extract_geometry.py')" download><code>examples/extract_geometry.py</code></a>.)

```python
from vtkmodules.vtkCommonDataModel import vtkQuadric, vtkSphere, vtkImplicitBoolean
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersExtraction import vtkExtractGeometry
from vtkmodules.vtkFiltersGeneral import vtkShrinkFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction
from vtkmodules.vtkRenderingCore import vtkActor, vtkDataSetMapper

quadric = vtkQuadric(coefficients=(0.5, 1, 0.2, 0, 0.1, 0, 0, 0.2, 0, 0))

sample = vtkSampleFunction(
    sample_dimensions=(50, 50, 50),
    implicit_function=quadric,
    compute_normals=False,
)

trans = vtkTransform()
trans.Scale(1, 0.5, 0.333)
sphere = vtkSphere(radius=0.25, transform=trans)

trans2 = vtkTransform()
trans2.Scale(0.25, 0.5, 1.0)
sphere2 = vtkSphere(radius=0.25, transform=trans2)

union = vtkImplicitBoolean(operation_type="Union")
union.AddFunction(sphere)
union.AddFunction(sphere2)

extract = vtkExtractGeometry(implicit_function=union)
sample >> extract

shrink = vtkShrinkFilter(shrink_factor=0.5)
extract >> shrink

data_mapper = vtkDataSetMapper()
shrink >> data_mapper

data_actor = vtkActor(mapper=data_mapper)
```

The output of vtkExtractGeometry is always a vtkUnstructuredGrid. This is because the extraction process generally disrupts the topological structure of the dataset, and the most general dataset form (i.e., vtkUnstructuredGrid) must be used to represent the output. As a side note: implicit functions can be transformed by assigning them a vtkTransform. If specified, the vtkTransform is used to modify the evaluation of the implicit function. You may wish to experiment with this capability.

### Extract Cells as Polygonal Data

Most dataset types cannot be directly rendered by graphics hardware or libraries. Only polygonal data (vtkPolyData) is commonly supported by rendering systems. Structured datasets, especially images and sometimes volumes, are also supported by graphics systems. All other datasets require special processing if they are to be rendered. In VTK, one approach to rendering non-polygonal datasets is to convert them to polygonal data. This is the function of vtkGeometryFilter.

vtkGeometryFilter accepts as input any type of vtkDataSet, and generates vtkPolyData on output. It performs the conversion using the following rules. All input cells of topological dimension 2 or less (e.g., polygons, lines, vertices) are passed to the output. The faces of cells of dimension 3 are sent to the output if they are on the boundary of the dataset. (A face is on the boundary if it is used by only one cell.)

The principal use of vtkGeometryFilter is as a conversion filter. The following example uses vtkGeometryFilter to convert a 2D unstructured grid into polygonal data for later processing by filters that accept vtkPolyData as input. Here, the vtkConnectivityFilter extracts data as vtkUnstructuredGrid which is then converted into polygons using vtkGeometryFilter.

```python
from vtkmodules.vtkCommonCore import vtkLookupTable
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter, vtkPolyDataNormals
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper

connect2 = vtkConnectivityFilter()
thresh >> connect2

parison = vtkGeometryFilter()
connect2 >> parison

normals2 = vtkPolyDataNormals(feature_angle=60)
parison >> normals2

lut = vtkLookupTable(hue_range=(0.0, 0.66667))

parison_mapper = vtkPolyDataMapper(lookup_table=lut, scalar_range=(0.12, 1.0))
normals2 >> parison_mapper

parison_actor = vtkActor(mapper=parison_mapper)
```

In fact, the vtkDataSetMapper mapper uses vtkGeometryFilter internally to convert datasets of any type into polygonal data. (The filter is smart enough to pass input vtkPolyData straight to its output without processing.)

In addition, vtkGeometryFilter has methods that allows you to extract cells based on a range of point ids, cell ids, or whether the cells lie in a particular rectangular region in space. vtkGeometryFilter extracts pieces of datasets based on point and cell ids using the methods PointClippingOn(), SetPointMinimum(), SetPointMaximum() and CellClippingOn(), SetCellMinimum(), SetCellMaximum(). The minimum and maximum values specify a range of ids which are extracted. Also, you can use a rectangular region in space to limit what's extracted. Use the ExtentClippingOn() and SetExtent() methods to enable extent clipping and specify the extent. The extent consists of six values defining a bounding box in space—(x<sub>min</sub>, x<sub>max</sub>, y<sub>min</sub>, y<sub>max</sub>, z<sub>min</sub>, z<sub>max</sub>). You can use point, cell, and extent clipping in any combination. This is a useful feature when debugging data, or when you only want to look at a portion of it.

### Extract Portions of an Unstructured Grid

`vtkExtractUnstructuredGrid` extracts portions of an unstructured grid using a range of point ids, cell ids, or geometric bounds (the Extent instance variable which defines a bounding box). Although it accepts only `vtkUnstructuredGrid` as input, we include it here alongside the other extraction filters since the pattern is general. See <a :href="withBase('/guide/examples/chapter-05/examples/extract_ugrid.py')" download><code>examples/extract_ugrid.py</code></a> for the complete example.

```python
from vtkmodules.vtkCommonCore import vtkLookupTable
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter, vtkPolyDataNormals
from vtkmodules.vtkFiltersExtraction import vtkExtractUnstructuredGrid
from vtkmodules.vtkFiltersGeneral import vtkWarpVector
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkIOLegacy import vtkDataSetReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkDataSetMapper,
    vtkPolyDataMapper,
    vtkProperty,
)

reader = vtkDataSetReader(
    file_name="data/blow.vtk",
    scalars_name="thickness9",
    vectors_name="displacement9",
)

warp = vtkWarpVector()
reader >> warp

connect = vtkConnectivityFilter(extraction_mode="SpecifiedRegions")
warp >> connect
connect.AddSpecifiedRegion(0)
connect.AddSpecifiedRegion(1)

mold_mapper = vtkDataSetMapper(scalar_visibility=False)
reader >> mold_mapper

mold_actor = vtkActor(
    mapper=mold_mapper,
    property=vtkProperty(color=(0.2, 0.2, 0.2), representation="Wireframe"),
)

connect2 = vtkConnectivityFilter(extraction_mode="SpecifiedRegions")
warp >> connect2
connect2.AddSpecifiedRegion(2)

extract_grid = vtkExtractUnstructuredGrid(cell_clipping=True, cell_minimum=0, cell_maximum=23)
connect2 >> extract_grid

parison = vtkGeometryFilter()
extract_grid >> parison

normals2 = vtkPolyDataNormals(feature_angle=60)
parison >> normals2

lut = vtkLookupTable(hue_range=(0.0, 0.66667))

parison_mapper = vtkPolyDataMapper(lookup_table=lut, scalar_range=(0.12, 1.0))
normals2 >> parison_mapper

parison_actor = vtkActor(mapper=parison_mapper)
```

In this example, we use cell clipping (i.e., using cell ids) in combination with a connectivity filter to extract portions of the mesh. Similarly, we could use point ids and a geometric extent to extract portions of the mesh. The `vtkConnectivityFilter` (and a related class `vtkPolyDataConnectivityFilter`) are used to extract connected portions of a dataset. (Cells are connected when they share points.) The `"SpecifiedRegions"` method indicates to the filter which connected region to extract. By default, the connectivity filters extract the largest connected regions encountered. However, it is also possible to specify a particular region as this example does, which of course requires some experimentation to determine which region is which.

### Thresholding

Thresholding is one of the most fundamental filtering operations: it extracts the subset of cells (or points) from a dataset whose scalar values satisfy a criterion. VTK provides two complementary filters: `vtkThreshold`, which operates on cells and produces a `vtkUnstructuredGrid`, and `vtkThresholdPoints`, which operates on points and produces `vtkPolyData`.

`vtkThreshold` uses `threshold_function` to select one of three modes.

| Mode | Bound properties | Scalar values that pass |
|------|------------------|-------------------------|
| `THRESHOLD_BETWEEN` | `lower_threshold`, `upper_threshold` | lower ≤ value ≤ upper |
| `THRESHOLD_LOWER` | `lower_threshold` | value ≤ lower |
| `THRESHOLD_UPPER` | `upper_threshold` | value ≥ upper |

By default, `vtkThreshold` uses point scalars to decide whether a cell passes. A cell passes when **all** its points satisfy the criterion (the `AllScalars` mode). Set `all_scalars=False` to pass a cell when **any** point satisfies the criterion. To threshold cell data, set `input_arrays={"scalars": (name, "cells")}`. The [wall-thickness example](#working-with-data-attributes) uses this selection.

The following example thresholds a sampled quadric to keep cells with scalars in [0.5, 1.0] (see <a :href="withBase('/guide/examples/chapter-05/examples/threshold.py')" download><code>examples/threshold.py</code></a>).

```python
from vtkmodules.vtkCommonDataModel import vtkQuadric
from vtkmodules.vtkFiltersCore import vtkThreshold
from vtkmodules.vtkFiltersGeometry import vtkGeometryFilter
from vtkmodules.vtkImagingHybrid import vtkSampleFunction

quadric = vtkQuadric(coefficients=(0.5, 1.0, 0.2, 0.0, 0.1, 0.0, 0.0, 0.2, 0.0, 0.0))

sample = vtkSampleFunction(
    sample_dimensions=(30, 30, 30),
    implicit_function=quadric,
    compute_normals=False,
)

thresh = vtkThreshold(
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.5,
    upper_threshold=1.0,
)
sample >> thresh

# vtkThreshold always produces vtkUnstructuredGrid — convert for rendering
surface = vtkGeometryFilter()
thresh >> surface
```

For point-based thresholding, `vtkThresholdPoints` extracts the points that pass as vertices. This is useful for scatter plots. The example keeps points whose scalar value is at least 0.8.

```python
from vtkmodules.vtkFiltersCore import vtkThresholdPoints

thresh_pts = vtkThresholdPoints(
    threshold_function=vtkThresholdPoints.THRESHOLD_UPPER, upper_threshold=0.8,
)
sample >> thresh_pts
```

<img src="./figures/Figure_5-10.png" alt="Thresholding a sampled quadric function" width="800" height="400" loading="lazy" decoding="async">

*Figure 5–10 Thresholding a sampled quadric function. On the left, `vtkThreshold` extracts cells with scalars in [0.5, 1.0]. On the right, `vtkThresholdPoints` extracts points with scalars ≥ 0.8.*

> **See also:** The [VTK Examples](https://examples.vtk.org/site/Python/) site has additional threshold examples.

### Warping

Warping displaces points in a dataset by scalar or vector values, turning abstract data into 3D surface deformations. Two filters are commonly used: `vtkWarpScalar` displaces points along a normal direction proportional to a scalar value, and `vtkWarpVector` displaces points by a vector field.

**vtkWarpScalar.** This filter is especially useful for creating elevation maps from image data — each point is moved along its normal (or a specified direction) by an amount proportional to its scalar value. The `ScaleFactor` controls the magnitude of the displacement. If the input does not have normals, the displacement defaults to the Z direction.

The following example creates a plane with elevation scalars and warps it into a 3D surface (see <a :href="withBase('/guide/examples/chapter-05/examples/warp_scalar.py')" download><code>examples/warp_scalar.py</code></a>).

```python
from vtkmodules.vtkFiltersCore import vtkElevationFilter
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersSources import vtkPlaneSource

plane = vtkPlaneSource(resolution=(40, 40))

elevation = vtkElevationFilter(low_point=(0, 0, 0), high_point=(0, 1, 0), scalar_range=(0, 1))
plane >> elevation

warp = vtkWarpScalar(scale_factor=0.3)
elevation >> warp
```

**vtkWarpVector.** This filter displaces each point by its associated vector value. It is commonly used to visualize displacement fields from finite element analysis — the vectors represent how much each node moved under load.

```python
from vtkmodules.vtkFiltersGeneral import vtkWarpVector

warp = vtkWarpVector(scale_factor=1.0)
reader >> warp
```

The `ScaleFactor` scales the displacement vectors uniformly. Setting it to a larger value exaggerates the deformation for visualization purposes, while a value of 1.0 shows the actual displacement magnitude.

<img src="./figures/Figure_5-11.png" alt="Warping geometry by data values" width="800" height="400" loading="lazy" decoding="async">

*Figure 5–11 Warping geometry by data values. Left: `vtkWarpScalar` displaces a plane along Z by its elevation scalar. Right: `vtkWarpVector` deforms a sphere by a radial displacement field, creating a star-like shape.*

> **See also:** [WarpVector](https://examples.vtk.org/site/Python/PolyData/WarpVector/) on the VTK Examples site.

### Computing Derived Quantities

`vtkArrayCalculator` evaluates mathematical expressions on data arrays to produce new arrays. This is useful for computing derived quantities — strain from displacement, speed from velocity components, or any custom formula — without writing a custom filter. The calculator operates on either point data or cell data, and supports standard functions (`sin`, `cos`, `exp`, `log`, `sqrt`, `abs`, etc.) along with arithmetic operators, `min`, `max`, and the cross/dot products `cross(v1,v2)` and `dot(v1,v2)` for vector arrays.

The following example computes `sin(Elevation * pi)` on a plane with elevation scalars (see <a :href="withBase('/guide/examples/chapter-05/examples/array_calculator.py')" download><code>examples/array_calculator.py</code></a>).

```python
from vtkmodules.vtkFiltersCore import vtkArrayCalculator, vtkElevationFilter
from vtkmodules.vtkFiltersSources import vtkPlaneSource

plane = vtkPlaneSource(resolution=(40, 40))

elevation = vtkElevationFilter(low_point=(0, 0, 0), high_point=(0, 1, 0), scalar_range=(0, 1))
plane >> elevation

calc = vtkArrayCalculator(
    attribute_type="PointData", function="sin(Elevation * 3.14159265)",
    result_array_name="SineElevation",
)
elevation >> calc
calc.AddScalarArrayName("Elevation")
```

Call `AddScalarArrayName()` or `AddVectorArrayName()` for each input array your expression references. The expression string uses these array names as variables. The result is stored as a new array with the name given by `SetResultArrayName()`. By default the calculator processes point data; use `SetAttributeTypeToCellData()` to operate on cell data instead.

> **See also:** The [VTK Examples](https://examples.vtk.org/site/Python/) site has additional calculator examples.

### Connectivity Analysis

When a dataset contains multiple disconnected components — for example, after thresholding or clipping — `vtkConnectivityFilter` identifies the connected regions. It accepts any `vtkDataSet` as input and produces a `vtkUnstructuredGrid` with region labels.

Set the filter’s `extraction_mode` property to select the regions to extract.

| Mode | `extraction_mode` | Effect |
|------|--------|--------|
| All regions | `"AllRegions"` | Labels every region; use with `color_regions=True` |
| Largest region | `"LargestRegion"` | Keeps only the largest connected component |
| Specified regions | `"SpecifiedRegions"` | Keeps regions added via `AddSpecifiedRegion(id)` |
| Closest point | `"ClosestPointRegion"` | Keeps the region closest to a given point |

The following example thresholds a sampled quadric to produce disconnected pieces, then colors them by region ID (see <a :href="withBase('/guide/examples/chapter-05/examples/connectivity.py')" download><code>examples/connectivity.py</code></a>).

```python
from vtkmodules.vtkFiltersCore import vtkConnectivityFilter, vtkThreshold

thresh = vtkThreshold(
    threshold_function=vtkThreshold.THRESHOLD_BETWEEN, lower_threshold=0.8,
    upper_threshold=1.5,
)
sample >> thresh

conn = vtkConnectivityFilter(extraction_mode="AllRegions", color_regions=True)
thresh >> conn
```

With `color_regions=True`, the filter adds a `RegionId` array to the point data, which can be used to color-map each region distinctly. For polygonal data specifically, `vtkPolyDataConnectivityFilter` offers the same functionality with better performance since it avoids the overhead of unstructured grid output.

> **See also:** [ConnectivityFilter](https://examples.vtk.org/site/Python/Filtering/ConnectivityFilter/) on the VTK Examples site.

### Data Resampling

Resampling transfers data values from one mesh onto a different mesh topology. This is common when comparing simulations run on different grids, or when converting irregular meshes to regular grids for image-based processing.

**vtkResampleToImage** converts any `vtkDataSet` into a `vtkImageData` by sampling on a uniform grid. Set `sampling_dimensions` to the desired number of samples along each axis. Points outside the input dataset are marked with a `vtkValidPointMask` array (0 = outside, 1 = valid), which you can use to threshold away invalid regions.

```python
from vtkmodules.vtkFiltersCore import vtkResampleToImage

resample = vtkResampleToImage(sampling_dimensions=(40, 40, 40))
source >> resample
```

**vtkResampleWithDataSet** is the more general form: it resamples one dataset onto the point locations of another dataset (of any type). This is useful for transferring data between meshes of different topology.

```python
from vtkmodules.vtkFiltersCore import vtkResampleWithDataSet

resample = vtkResampleWithDataSet(
    source_connection=source_data.output_port,  # data to sample from
)
target_mesh >> resample  # geometry to sample onto
```

Both filters use `vtkProbeFilter` internally. If you need more control over the probing process — such as handling tolerance, using a specific locator, or probing at explicit point locations — use `vtkProbeFilter` directly. See <a :href="withBase('/guide/examples/chapter-05/examples/resample_to_image.py')" download><code>examples/resample_to_image.py</code></a> for a complete working example.

<img src="./figures/Figure_5-12.png" alt="Computing derived quantities, connectivity analysis, and data resampling" width="1200" height="400" loading="lazy" decoding="async">

*Figure 5–12 Computing derived quantities, connectivity analysis, and data resampling. Left: `vtkArrayCalculator` computes sin(Elevation * pi). Middle: `vtkConnectivityFilter` colors disconnected regions. Right: `vtkResampleToImage` resamples an unstructured grid onto a regular image grid.*

> **See also:** The [VTK Examples](https://examples.vtk.org/site/Python/) site has additional resampling examples.

## 5.2 Visualizing Polygonal Data

Polygonal data (vtkPolyData) is an important form of visualization data. Its importance is due to its use as the geometry interface into the graphics hardware/rendering engine. Other data types must be converted into polygonal data in order to be rendered (with the exception of vtkImageData which uses special imaging or volume rendering techniques). You may wish to refer to "Extract Cells as Polygonal Data" above to see how this conversion is performed. Polygonal data (vtkPolyData) consists of combinations of vertices and polyvertices; lines and polylines; triangles, quadrilaterals, and polygons; and triangle strips. Most filters (that input vtkPolyData) will process any combination of this data; however, some filters (like vtkDecimatePro and vtkTubeFilter) will only process portions of the data (triangle meshes and lines).

### Manually Create vtkPolyData

Polygonal data can be constructed several different ways. Typically, you'll create a vtkPoints to represent the points, and then one to four vtkCellArrays to represent vertex, line, polygon, and triangle strip connectivity. Here's an example (see <a :href="withBase('/guide/examples/chapter-05/examples/create_strip.py')" download><code>examples/create_strip.py</code></a>). It creates a vtkPolyData with a single triangle strip.

```python
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkProperty

points = vtkPoints()
points.InsertPoint(0, 0.0, 0.0, 0.0)
points.InsertPoint(1, 0.0, 1.0, 0.0)
points.InsertPoint(2, 1.0, 0.0, 0.0)
points.InsertPoint(3, 1.0, 1.0, 0.0)
points.InsertPoint(4, 2.0, 0.0, 0.0)
points.InsertPoint(5, 2.0, 1.0, 0.0)
points.InsertPoint(6, 3.0, 0.0, 0.0)
points.InsertPoint(7, 3.0, 1.0, 0.0)

strips = vtkCellArray()
strips.InsertNextCell(8)  # number of points
for i in range(8):
    strips.InsertCellPoint(i)

profile = vtkPolyData(points=points, strips=strips)

mapper = vtkPolyDataMapper()
profile >> mapper

strip_actor = vtkActor(mapper=mapper, property=vtkProperty(color=(0.3800, 0.7000, 0.1600)))
```

In C++, here's another example showing how to create a cube. This time we create six quadrilateral polygons, as well as scalar values at the vertices of the cube.

<img src="./figures/Figure_5-13.png" alt="Comparing a mesh with and without surface normals" width="1276" height="702" loading="lazy" decoding="async">

*Figure 5–13 Comparing a mesh with and without surface normals.*

```cpp
static double x[8][3]={{0,0,0}, {1,0,0}, {1,1,0}, {0,1,0},
                       {0,0,1}, {1,0,1}, {1,1,1}, {0,1,1}};

static vtkIdType pts[6][4]={{0,1,2,3}, {4,5,6,7}, {0,1,5,4},
                            {1,2,6,5}, {2,3,7,6}, {3,0,4,7}};

vtkNew<vtkPolyData> cube;
vtkNew<vtkPoints> points;
vtkNew<vtkCellArray> polys;
vtkNew<vtkFloatArray> scalars;

// Load the point, cell, and data attributes.
for (int i = 0; i < 8; i++) points->InsertPoint(i, x[i]);
for (int i = 0; i < 6; i++) polys->InsertNextCell(4, pts[i]);
for (int i = 0; i < 8; i++) scalars->InsertTuple1(i, i);

// We now assign the pieces to the vtkPolyData.
cube->SetPoints(points);
cube->SetPolys(polys);
cube->GetPointData()->SetScalars(scalars);
```

vtkPolyData can be constructed with any combination of vertices, lines, polygons, and triangle strips. Also, vtkPolyData supports an extensive set of operators that allows you to edit and modify the underlying structure.

### Generate Surface Normals

When you render a polygonal mesh, you may find that the image clearly shows the faceted nature of the mesh (Figure 5–13). The image can be improved by using Gouraud shading (see [actor properties in Chapter 4](./basics#_4-7-controlling-3d-props)). However, Gouraud shading depends on the existence of normals at each point in the mesh. The vtkPolyDataNormals filter can be used to generate normals on the mesh. Two important instance variables are Splitting and FeatureAngle. If splitting is on, feature edges (defined as edges where the polygonal normals on either side of the edge make an angle greater than or equal to the feature angle) are "split," that is, points are duplicated along the edge, and the mesh is separated on either side of the feature edge (see The Visualization Toolkit text). This creates new points, but allows sharp corners to be rendered crisply.

Another important instance variable is FlipNormals. Invoking FlipNormalsOn() causes the filter to reverse the direction of the normals (and the ordering of the polygon connectivity list).

### Decimation



<img src="./figures/Figure_5-14.png" alt="Triangle mesh before (left) and after (right) 90% decimation" width="968" height="536" loading="lazy" decoding="async">

*Figure 5–14 Triangle mesh before (left) and after (right) 90% decimation.*

Polygonal data, especially triangle meshes, are a common form of graphics data. Filters such as vtkContourFilter generate triangle meshes. Often, these meshes are quite large and cannot be rendered or processed quickly enough for interactive application. Decimation techniques have been developed to address this problem. Decimation, also referred to as polygonal reduction, mesh simplification, or multiresolution modeling, is a process to reduce the number of triangles in a triangle mesh, while maintaining a faithful approximation to the original mesh. VTK supports three decimation methods: vtkDecimatePro, vtkQuadricClustering, and vtkQuadricDecimation. All are similar in usage and application, although they each offer advantages and disadvantages as follows:
- vtkDecimatePro is relatively fast and has the ability to modify topology during the reduction process. It uses an edge collapse process to eliminate vertices and triangles. Its error metric is based on distance to plane/distance to edge. A nice feature of vtkDecimatePro is that you can achieve any level of reduction requested, since the algorithm will begin tearing the mesh into pieces to achieve this (if topology modification is allowed).
- vtkQuadricDecimation uses the quadric error measure proposed by Garland and Heckbert in Siggraph '97 Surface Simplification Using Quadric Error Metrics. It uses an edge collapse to eliminate vertices and triangles. The quadric error metric is generally accepted as one of the better error metrics.
- vtkQuadricClustering is the fastest algorithm. It is based on the algorithm presented by Peter Lindstrom in his Siggraph 2000 paper Out-of-Core Simplification of Large Polygonal Models. It is capable of quickly reducing huge meshes, and the class supports the ability to process pieces of a mesh (using the StartAppend(), Append(), and EndAppend() methods). This enables the user to avoid reading an entire mesh into memory. This algorithm works well with large meshes; the triangulation process does not work well as meshes become smaller. (Combining this algorithm with one of the other algorithms is a good approach.) Here's an example using vtkDecimatePro (see <a :href="withBase('/guide/examples/chapter-05/examples/deci_fran.py')" download><code>examples/deci_fran.py</code></a> and Figure 5–14).

<img src="./figures/Figure_5-15.png" alt="Smoothing a polygonal mesh" width="1014" height="577" loading="lazy" decoding="async">

*Figure 5–15 Smoothing a polygonal mesh. Right image shows the effect of smoothing.*

```python
from vtkmodules.vtkFiltersCore import vtkDecimatePro, vtkPolyDataNormals
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkProperty

deci = vtkDecimatePro(target_reduction=0.9, preserve_topology=True)
fran >> deci

normals = vtkPolyDataNormals(flip_normals=True)
fran >> normals

fran_mapper = vtkPolyDataMapper()
normals >> fran_mapper

fran_actor = vtkActor(mapper=fran_mapper, property=vtkProperty(color=(1.0, 0.49, 0.25)))
```

Two important instance variables of vtkDecimatePro are TargetReduction and PreserveTopology. The TargetReduction is the requested amount of reduction (e.g., a value of 0.9 means that we wish to reduce the number of triangles in the mesh by 90%). Depending on whether you allow topology to change or not (PreserveTopologyOn/Off()), you may or may not achieve the requested reduction. If PreserveTopology is off, then vtkDecimatePro will give you the requested reduction.

A final note: the decimation filters take triangle data as input. If you have a polygonal mesh you can convert the polygons to triangles with vtkTriangleFilter.

### Smooth Mesh

Polygonal meshes often contain noise or excessive roughness that affect the quality of the rendered image. For example, isosurfacing low resolution data can show aliasing, or stepping effects. One way to treat this problem is to use smoothing. Smoothing is a process that adjusts the positions of points to reduce the noise content in the surface.

VTK offers two smoothing objects: vtkSmoothPolyDataFilter and vtkWindowedSincPolyDataFilter. Of the two, the vtkWindowedSincPolyDataFilter gives the best results and is slightly faster. The following example (see <a :href="withBase('/guide/examples/chapter-05/examples/smooth_fran.py')" download><code>examples/smooth_fran.py</code></a>) shows how to use the smoothing filter. The example is the same as the one in the previous section, except that a smoothing filter has been added. Figure 5–15 shows the effects of smoothing on the decimated mesh.

```python
from vtkmodules.vtkFiltersCore import (
    vtkDecimatePro, vtkPolyDataNormals, vtkSmoothPolyDataFilter,
)
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkProperty

# Decimate and smooth data
deci = vtkDecimatePro(target_reduction=0.9, preserve_topology=True)
fran >> deci

smoother = vtkSmoothPolyDataFilter(number_of_iterations=50)
deci >> smoother

normals = vtkPolyDataNormals(flip_normals=True)
smoother >> normals

fran_mapper = vtkPolyDataMapper()
normals >> fran_mapper

fran_actor = vtkActor(mapper=fran_mapper, property=vtkProperty(color=(1.0, 0.49, 0.25)))
```

Both smoothing filters are used similarly. There are optional methods for controlling the effects of smoothing along feature edges and on boundaries. Check the online documentation for more information.

### Clip Data

Clipping, like cutting (see "Cutting" above), uses an implicit function to define a surface with which to clip. Clipping separates a polygonal mesh into pieces, as shown in Figure 5–16. Clipping will break polygonal primitives into separate parts on either side of the clipping surface. Like cutting, clipping allows you to set a clip value defining the value of the implicit clipping function. The following example uses a plane to clip a polygonal model of a cow. The clip value is used to move the plane along its normal so that the model can be clipped at different locations (see <a :href="withBase('/guide/examples/chapter-05/examples/clip_cow.py')" download><code>examples/clip_cow.py</code></a>).

<img src="./figures/Figure_5-16.png" alt="Clipping a model" width="694" height="535" loading="lazy" decoding="async">

*Figure 5–16 Clipping a model.*

```python
from vtkmodules.util.execution_model import select_ports
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkClipPolyData, vtkPolyDataNormals
from vtkmodules.vtkIOGeometry import vtkBYUReader
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkProperty

# Read the polygonal data and generate vertex normals.
cow = vtkBYUReader(geometry_file_name="data/cow.g")

cow_normals = vtkPolyDataNormals()
cow >> cow_normals

# Define a clip plane to clip the cow in half
plane = vtkPlane(origin=(0.25, 0, 0), normal=(-1, -1, 0))

clipper = vtkClipPolyData(clip_function=plane, generate_clipped_output=True, value=0.5)
cow_normals >> clipper

clip_mapper = vtkPolyDataMapper()
clipper >> clip_mapper

clip_actor = vtkActor(mapper=clip_mapper, property=vtkProperty(color=(0.26, 0.44, 0.56)))

# Create the rest of the cow in wireframe
rest_mapper = vtkPolyDataMapper()
select_ports(clipper, 1) >> rest_mapper

rest_actor = vtkActor(mapper=rest_mapper, property=vtkProperty(representation="Wireframe"))
```

With `generate_clipped_output=True`, the second output holds the clipped-away polygons, shown here in wireframe. Changing `clipper.value` shifts the cut parallel to the original plane. Moving the plane’s origin also shifts the cut.

### Generate Texture Coordinates

Several filters are available to generate texture coordinates: vtkTextureMapToPlane, vtkTextureMapToCylinder, and vtkTextureMapToSphere. These objects generate texture coordinates based on a planar, cylindrical, and spherical coordinate system, respectively. Also, the class vtkTransformTextureCoords allows you to position the texture map on the surface by translating and scaling the texture coordinates. The following example shows using vtkTextureMapToCylinder to create texture coordinates for an unstructured grid generated from the vtkDelaunay3D object (see <a :href="withBase('/guide/examples/chapter-05/examples/texture_coords.py')" download><code>examples/texture_coords.py</code></a>).

```python
from vtkmodules.vtkFiltersCore import vtkDelaunay3D
from vtkmodules.vtkFiltersTexture import (
    vtkTextureMapToCylinder, vtkTransformTextureCoords,
)
from vtkmodules.vtkFiltersSources import vtkPointSource
from vtkmodules.vtkIOImage import vtkBMPReader
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkDataSetMapper, vtkTexture,
)

sphere = vtkPointSource(number_of_points=25)

delny = vtkDelaunay3D(tolerance=0.01)
sphere >> delny

tmapper = vtkTextureMapToCylinder(prevent_seam=True)
delny >> tmapper

xform = vtkTransformTextureCoords(scale=(4, 4, 1))
tmapper >> xform

mapper = vtkDataSetMapper()
xform >> mapper

bmp_reader = vtkBMPReader(file_name="data/masonry.bmp")

atext = vtkTexture(interpolate=True)
bmp_reader >> atext

triangulation = vtkActor(mapper=mapper, texture=atext)
```

In this example a random set of points in the unit sphere is triangulated. The triangulation then has texture coordinates generated over it. These texture coordinates are then scaled in the i-j texture coordinate directions in order to cause texture repeats. Finally, a texture map is read in and assigned to the actor.

(As a side note: instances of vtkDataSetMapper are mappers that accept any type of data as input. They use an internal instance of vtkGeometryFilter followed by vtkPolyDataMapper to convert the data into polygonal primitives that can then be passed to the rendering engine. See "Extract Cells as Polygonal Data" above for further information.)

<img src="./figures/Figure_5-17.png" alt="Transforming texture coordinates" width="589" height="720" loading="lazy" decoding="async">

*Figure 5–17 Transforming texture coordinates.*

## 5.3 Visualizing Structured Grids

Structured grids are regular in topology, and irregular in geometry (see Figure 3–2(c)). Structured grids are often used in numerical analysis (e.g., computational fluid dynamics). The vtkStructuredGrid dataset is composed of hexahedral (vtkHexahedron) or quadrilateral (vtkQuad) cells.

### Manually Create vtkStructuredGrid
Structured grids are created by specifying grid dimensions (to define topology) along with a vtkPoints object defining the x-y-z point coordinates (to define geometry).

```python
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkStructuredGrid

points = vtkPoints()
points.InsertPoint(0, 0.0, 0.0, 0.0)
# ... insert remaining points ...

sgrid = vtkStructuredGrid(dimensions=(13, 11, 11), points=points)
```
Make sure that the number of points in the vtkPoints object is consistent with the number of points defined by the product of the three dimension values in the i, j, and k topological directions.

### Extract Computational Plane

In most cases, structured grids are processed by filters that accept vtkDataSet as input (see Section 5.1). One filter that directly accepts vtkStructuredGrid as input is the vtkStructuredGridGeometryFilter. This filter is used to extract pieces of the grid as points, lines, or polygonal "planes", depending on the specification of the Extent instance variable. (Extent is a 6-vector that describes a (i<sub>min</sub>, i<sub>max</sub>, j<sub>min</sub>, j<sub>max</sub>, k<sub>min</sub>, k<sub>max</sub>) topological region.)

In the following example, we read a structured grid, extract three planes, and warp the planes with the associated vector data (see <a :href="withBase('/guide/examples/chapter-05/examples/warp_comb.py')" download><code>examples/warp_comb.py</code></a>).

```python
from vtkmodules.vtkFiltersCore import vtkAppendPolyData, vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkStructuredGridGeometryFilter
from vtkmodules.vtkIOParallel import vtkMultiBlockPLOT3DReader
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper

pl3d = vtkMultiBlockPLOT3DReader(
    xyz_file_name="data/combxyz.bin",
    q_file_name="data/combq.bin",
    scalar_function_number=100,
    vector_function_number=202,
)
block = pl3d().GetBlock(0)

plane = vtkStructuredGridGeometryFilter(extent=(10, 10, 1, 100, 1, 100))
block >> plane

plane2 = vtkStructuredGridGeometryFilter(extent=(30, 30, 1, 100, 1, 100))
block >> plane2

plane3 = vtkStructuredGridGeometryFilter(extent=(45, 45, 1, 100, 1, 100))
block >> plane3

append_f = vtkAppendPolyData()
plane >> append_f
plane2 >> append_f
plane3 >> append_f

warp = vtkWarpScalar(use_normal=True, normal=(1.0, 0.0, 0.0), scale_factor=2.5)
append_f >> warp

normals = vtkPolyDataNormals(feature_angle=60)
warp >> normals

plane_mapper = vtkPolyDataMapper(scalar_range=block.scalar_range)
normals >> plane_mapper

plane_actor = vtkActor(mapper=plane_mapper)
```

### Subsampling Structured Grids

Structured grids can be subsampled like image data can be (see [Chapter 6](./image-processing)). The vtkExtractGrid performs the subsampling and data extraction.

```python
from vtkmodules.vtkFiltersExtraction import vtkExtractGrid

extract = vtkExtractGrid(
    voi=(30, 30, -1000, 1000, -1000, 1000), sample_rate=(1, 2, 3), include_boundary=True,
)
block >> extract
```

In this example, a subset of the original structured grid (which has dimensions 57x33x25) is extracted with a sampling rate of (1,2,3) resulting in a structured grid with dimensions (1,17,9). The IncludeBoundaryOn method makes sure that the boundary is extracted even if the sampling rate does not pick up the boundary.

## 5.4 Visualizing Rectilinear Grids

Rectilinear grids are regular in topology, and semi-regular in geometry (see Figure 3–2(b)). Rectilinear grids are often used in numerical analysis. The vtkRectilinearGrid dataset is composed of voxel (vtkVoxel) or pixel (vtkPixel) cells.

### Manually Create vtkRectilinearGrid
Rectilinear grids are created by specifying grid dimensions (to define topology) along with three scalar arrays to define point coordinates along the x-y-z axes (to define geometry).

```cpp
vtkNew<vtkFloatArray> xCoords;
for (int i = 0; i < 47; i++) xCoords->InsertNextValue(x[i]);

vtkNew<vtkFloatArray> yCoords;
for (int i = 0; i < 33; i++) yCoords->InsertNextValue(y[i]);

vtkNew<vtkFloatArray> zCoords;
for (int i = 0; i < 44; i++) zCoords->InsertNextValue(z[i]);

vtkNew<vtkRectilinearGrid> rgrid;
rgrid->SetDimensions(47, 33, 44);
rgrid->SetXCoordinates(xCoords);
rgrid->SetYCoordinates(yCoords);
rgrid->SetZCoordinates(zCoords);
```

Make sure that the number of scalars in the x, y, and z directions equals the three dimension values in the i, j, and k topological directions.

### Extract Computational Plane

In most cases, rectilinear grids are processed by filters that accept vtkDataSet as input (see Section 5.1). One filter that directly accepts vtkRectilinearGrid as input is the vtkRectilinearGridGeometryFilter. This filter is used to extract pieces of the grid as points, lines, or polygonal "planes", depending on the specification of the Extent instance variable. (Extent is a 6-vector that describes a (i<sub>min</sub>, i<sub>max</sub>, j<sub>min</sub>, j<sub>max</sub>, k<sub>min</sub>, k<sub>max</sub>) topological region.) We extract a plane as follows:

```cpp
vtkNew<vtkRectilinearGridGeometryFilter> plane;
plane->SetInputData(rgrid);
plane->SetExtent(0, 46, 16, 16, 0, 43);
```

## 5.5 Visualizing Unstructured Grids

Unstructured grids are irregular in both topology and geometry (see Figure 3–2(f)). Unstructured grids are often used in numerical analysis (e.g., finite element analysis). Any and all cell types can be represented in an unstructured grid.

### Manually Create vtkUnstructuredGrid

Unstructured grids are created by defining geometry via a vtkPoints instance, and defining topology by inserting cells.

```python
import numpy as np
from vtkmodules.vtkCommonDataModel import VTK_TETRA, vtkUnstructuredGrid

xyz = np.array([(0, 0, 0), (1, 0, 0), (0.5, 1, 0), (0.5, 0.5, 1)], dtype=np.float32)
a_tetra_grid = vtkUnstructuredGrid(points=xyz)
a_tetra_grid.AllocateExact(1, 4)
a_tetra_grid.InsertNextCell(VTK_TETRA, 4, (0, 1, 2, 3))
```

Reserve connectivity before inserting a batch of cells. Here, `AllocateExact(1, 4)` reserves space for one tetrahedron and its four point IDs. If only an estimate is available, use `AllocateEstimate(number_of_cells, maximum_cell_size)`.

### Contour Unstructured Grids

A special contouring class is available to generate isocontours for unstructured grids.

Connect the mesh to `vtkContourFilter`. For supported linear 3D cells and scalar arrays it delegates to `vtkContour3DLinearGrid`, which can use multiple CPU threads. Other unstructured grids use `vtkContourGrid`. [Contouring linear cells](https://vtk.org/doc/nightly/html/classvtkContour3DLinearGrid.html)

## 5.6 Performance Notes

VTK includes a number of high-performance filter implementations that can dramatically improve throughput on large datasets. In many cases these optimizations are applied transparently — you use the familiar filter interface and VTK selects the fast path internally. This section highlights the most important performance features and offers guidance on filter selection.

### FlyingEdges vs. Marching Cubes

The classic Marching Cubes algorithm for isosurface extraction has been largely superseded in VTK by the **Flying Edges** algorithm (`vtkFlyingEdges3D` for 3D volumes, `vtkFlyingEdges2D` for 2D images). Flying Edges avoids the overhead of hash-based point merging and uses a multi-pass design that parallelizes well across CPU cores.

For an image with numeric point scalars, `vtkContourFilter` uses synchronized templates by default. Setting `fast_mode=True` selects Flying Edges for an eligible 2D image or a 3D image with triangle generation enabled. For a pipeline that always takes a 3D image, select the algorithm directly. The wavelet below produces 8,892 triangles across two contours. [Fast mode settings](https://vtk.org/doc/nightly/html/classvtkContourFilter.html)

```python
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D
from vtkmodules.vtkImagingCore import vtkRTAnalyticSource

contours = vtkFlyingEdges3D(input_arrays={"scalars": "RTData"}, contour_values=[150, 200])
mesh = (vtkRTAnalyticSource() >> contours)()
print(mesh.number_of_cells)
```

Flying Edges can retain zero-area triangles, which matters if the next step measures mesh quality.

### SMP-Accelerated Filters

Filters built on `vtkSMPTools` can divide work across CPU threads. The active backend determines how they execute. A sequential backend uses one thread. Parallel backends include STDThread, TBB, and OpenMP when the build provides them. Call `vtkSMPTools.GetBackend()` to see which is active. [Shared-memory parallelism](https://docs.vtk.org/en/latest/design_documents/smptools.html)

Key SMP-accelerated filters include:

| Filter | Benefit |
|--------|---------|
| `vtkFlyingEdges3D` / `2D` | Parallel isosurface generation |
| `vtkPlaneCutter` | Parallel plane cutting (preferred over `vtkCutter` for plane cuts) |
| `vtkContour3DLinearGrid` | Parallel contouring for supported linear unstructured cells |
| `vtkStaticPointLocator` | Parallel locator construction |
| `vtkStaticCellLocator` | Parallel locator construction |

You can control the number of threads globally:

```python
from vtkmodules.vtkCommonCore import vtkSMPTools

vtkSMPTools.SetBackend("STDThread")  # or "TBB", "OpenMP"
vtkSMPTools.Initialize(8)            # use 8 threads
```

### Static Locators

When performing many spatial queries — closest point, point-in-cell, ray intersection — the choice of locator matters. VTK's **static locators** (`vtkStaticPointLocator`, `vtkStaticCellLocator`) build their search structures using parallel (SMP) algorithms and are significantly faster to construct than their incremental counterparts (`vtkPointLocator`, `vtkCellLocator`). The trade-off is that static locators do not support incremental insertion; they must be built all at once from existing data.

Use static locators when:
- The dataset does not change between queries (most common case)
- You are performing many queries (e.g., probing at thousands of points)
- Construction time is a bottleneck

```python
from vtkmodules.vtkCommonDataModel import vtkStaticPointLocator

locator = vtkStaticPointLocator(data_set=polydata)
locator.BuildLocator()

closest_id = locator.FindClosestPoint(x, y, z)
```

### Filter Selection Guide

The following table summarizes recommended filters for common visualization tasks and their supported input types.

| Task | Recommended Filter | Input Type |
|------|--------------------|------------|
| Isosurface (image data) | `vtkFlyingEdges3D` or `vtkContourFilter` | `vtkImageData` |
| Isosurface (unstructured) | `vtkContourFilter` | `vtkUnstructuredGrid` |
| Plane cut | `vtkPlaneCutter` (SMP) | Any `vtkDataSet` |
| General cut (implicit function) | `vtkCutter` | Any `vtkDataSet` |
| Clip polydata | `vtkClipPolyData` | `vtkPolyData` |
| Clip any dataset | `vtkTableBasedClipDataSet` | Any `vtkDataSet` |
| Threshold (cells) | `vtkThreshold` | Any `vtkDataSet` |
| Threshold (points) | `vtkThresholdPoints` | Any `vtkDataSet` |
| Extract connected regions | `vtkConnectivityFilter` | Any `vtkDataSet` |
| Extract connected regions (polydata) | `vtkPolyDataConnectivityFilter` | `vtkPolyData` |
| Resample to image grid | `vtkResampleToImage` | Any `vtkDataSet` |
| Resample between meshes | `vtkResampleWithDataSet` | Any `vtkDataSet` |
| Probe at points | `vtkProbeFilter` | Any `vtkDataSet` |
| Decimate triangle mesh | `vtkQuadricDecimation` | `vtkPolyData` (triangles) |
| Smooth triangle mesh | `vtkWindowedSincPolyDataFilter` | `vtkPolyData` |
| Compute derived arrays | `vtkArrayCalculator` | Any `vtkDataSet` |
| Streamlines | `vtkStreamTracer` | Any `vtkDataSet` with vectors |
| Warp by scalar | `vtkWarpScalar` | Any `vtkPointSet` |
| Warp by vector | `vtkWarpVector` | Any `vtkPointSet` |

## 5.7 Custom Python Filters

VTK's Python wrapping lets you go beyond using built-in filters — you can create your own sources and filters in pure Python that participate fully in the VTK pipeline. The key base class is `VTKPythonAlgorithmBase` from `vtkmodules.util.vtkAlgorithm`.

### Writing a Custom Source

A source has no input ports and generates data from scratch. Subclass `VTKPythonAlgorithmBase` with `nInputPorts=0` and implement `RequestData()` to fill the output data object. The following example generates a 3D spiral polyline with scalar data (see <a :href="withBase('/guide/examples/chapter-05/examples/python_source.py')" download><code>examples/python_source.py</code></a> and Figure 5–18).

```python
import numpy as np
from vtkmodules.util.vtkAlgorithm import VTKPythonAlgorithmBase
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData


class SpiralSource(VTKPythonAlgorithmBase):
    """Generate a polyline with a normalized parameter at each point."""

    def __init__(self, number_of_points=200, number_of_turns=5):
        super().__init__(nInputPorts=0, nOutputPorts=1, outputType="vtkPolyData")
        self.number_of_points = number_of_points
        self.number_of_turns = number_of_turns

    @property
    def number_of_points(self):
        return self._number_of_points

    @number_of_points.setter
    def number_of_points(self, count):
        if count < 2:
            raise ValueError("A spiral needs at least two points")
        self._number_of_points = count
        self.Modified()

    @property
    def number_of_turns(self):
        return self._number_of_turns

    @number_of_turns.setter
    def number_of_turns(self, turns):
        self._number_of_turns = turns
        self.Modified()

    def RequestData(self, request, in_info, out_info):
        output = vtkPolyData.GetData(out_info)
        count = self.number_of_points
        t = np.linspace(0, 1, count)
        angle = 2 * np.pi * self.number_of_turns * t
        radius = 0.5 * t
        xyz = np.column_stack((radius * np.cos(angle), radius * np.sin(angle), t))
        output.points = xyz.astype(np.float32)
        output.lines = vtkCellArray(offsets=[0, count], connectivity=np.arange(count))
        output.point_data["ArcLength"] = t.astype(np.float32)
        return 1
```

Pass the source to a view and select its named field for coloring.

```python
from vtkmodules.vtkViewsScivis import vtkScivisView

source = SpiralSource(number_of_points=500, number_of_turns=8)
view = vtkScivisView(window_title="Spiral")
view.show(source, color_array_name="ArcLength", line_width=3)
view.Start()
```

Change the spiral after construction with `source.number_of_turns = 3`. Its property setter calls `Modified()`, so the next pipeline update regenerates the points.

### Writing a Custom Filter

A filter takes one or more inputs and produces output. Set `nInputPorts=1` and specify `inputType` and `outputType`. In `RequestData()`, retrieve the input with `vtkDataObject.GetData(inInfo[0])` and fill the output. The following example computes the Euclidean distance from each point to a reference point (see <a :href="withBase('/guide/examples/chapter-05/examples/python_filter.py')" download><code>examples/python_filter.py</code></a>).

<<< @/public/guide/examples/chapter-05/examples/python_filter.py#filter{python}

Connect the filter to a sphere and color its surface representation by the new field.

<<< @/public/guide/examples/chapter-05/examples/python_filter.py#scene{python}

<img src="./figures/Figure_5-18.png" alt="Custom Python algorithms" width="800" height="400" loading="lazy" decoding="async">

*Figure 5–18 Custom Python algorithms. Left: a `SpiralSource` generates a 3D spiral polyline colored by arc length. Right: a `DistanceToPointFilter` colors a sphere by Euclidean distance to the point (1, 0, 0).*

### Pipeline Methods

Beyond `RequestData()`, you can override additional pipeline methods:

- **`RequestInformation(self, request, inInfo, outInfo)`** — Provide meta-data to downstream filters before data is requested. This is where you set the whole extent for structured data (e.g., `vtkImageData`) using `vtkStreamingDemandDrivenPipeline.WHOLE_EXTENT()`.
- **`RequestUpdateExtent(self, request, inInfo, outInfo)`** — Modify the data request going upstream. Use this to request a specific subset or time step from the input.
- **`FillInputPortInformation(self, port, info)`** — Override to accept multiple input types or set port requirements (e.g., optional ports).
- **`FillOutputPortInformation(self, port, info)`** — Override to produce a different output type than specified in the constructor.

### Using NumPy with VTK Data

In the distance filter, `np.asarray(mesh.points.data)` exposes an array with one row per point and one column per coordinate. Subtracting the reference point from each row gives displacement vectors. Taking their norms along axis 1 produces exactly one distance per point. The assignment attaches that result to the output, so the surface representation can color by name. [Move an image from NumPy into VTK](./data-objects#move-an-image-from-numpy-into-vtk)

> **See also:** The [VTK Examples](https://examples.vtk.org/site/Python/) site has additional Python algorithm examples.

This concludes our overview of visualization techniques. You may also wish to refer to the next chapter which describes image processing and volume rendering.
