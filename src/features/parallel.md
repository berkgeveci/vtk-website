---
aside: false
pageClass: parallel-page
description: Compare MPI partitions of a knee scan, run a threaded VTK contour, and extract the same surface on a CPU or GPU with Tack.
---

<script setup>
import { withBase } from 'vitepress'
import PartitionExample from '../.vitepress/theme/PartitionExample.vue'
</script>

# Parallel processing

Simulations and scanners produce data faster than one core can process it, and often more than one machine can hold. VTK can use CPU threads to process one dataset in shared memory. With MPI, each process can hold a different piece of a dataset that spans machines. Tack adds a way to run filters such as contours, gradients, and sampling on a CPU or GPU. A simulation can combine all three approaches by assigning a mesh partition to each MPI rank and processing it on the cores or GPU available to that rank.

## Divide a knee scan among MPI ranks {#key-capabilities}

The Visible Woman knee scan has **200 layers of voxels** along its vertical axis. To extract a surface at scan intensity 77.5, each process, or *rank*, finds where that value crosses the voxels it owns. Compare the results from one rank, four equal-depth slabs, and four slabs whose cuts were chosen using the triangle counts from an earlier pass.

<PartitionExample />

With four equal slabs, rank 2 generates **43.1%** of the triangles. Choose **Four slabs by output** and the largest share falls to **25.3%**. To choose those cuts, we counted triangles layer by layer and split where the running total came closest to 25%, 50%, and 75%. All three runs produce **315,106 triangles**. [Explore the source scan](/showcases/knee) · [Extract the same surface with Tack](#tack)

Triangle counts tell you how much geometry each rank must store or write. Elapsed time also depends on how many voxels it visits and how much data it reads or exchanges.

### Run the comparison in Python

Each rank requests its own range of image planes and runs `vtkFlyingEdges3D` on that slab. Adjacent ranks read the same plane at a cut so both can interpolate the surface up to the boundary. Every voxel belongs to exactly one rank. Only the triangle counts travel back to rank 0.

<a :href="withBase('/examples/parallel-knee.py')" download>Download the MPI script</a> · <a :href="withBase('/whats-new/knee-scan.vti')" download>Download the knee scan (.vti)</a>

With an MPI runtime installed, run the commands below from the directory containing both files. The script uses `mpi4py` for communication. Each rank runs a serial VTK pipeline in the same Python environment. [Set up VTK for Python](/getting-started/python#installation)

```bash
python -m pip install mpi4py
mpiexec -n 1 python parallel-knee.py knee-scan.vti
mpiexec -n 4 python parallel-knee.py knee-scan.vti
mpiexec -n 4 python parallel-knee.py knee-scan.vti --cuts 89 110 144
```

<<< @/public/examples/parallel-knee.py#parallel{python}

## Use the CPU cores on each rank {#multi-threading}

Flying Edges uses `vtkSMPTools` to divide work across rows of a 3D image. It counts edge crossings before allocating the output, so threads can write triangles into their assigned ranges. Other VTK filters that use this framework can use the same threading backend. Available choices depend on the build and include `STDThread`, TBB, OpenMP, and sequential execution. [Flying Edges](https://vtk.org/doc/nightly/html/classvtkFlyingEdges3D.html) · [VTK’s shared-memory framework](https://docs.vtk.org/en/latest/design_documents/smptools.html)

For example, if the MPI launcher assigns two CPU cores to each rank, let VTK use two threads per rank. Set these variables before launching the MPI command above. `vtkSMPTools.GetBackend()` reports the backend active in the process. [Thread and backend settings](https://vtk.org/doc/nightly/html/classvtkSMPTools.html)

```bash
export VTK_SMP_BACKEND_IN_USE=STDThread
export VTK_SMP_MAX_THREADS=2
```

## Run filters on a CPU or GPU with Tack {#tack}

Tack is a Python framework for parallel computing and scientific visualization. Its filters run where the dataset lives. Supported devices include multicore CPUs, NVIDIA GPUs with CUDA, Apple GPUs with Metal, AMD GPUs with HIP, and Intel GPUs with Level Zero. You can keep a mesh on one device across several Tack filters and bring the result back to VTK for output. [Tack’s filter guide](https://kitware.github.io/tack/latest/visualization/)

The [Tack dataset gallery](/gallery/tack#paths) traces streamlines across the six MPI pieces of an OpenFOAM run and runs Tack's filters on AMR hierarchies, octrees and polyhedral meshes from real simulations.

### Extract the same knee surface

VTK reads the scan and converts its integer intensities to floating point. The script uses single-precision coordinates, moves the image to the chosen device, and runs Tack’s contour there. It brings the triangles back to the CPU for the VTK XML writer.

<<< @/public/examples/tack-knee.py#pipeline{python}

Install `tack-dataset`, and `tack-core` with the extra for your device, using Tack’s installation guide. Run the script with `--device cpu`, or use `metal` on Apple silicon or `cuda` on a supported NVIDIA system. The output opens in ParaView. [Tack installation and device requirements](https://kitware.github.io/tack/latest/install/) · [VTK interoperability](https://kitware.github.io/tack/latest/visualization/vtk/)

<a :href="withBase('/examples/tack-knee.py')" download>Download the Tack script</a> · <a :href="withBase('/whats-new/knee-scan.vti')" download>Download the knee scan (.vti)</a>

```bash
python tack-knee.py knee-scan.vti --device cpu --output knee-contour.vtu
```

### How filter time changes with mesh size

Tack’s published benchmark compares filters on unstructured hexahedral meshes. Both CPU runs used 28 threads on an AMD EPYC 7453. The GPU was an NVIDIA RTX 6000 Ada. The table gives filter times with input already on the target device and includes the cost of deriving any connectivity the filter needs. File I/O and the initial upload are outside the measurement. [Benchmark data and methodology](https://kitware.github.io/tack/latest/performance/#running-times)

| Filter | Hexahedra | VTK CPU | Tack CPU | Tack CUDA |
| --- | ---: | ---: | ---: | ---: |
| Contour | 5 million | 26.8 ms | 49.1 ms | 4.77 ms |
| Contour | 20 million | 94.1 ms | 92.5 ms | 7.65 ms |
| Point gradient | 20 million | 4,228 ms | 760 ms | 23.3 ms |

## Exchange data across partition boundaries {#distributed-computing-mpi}

A contour needs the corner values of each cell it owns. A gradient at a partition boundary may also need cells on the neighboring rank. For filters with that requirement, `vtkGhostCellsGenerator` exchanges boundary data and marks the extra cells as *ghosts*. The filter can use those neighbors for its calculation, and a later sum or volume integral can exclude duplicate cells. MPI-enabled VTK builds use `vtkMPIController` for communication. [Ghost-cell generation](https://vtk.org/doc/nightly/html/classvtkGhostCellsGenerator.html) · [VTK’s MPI controller](https://vtk.org/doc/nightly/html/classvtkMPIController.html)

Unstructured meshes can use `vtkRedistributeDataSetFilter` to repartition cells. Tack also supports operations spanning pieces and ranks, including ghost generation, global IDs, and streamlines that continue from one partition into another. [VTK redistribution](https://vtk.org/doc/nightly/html/classvtkRedistributeDataSetFilter.html) · [Tack filters over MPI ranks](https://kitware.github.io/tack/latest/visualization/vtk/#over-mpi-ranks)

## Keep large results distributed {#use-cases}

- **Write the pieces.** A parallel XML descriptor such as `.pvtu` lists the individual unstructured-grid files. A downstream reader can request the pieces it needs. [VTK parallel XML formats](https://docs.vtk.org/en/latest/vtk_file_formats/vtkxml_file_format.html)
- **Render on the cluster.** ParaView can render each rank’s geometry locally and use IceT to composite the images into one frame for the client. [Parallel visualization in ParaView](https://docs.paraview.org/en/latest/ReferenceManual/parallelDataVisualization.html)
- **Analyze a running simulation.** With ParaView Catalyst, a simulation can pass its current mesh and fields to a visualization pipeline at selected steps and write just the resulting contours, images, or measurements. [Catalyst in situ analysis](https://docs.paraview.org/en/latest/Catalyst/index.html)
