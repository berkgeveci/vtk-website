---
description: Meet the people behind VTK’s imaging, rendering, parallel algorithms, Python interface, build system, and teaching materials.
---

# Contributors

Will Schroeder, Ken Martin, and Bill Lorensen wrote VTK at GE Research so readers of their visualization textbook could run the algorithms for themselves. Some of those readers went on to write filters, teach courses, and build applications that gave the toolkit new problems to solve. GE Medical Systems contributed to the early software, and Kitware has helped develop and maintain it since the company’s founding in 1998. [History of VTK](/about/history) · [Project origins](https://docs.vtk.org/en/latest/about.html#history)

Each year, the [VTK Hall of Fame](/about/hall-of-fame) honors individuals for what they brought to the toolkit.

## Imaging and scientific Python

Lisa Avila and Rick Avila brought volume rendering to the textbook, showing readers how to assign color and opacity to values throughout a scan. Charles Law helped establish VTK’s imaging pipeline. At MIT and Brigham and Women’s Hospital, David Gering and the early 3D Slicer team put VTK to work in image-guided surgery, bringing image slices and 3D models into the same coordinate system. [The imaging pipeline’s origins](https://www.kitware.com/happy-birthday-vtk-30-years-of-innovation/) · [The Slicer team’s account](https://pmc.ncbi.nlm.nih.gov/articles/PMC3466397/)

Mathieu Malaterre extended VTK’s DICOM reader so applications could recover a scan’s orientation relative to the patient. Jim Miller added the windowed-sinc filter for smoothing polygonal surfaces, including those extracted from scans. [DICOM image orientation](https://gitlab.kitware.com/vtk/vtk/-/commit/9a5d53ec2ce8b8b32287f56fa0cdfedaadc5c40a) · [Windowed-sinc surface smoothing](https://gitlab.kitware.com/vtk/vtk/-/commit/58baa7fa74056d1f6821608f35205adfeba880de)

Ken Martin started the language wrappers, and David Gobbi helped extend them. Prabhu Ramachandran wrote the NumPy conversion module using the Python buffer support Berk Geveci added to VTK arrays. Their work lets a Python user inspect a VTK array in NumPy while the two share the same memory. [History of the wrappers](https://www.kitware.com/happy-birthday-vtk-30-years-of-innovation/) · [VTK’s NumPy module](https://docs.vtk.org/en/latest/api/python/vtkmodules/vtkmodules.util.numpy_support.html)

## National laboratory collaborations

Jim Ahrens at Los Alamos National Laboratory worked with Kitware on ParaView so scientists could explore simulations too large for one machine. At Sandia National Laboratories, the Titan team and its collaborators extended VTK to tables and graphs. A user could select records in a table and see the corresponding vertices in a graph. Sandia also helped develop VTK’s 2D charts. [ParaView’s first release](https://www.kitware.com/kitware-announced-paraview-0-6/) · [Sandia’s Titan report](https://www.osti.gov/servlets/purl/1001014) · [VTK’s account of Sandia’s contributions](https://docs.vtk.org/en/latest/about.html#history)

Jeffrey Baumes made it possible to select edges in VTK’s graph view. Marcus D. Hanwell added three-dimensional charts for exploring relationships among variables in a scatter plot. Philippe Pébay developed a common interface for statistical algorithms and worked with the Sandia team on computing statistics across processors. [Graph edge selection](https://gitlab.kitware.com/vtk/vtk/-/commit/940444c7442087285cbe1dc757eb107e7da4373a) · [3D scatter plots](https://gitlab.kitware.com/vtk/vtk/-/commit/3c5ca4cee6577ec6b523d728b35ed4f4bcebd16d) · [Statistics algorithm interface](https://gitlab.kitware.com/vtk/vtk/-/commit/c7c59a36c97543d5d72eddbee28e47c0912553c2) · [Parallel statistics at Sandia](https://www.sandia.gov/research/publications/details/design-and-performance-of-a-scalable-parallel-statistics-toolkit-2011-12-20/)

The project also acknowledges the U.S. Department of Energy’s Advanced Simulation and Computing program and the U.S. Army Research Laboratory. [Project acknowledgments](https://docs.vtk.org/en/latest/about.html#acknowledgments)

## Working with large datasets

Andy Cedilnik wrote the parallel probe filter so scientists could sample a field at points even when its data were spread across processes. George Zagaris added a way to resample an adaptive mesh onto a uniform grid. Utkarsh Ayachit added base classes that developers can use to write filters for partitioned datasets. [Parallel probing](https://gitlab.kitware.com/vtk/vtk/-/commit/5dc76ffe85286a7f09ac0aaaedd49eba437d2174) · [Adaptive mesh resampling](https://gitlab.kitware.com/vtk/vtk/-/commit/f3d2f65a8286a8b09d7227d4b834a7c5bedc62f4) · [Partitioned dataset algorithms](https://gitlab.kitware.com/vtk/vtk/-/commit/d2d1b52d8f5ea6391b237b87bc3cb6cbec5ffa60)

Dave Partyka wrote a reader for ocean simulations from the Parallel Ocean Program. Dan Lipsa added the VTKHDF reader for images and unstructured grids, and Louis Gombert extended the writer so multiple processes could write their partitions. Spiros Tsalikis reduced the memory needed for meshes of triangles and other fixed-size cells by representing their offsets with a start and a stride. [Ocean simulation reader](https://gitlab.kitware.com/vtk/vtk/-/commit/09003e671d5c108c21e63dacb0cfdc4041cb7a6c) · [VTKHDF reader](https://gitlab.kitware.com/vtk/vtk/-/commit/aca4e0f9c0c69163e198ea93bcb3de317278b0eb) · [Distributed VTKHDF writing](https://gitlab.kitware.com/vtk/vtk/-/commit/33038be7aecafd439bbbe5cc7e2e6e3683a62a25) · [Compact cell offsets](https://gitlab.kitware.com/vtk/vtk/-/commit/59096671a9e4f7dd762e63ffb9d633017b04ad2c)

## Rendering and interaction

Amy Squillacote added support for the VolumePro 1000, a board built for volume rendering. David DeMarle extended the OSPRay volume mapper to ray trace more types of unstructured cells. Sankhesh Jhaveri added isosurface and slice rendering to the WebGPU volume mapper. [VolumePro support](https://gitlab.kitware.com/vtk/vtk/-/commit/22f2dcb1fffa4ae714f30221eec24d9e52c3451a) · [OSPRay unstructured volumes](https://gitlab.kitware.com/vtk/vtk/-/commit/ef9e07ca4c3dd16825272b7041e5d066d26ef86e) · [WebGPU volume rendering](https://gitlab.kitware.com/vtk/vtk/-/commit/d596af2d2b81821d4d68573b73637329f9d70a07) · [WebGPU example gallery](/gallery/webgpu)

François Bertel implemented depth peeling so overlapping translucent surfaces could be drawn in depth order. Cory Quammen gave color maps distinct colors for values above and below their range. Mathieu Westphal added an interface for playing animations from imported scenes, and Nicolas Vuaille gave interactive widgets a common way to crop their outlines to a bounding box. [Depth peeling](https://gitlab.kitware.com/vtk/vtk/-/commit/6ae3b14b92f67c6f6900d1a0c9cf54ed74ace43a) · [Out-of-range colors](https://gitlab.kitware.com/vtk/vtk/-/commit/238163f9ad8dda4870fe78d0a994f3b607d556eb) · [Scene animation](https://gitlab.kitware.com/vtk/vtk/-/commit/61bda4dc98e191fff2c8d0160869cb13a700a2bc) · [Bounded widget representations](https://gitlab.kitware.com/vtk/vtk/-/commit/c446f2bc8b941fd582f0d9be9bd85c67e5508f90)

## Bringing VTK to the browser

Kitware began using WebAssembly to run VTK readers and filters in the browser. Work by dicehub helped extend that effort to 3D rendering. Jaswant Panchumarti and Sébastien Jourdain demonstrated how a trame application could send a scene from Python and let the browser render it with VTK’s C++ code. [The developers’ account of VTK.wasm and trame](https://www.kitware.com/vtk-wasm-and-its-trame-integration/)

## Building, testing, and documenting VTK

Ben Boeckel moved VTK’s CMake build to its current module system, which records how the toolkit’s libraries depend on one another. Brad King converted VTK’s test data to content links so a test build could fetch the precise datasets its modules needed. [VTK’s module system](https://gitlab.kitware.com/vtk/vtk/-/commit/8b9c78b1488115d6b0235b270dbdca037f945264) · [Fetching test data with CMake](https://gitlab.kitware.com/vtk/vtk/-/commit/3797f83d2db7aff0bcc0e3969f17e53d3ec886ca)

David Cole fixed image tests that could report a failure when a graphics driver showed the correct image but left an older one in the back buffer. Sean McBride maintained VTK’s Cocoa integration on macOS, including how render windows resize. Sébastien Barré improved the links from VTK’s class documentation to examples that use each class. [Image regression tests](https://gitlab.kitware.com/vtk/vtk/-/commit/e136e01e17ad2ef8caf2d995673e8e4f1c7a2c25) · [Cocoa window resizing](https://gitlab.kitware.com/vtk/vtk/-/commit/fc4d248ace0931dab5747bc0be89a6e38a7748cc) · [Class-to-example documentation links](https://gitlab.kitware.com/vtk/vtk/-/commit/ee1bbee68ae5dfbb2f577876960797024d475521)

## Data, teaching, and examples

The knee scan used in Learn VTK comes from the National Library of Medicine’s Visible Human Project. Teams at the University of Colorado Health Sciences Center and the National Center for Atmospheric Research produced the anatomical datasets under contract to the library. Their work gives readers the same scan to explore as they change a contour or a transfer function. [Visible Human Project](https://www.nlm.nih.gov/research/visible/index.html) · [Explore the knee scan](/showcases/knee)

At the University of Maryland, Baltimore County, Penny Rheingans and David Ebert taught visualization with VTK and pointed students to Tcl examples they could run. Bill Lorensen and Bernhard Meehan helped bring the textbook online in Markdown, and Andrew Maclean wrote Python examples for its figures. Readers can now open the code behind a figure and change the parameters that produced it. [The 1999 course](https://userpages.cs.umbc.edu/rheingan/691V/aug99/index.html) · [Credits for the online textbook and figure examples](https://examples.vtk.org/site/VTKBook/)

## Follow the work

The GitLab repository hosts VTK’s source, issues, and merge requests. On Discourse, users share examples, report behavior they want to understand, and discuss design and project policies.

[Browse code contributors](https://github.com/Kitware/VTK/graphs/contributors) · [Browse VTK merge requests](https://gitlab.kitware.com/vtk/vtk/-/merge_requests) · [Follow governance discussions](https://discourse.vtk.org/c/governance/15) · [Find a way to contribute](/community/contributing)
