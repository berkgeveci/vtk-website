---
aside: false
pageClass: io-page
---

# I/O

VTK is a data wrangling library for scientific data. Read a solver mesh, a medical scan, a point cloud, or a table into the [VTK data model](/features/data-model). Then use [filters](/features/filters) to select fields, align grids, extract surfaces, or reduce the data. Write the result in a format suited to the next step, whether that’s another solver, an interactive visualization, or a training pipeline.

<script setup>
import { withBase } from 'vitepress'
import FormatCatalog from '../.vitepress/theme/FormatCatalog.vue'
</script>

<figure class="data-model-figure io-overview-figure">
  <img :src="withBase('/capabilities/data-io.webp')" width="840" height="480" alt="VTK renderings of elevation data, a gear mesh, and a medical scan.">
  <figcaption>Terrain, geometry, and a scan read from different formats and rendered with VTK.</figcaption>
</figure>

## Read, transform, and write

A simulation can put velocity on a mesh that follows the geometry. A downstream model may need the same variables on a regular grid. In this example, a cross-section from the blunt-fin OpenFOAM case is stored as an unstructured grid. VTK reads the section, samples the fields on a regular grid, and writes image data. The output includes `vtkValidPointMask`, which records which samples lie inside the original mesh.

<a :href="withBase('/ecosystem/blunt-fin-section.vtu')" download>Download the blunt-fin section (.vtu)</a> · [See the mesh-to-model workflow](/showcases/model-inputs)

```python
from vtkmodules.vtkFiltersCore import vtkResampleToImage
from vtkmodules.vtkIOXML import vtkXMLImageDataWriter, vtkXMLUnstructuredGridReader

reader = vtkXMLUnstructuredGridReader(file_name="blunt-fin-section.vtu")
sample = vtkResampleToImage(sampling_dimensions=(168, 1, 106))
writer = vtkXMLImageDataWriter(file_name="blunt-fin-sampled.vti")

reader >> sample >> writer
writer.Write()
```

The same approach applies to other data. Resample a segmented MRI into the reference scan’s space and keep the labels as a volume. Clip a LiDAR point cloud to a region and write a polygonal point set. Extract fields along a transect and write them as a CSV table. The output format determines which parts of the data model are retained, including connectivity, arrays, time steps, and metadata.

## VTK formats and ADIOS2

### VTK Legacy (.vtk)

The original VTK format is available in ASCII and binary. ASCII is easy to inspect when building small examples and testing a reader. Use `vtkGenericDataObjectReader` and `vtkGenericDataObjectWriter` for general legacy I/O, or the reader and writer for the specific dataset type. [VTK Legacy specification](https://docs.vtk.org/en/latest/vtk_file_formats/vtk_legacy_file_format.html)

### VTK XML (.vtu, .vtp, .vti, and related formats)

The extension identifies the dataset type. Use `.vtu` for unstructured grids, `.vtp` for polygonal data, `.vti` for images, `.vtr` for rectilinear grids, and `.vts` for structured grids. XML supports portable binary encodings and compression. Parallel descriptors such as `.pvtu` point to piece files, and formats such as `.vtm` and `.vtpc` describe composite data. [VTK XML specification](https://docs.vtk.org/en/latest/vtk_file_formats/vtkxml_file_format.html)

### VTKHDF (.vtkhdf, based on HDF5)

VTKHDF maps VTK’s data model into a defined HDF5 layout. It groups geometry, connectivity, attributes, and time-step indexing so a reader can retrieve the pieces, arrays, and times it needs. It supports compression, temporal data, and parallel workflows, with capabilities that vary by dataset type. Use `vtkHDFReader` and `vtkHDFWriter`. [VTKHDF specification](https://docs.vtk.org/en/latest/vtk_file_formats/vtkhdf_file_format/) · [Reader and writer support by dataset type](https://docs.vtk.org/en/latest/vtk_file_formats/vtkhdf_file_format/vtkhdf_status.html)

### ADIOS2 and Fides (.bp and streams)

Use ADIOS2 for high-throughput simulation output or when analysis needs to consume time steps as a simulation produces them. BP is ADIOS2’s on-disk format, and engines such as SST deliver steps over a stream. A **Fides schema** describes how ADIOS2 variables become coordinates, connectivity, and fields. `vtkFidesReader` reads compatible BP data and streams. `vtkFidesWriter` writes VTK datasets to BP with Fides metadata or sends them over SST. The dedicated VTX and CoreImage readers handle their own ADIOS2 schemas. [Using Fides with VTK](https://docs.vtk.org/en/latest/vtk_file_formats/fides.html) · [ADIOS2 engines](https://adios2.readthedocs.io/en/latest/engines/engines.html)

## Format catalog

Find readers and writers in VTK, ParaView, its plugins and VisIt bridge, and external tools. Availability depends on your build and the file’s schema. Check the named reader or writer for the mesh types, arrays, and time steps it supports.

<FormatCatalog />

[VTK format and module reference](https://docs.vtk.org/en/latest/supported_data_formats.html) · [ParaView reader selection](https://docs.paraview.org/en/latest/UsersGuide/dataIngestion.html) · [ParaView build options](https://github.com/Kitware/ParaView/blob/master/Documentation/dev/build.md)
