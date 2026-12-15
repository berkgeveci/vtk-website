# Data Model

VTK and Tack represent scientific data from images and meshes to adaptive grids, particles, molecules, and networks. For spatial datasets, geometry gives the point locations, topology describes how they connect, and fields carry the values measured or computed there. VTK can work with data at its original resolution, in its original memory layout, and, for compatible operations, on the device where it was produced.

<script setup>
import { withBase } from 'vitepress'
</script>

## Data types

See how cell connectivity, geometry and field interpolation affect a visualization in the [Tack dataset gallery](/gallery/tack).

### Images and structured grids

Structured grids arrange points in rows, columns, and, in 3D, layers. VTK can infer the connectivity from those indices. What changes across the three types is how VTK gets the point positions.

<figure class="data-model-figure">
  <img :src="withBase('/capabilities/structured-grids.webp')" width="1200" height="380" alt="Three grids with the same rows and columns. The first has equal spacing, the second has narrower columns and rows near one corner, and the third bends around an arc." loading="lazy">
  <figcaption>Uniform, rectilinear, and curvilinear grids, left to right. The highlighted cell has the same row and column in all three.</figcaption>
</figure>

- **Uniform grids (`vtkImageData`)** compute positions from an origin, orientation, and fixed spacing along each axis. This is the compact representation for 2D rasters and 3D voxel volumes.
- **Rectilinear grids (`vtkRectilinearGrid`)** store one coordinate array per axis. Grid lines stay straight and axis-aligned, and spacing can vary from one row, column, or layer to the next.
- **Curvilinear grids (`vtkStructuredGrid`)** store a position for every point. Regular connectivity lets the grid bend, twist, or wrap around a curved domain.
- **Explicit structured grids (`vtkExplicitStructuredGrid`)** keep row, column, and layer indices and store each hexahedron’s connectivity explicitly. Adjacent indices can refer to cells with disconnected faces, as they do across a fault in a corner-point reservoir grid.

### Unstructured meshes and finite-element fields

An unstructured grid (`vtkUnstructuredGrid`) describes each cell by its type and the points it connects. One mesh can contain triangles, quads, tetrahedra, hexahedra, wedges, pyramids, and general polyhedra. Tack can represent a polyhedral mesh by its faces and store a shared face once, with its orientation for each adjoining cell.

<figure class="data-model-figure">
  <img :src="withBase('/capabilities/mixed-cell-mesh.webp')" width="1200" height="400" alt="A teal hexahedron shares its top face with a violet pyramid and a side face with an orange wedge. The same three cells are shown separated at right." loading="lazy">
  <figcaption>One unstructured mesh with three cell types. The view at right separates the hexahedron, wedge, and pyramid to show how they fit together.</figcaption>
</figure>

Tack’s higher-order finite-element model represents curved geometry and fields that vary *within* an element. Each field has its own basis and coefficients, so geometry and solution fields can use different interpolation orders. A continuous displacement field can share degrees of freedom across elements, while a discontinuous Galerkin field can retain two distinct values at a shared face. [Explore Tack’s finite-element spaces](https://kitware.github.io/tack/latest/data/higher-order/)

### AMR, octree forests, and partitions

<figure class="data-model-figure">
  <img :src="withBase('/capabilities/adaptive-meshes.webp')" width="1200" height="400" alt="Left, a rectangular patch of fine cells on a coarse grid. Right, a quadtree forest where selected cells are divided into four children and some children are refined again." loading="lazy">
  <figcaption>Block AMR refines a rectangular patch. A quadtree forest refines individual cells, with a second level of refinement in violet. Both views are 2D.</figcaption>
</figure>

- **Block-structured adaptive mesh refinement (AMR)** places fine grid patches where a solution needs more detail. The rest of the domain stays coarse. VTK’s AMR types and Tack’s AMR datasets retain the hierarchy, including which coarse cells are covered by finer patches.
- **Quadtree and octree forests** refine one cell at a time. A quadtree splits a 2D cell into four children and an octree splits a 3D cell into eight. A forest starts with multiple root cells that can refine independently. `vtkHyperTreeGrid` and Tack’s tree-based AMR represent that hierarchy directly, so a large coarse region can stay a handful of cells.
- **Composite and partitioned datasets** keep parts together while retaining their structure. A multiblock dataset can hold a fluid volume, a solid surface, and boundary patches. Partitioned datasets describe pieces of a logical mesh that can live on different ranks or devices. Global IDs and ghost markers identify shared entities and overlap.
- **Time-varying datasets** carry successive states of fields, moving geometry, or changing connectivity. A time-aware pipeline can request the state it needs for rendering, tracking particles, or comparing snapshots.

[Explore AMR hierarchies and octrees](https://kitware.github.io/tack/latest/data/amr-and-octrees/) · [Explore parallel processing in VTK](/features/parallel)

### Surfaces, paths, particles, and point clouds

`vtkPolyData` carries polygonal surfaces, polylines, and individual points. A surface can carry normals and labels, a path can carry a timestamp at each sample, and a point cloud can carry intensity and classification at each return. Particle methods add fields such as particle ID, mass, charge, or smoothing length. Tack can use implicit connectivity for clouds and work with particle neighborhoods, including smoothed particle hydrodynamics (SPH). [Explore particle data](https://kitware.github.io/tack/latest/data/particles/)

### Molecules, networks, trees, and tables

- **Molecules (`vtkMolecule`)** store atoms, their positions and atomic numbers, and bonds with their orders.
- **Directed and undirected graphs** store relationships between vertices. Vertex and edge arrays can hold attributes such as node type, link length, or flow rate.
- **Rooted trees (`vtkTree`)** store parent–child relationships, such as a phylogeny or a hierarchy of parts. Each node can carry its own attributes.
- **Tables (`vtkTable`)** hold records in named columns. Rows can represent observations, instrument readings, or catalog objects. VTK can turn spatial columns into points and use the remaining columns as attributes.
- **Multidimensional arrays (`vtkArrayData`)** bring dense or sparse arrays of arbitrary dimension into the pipeline. They can hold data such as an adjacency matrix or a tensor without first assigning it to a mesh.

[Browse VTK’s data object classes](https://vtk.org/doc/nightly/html/hierarchy.html)

## Arrays and memory

### Where values live

With Tack, the same mesh can carry arrays centered on points, cells, faces, and edges.

- **Point-centered data** holds a value or tuple at each mesh point, such as temperature or displacement at a node.
- **Cell-centered data** holds a value or tuple per cell, such as a finite-volume average or an element’s material ID.
- **Face-centered data** holds a value or tuple per mesh face, such as mass flux across a face or the normal velocity on a staggered grid.
- **Edge-centered data** holds a value or tuple per mesh edge, such as the integral of an electric field along an edge.

<figure class="data-model-figure">
  <img :src="withBase('/capabilities/point-and-cell-fields.webp')" width="1200" height="400" alt="Two grids with the same geometry. At left, markers at the vertices frame smoothly interpolated color. At right, each cell has a center marker and a single color across its area." loading="lazy">
  <figcaption>At left, VTK interpolates between values attached to points. At right, each value is attached to an entire cell, with the center marker showing which cell it belongs to.</figcaption>
</figure>

Tack can track the orientation of face data, so a flux changes sign when its face normal reverses. Finite-element arrays carry coefficients in a function space, and graph arrays can sit on vertices or edges. Dataset-level field data can carry metadata such as a run label or instrument identifier. Arrays can hold scalars, vectors, tensors, IDs, labels, or masks. [Explore field associations and spaces](https://kitware.github.io/tack/latest/data/fields/#values-on-faces-and-edges) · [Work with VTK fields in Python](/whats-new/#pythonic-vtk)

### Stored arrays, implicit arrays, and views

- **Explicit buffers** store measured values or solver output directly. Vector components can be interleaved in one buffer or kept in separate buffers. A solver that already stores `u`, `v`, and `w` separately can expose them as a single velocity field without repacking them.
- **Implicit arrays** compute entries when they are read. A constant cell label needs one stored value, and the offsets of a fixed-size cell array can be calculated from the cell index. Uniform-grid coordinates follow a formula, while rectilinear-grid coordinates come from the three axis arrays.
- **Views and expressions** reuse the arrays underneath them. A strided view can read one channel from an interleaved buffer. An indexed view can expose a subset or a new ordering. Tack can evaluate a cast, a coordinate transform, or a field expression as the consuming kernel reads it, avoiding intermediate buffers.
- **Materialization** gives an implicit array explicit storage when a downstream operation requires it or when repeated evaluation costs more than keeping the result.

On a grid of 1,000 × 1,000 × 1,000 sample points, storing an explicit XYZ triplet of 32-bit floats at each point would take **12 GB for coordinates alone**. A uniform grid describes those same locations with its extent, origin, spacing, and orientation. The measured or simulated fields still use the storage their values require. [Read about VTK implicit arrays](https://docs.vtk.org/en/latest/release_details/9.4/add-vtkImplicitArrays.html) · [Explore Tack’s storage layouts](https://kitware.github.io/tack/latest/data/storage-and-layouts/)

### Zero-copy simulation data

A simulation already owns the mesh and fields it advances at every step. VTK and Tack can wrap compatible solver buffers in place, including coordinates, cell connectivity, and fields. In Python, compatible NumPy buffers and DLPack arrays from libraries such as CuPy or PyTorch can be shared directly. A native solver can supply raw addresses with the buffer layout and device. A distributed solver can expose each rank’s local partition.

For in-situ analysis, a solver can advance a GPU-resident velocity field and hand the same allocation to a GPU analysis stage. The analysis reads the completed time step while the solver keeps the memory alive. The next step can update the same buffers in place. A device change, an incompatible layout, or a request for a host snapshot can require a copy. [Connect a simulation’s data](https://kitware.github.io/tack/latest/data/connect-simulation-data/) · [Explore VTK’s DLPack interface](https://docs.vtk.org/en/latest/api/python/vtkmodules/vtkmodules.util.dlpack_support.html)

## Domain examples

<div class="data-model-examples">
  <a :href="withBase('/showcases/notch.html')">
    <img :src="withBase('/showcase/notch.webp')" width="1100" height="860" alt="A finite-element plate colored by stress around two opposing notches." loading="lazy">
    <strong>Stress around a notch</strong>
    <span>See where a loaded plate concentrates stress.</span>
  </a>
  <a :href="withBase('/showcases/st-helens.html')">
    <img :src="withBase('/showcase/st-helens.webp')" width="1100" height="860" alt="A terrain rendering shows the open crater of Mount St. Helens." loading="lazy">
    <strong>Mount St. Helens</strong>
    <span>Turn elevation measurements into a 3D view of the crater.</span>
  </a>
  <a :href="withBase('/showcases/knee.html')">
    <img :src="withBase('/showcase/knee.webp')" width="1100" height="860" alt="A volume rendering shows the bones of a human knee." loading="lazy">
    <strong>Inside the knee</strong>
    <span>Render a stack of scan slices as a volume of the joint.</span>
  </a>
</div>

### Simulation

- **Finite elements.** Follow the displacement of a multi-material cantilever beam as its mesh refines around regions of high estimated error. Keep displacement on the mesh in its finite-element basis. [MFEM adaptive elasticity example](https://mfem.org/examples/#example-21-adaptive-mesh-refinement-for-linear-elasticity)
- **Discontinuous Galerkin.** Follow a scalar transported through a periodic mesh. Per-element coefficients preserve jumps across faces, so a visualization can show the field on both sides of a boundary. [MFEM DG advection example](https://mfem.org/examples/#example-9-dg-advection)
- **Finite volume.** Keep cell-centered pressure and velocity on a body-fitted mesh, with wall and inlet patches as separate surfaces. Extract a vortex surface and trace the separated flow around the fin. [Blunt-fin OpenFOAM showcase](/showcases/fin)
- **Finite differences.** Put successive acoustic pressure fields on a Cartesian grid and watch waves travel through a subsurface velocity model. [Devito seismic modeling tutorial](https://www.devitoproject.org/examples/seismic/tutorials/01_modelling.html)
- **Lattice Boltzmann (LBM).** Store distributions as components at lattice sites, alongside derived density and velocity. Render the wake behind a cylinder on the same regular lattice. [OpenLB cylinder benchmark](https://www.openlb.net/wp-content/uploads/2025/08/olb_ug-1.8r0.pdf#page=165)
- **Block AMR.** Track the shock in a Sedov blast wave with fine patches around the front and a coarse grid farther out. Keep the refinement levels available when slicing or comparing time steps. [Castro Sedov example](https://amrex-astro.github.io/Castro/#getting-started)
- **Tree-based AMR.** Follow a rising bubble on an octree mesh. Refine around the liquid–gas interface and use the volume-fraction field to show the changing bubble shape. [Basilisk rising-bubble example](https://basilisk.fr/sandbox/amansur/Rising/3D)
- **Particle-in-cell (PIC).** Represent a particle beam as points with momentum and weight, and the electromagnetic fields on separate grids. Inspect a bunch’s phase space alongside slices through its wake. [WarpX plasma wakefield example](https://warpx.readthedocs.io/en/26.11/usage/pwfa.html)

### Observations

- **Airborne LiDAR.** Keep individual laser returns as points with elevation, intensity, and classification. Use the classified returns to distinguish ground from vegetation or buildings. [USGS 3DEP point clouds](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services)
- **Elevation rasters.** Use a digital elevation model as a 2D grid of heights, then warp it into a terrain surface for shaded relief, contours, or elevation profiles. The grid also preserves the original raster sampling for comparison with other surveys. [OpenTopography elevation datasets](https://opentopography.org/start)
- **Satellite swaths.** Make a curvilinear surface from the longitude and latitude samples in an ocean altimetry swath. Color it by sea-surface height and keep measurement-quality flags alongside the field. [NASA SWOT sea-surface height data](https://access.earthdata.nasa.gov/collections/C3914671859-POCLOUD)
- **Ocean profiles.** Keep temperature, salinity, and pressure as observation records from profiling floats. Display individual profiles against depth or connect the float’s sequence of locations as a track. [Argo float data](https://argo.ucsd.edu/data/)
- **Astronomical catalogs.** Read selected stars as a table with position, parallax, and proper motion. Use the entries with distance estimates as a point cloud, or draw vectors to show motion on the sky. [ESA Gaia DR3 catalog](https://gea.esac.esa.int/archive/documentation/GDR3/Introduction/chap_cu0int/cu0int_sec_mission/cu0int_ssec_preamble_intro_chapter.html)
- **Road networks.** Store intersections and endpoints as vertices and road segments as edges. Use the connectivity to identify components or color the network by a property of each segment. [Stanford SNAP California road network](https://snap.stanford.edu/data/roadNet-CA.html)
- **Species relationships.** Load a Newick subtree as a rooted tree. Draw the inferred relationships among species and label the clades of interest. [Open Tree of Life subtree downloads](https://opentreeoflife.github.io/browse/)

### Medical imaging

Medical imaging combines voxel intensities, discrete labels, polygonal anatomy, and measurements over time. VTK can display these together in patient coordinates. For example, a CT slice can show the original intensities where it intersects a segmented organ surface.

- **CT and organ segmentation.** Keep Hounsfield units and integer organ labels in separate image volumes in the same coordinate system. Extract a surface for each organ and show the surfaces alongside the original scan slices. [TCIA CT-ORG dataset](https://www.cancerimagingarchive.net/collection/ct-org/)
- **Diffusion tensor MRI.** Store a symmetric diffusion tensor at each voxel. Display local directional patterns with tensor glyphs or show tractography output as polylines alongside an anatomical volume. [3D Slicer sample data, including DTIBrain](https://slicer.readthedocs.io/en/latest/user_guide/modules/sampledata.html)
- **Cardiac cine MRI.** Represent the heartbeat as a time series of volumes, with ventricular label maps on annotated frames. Compare chamber shape and volume at the phases when the heart is most filled and most contracted. [ACDC cardiac MRI data](https://www.creatis.insa-lyon.fr/Challenge/acdc/databases.html)
- **Cardiac ultrasound.** Treat an echocardiogram as a sequence of 2D images and overlay the traced ventricular boundary as a contour on the annotated frames. [EchoNet-Dynamic video dataset](https://echonet.github.io/dynamic/index.html)
- **PET/CT.** Keep anatomy from CT and tracer uptake from PET in separately sampled volumes. Once aligned in a shared coordinate system, overlay uptake on CT slices or combine it with surfaces derived from the CT. [TCIA head and neck PET/CT dataset](https://www.cancerimagingarchive.net/collection/head-neck-pet-ct/)

### Experiments

- **Particle image velocimetry (PIV).** Represent the measured velocity components behind an array of cylinders as a time series of planar vector fields. With coordinates and units aligned, sample a CFD solution at the measurement locations to compare velocities. [Ilmenau cylinder-array measurements](https://zenodo.org/records/16794036) · [VTK mesh-to-grid sampling showcase](/showcases/model-inputs)
- **Synchrotron microtomography.** Work with reconstructed shale samples as voxel volumes. Segment phases and inspect how porosity varies through the volume or across scans of the same sample. [TomoBank shale measurements](https://tomobank.readthedocs.io/en/latest/source/data/docs.data.roundrobin.html)
- **Time-resolved X-ray imaging.** Reconstruct a sequence of volumes from fast X-ray scans of liquid foam moving through a constriction. Use surfaces to follow the deformation of individual bubbles. [TomoBank dynamic tomography](https://tomobank.readthedocs.io/en/latest/source/data/docs.data.dynamic.html)
- **Experimental mechanics.** Use digital image correlation to derive a displacement field from images of a specimen under load. Attach the vectors to the measurement grid and inspect how strain localizes as the load changes. [International Digital Image Correlation Society challenge datasets](https://idics.org/challenge/)
- **Light-sheet microscopy.** Keep fluorescence channels in a time series of 3D image volumes. Segment cells and represent the trajectories inferred from their changing positions as polylines. [Image Data Resource zebrafish development study](https://idr.openmicroscopy.org/study/idr0068/)
- **X-ray crystallography.** Use the atomic model derived from diffraction measurements to show myoglobin’s atoms and bonds, and inspect the heme group in context. [Protein Data Bank entry 1MBN](https://www.rcsb.org/structure/1MBN)
