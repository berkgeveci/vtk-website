---
description: How a graphics textbook at GE Research grew into the Visualization Toolkit, from the first 1994 source files to medical imaging, parallel computing, and rendering on the web.
---

# History of VTK

On January 5, 1994, Ken Martin checked five C++ implementation files into VTK’s source repository. They described an actor, a camera, a light, a surface property, and a renderer. All five still have a place in a VTK scene. They began as teaching material for a book that Martin, Will Schroeder, and Bill Lorensen had started writing the month before. [First VTK commit](https://gitlab.kitware.com/vtk/vtk/-/commit/8b25700a48f914e96b434221f6ac0aa24120b6e6)

## 1993–1996 · A textbook with working software

At GE Corporate Research and Development, the authors had used LYMB, an object-oriented graphics system developed by Lorensen and colleagues. They wanted to share visualization algorithms with researchers outside GE. With the company’s permission, they began writing a textbook and its companion C++ software on their own time in December 1993. They chose a permissive license so readers could take the code apart, change it, and use it in their own applications. VTK first circulated in 1994. [Will Schroeder and Berk Geveci on VTK’s origins](https://www.kitware.com/happy-birthday-vtk-30-years-of-innovation/)

One surviving Tcl example shows what a reader could do. It loaded 93 slices of a head scan, ran Marching Cubes at a chosen intensity to extract a bone surface, and passed the resulting triangles to a mapper and an actor. Readers could change the intensity and see a different surface. Prentice Hall published the textbook, *The Visualization Toolkit: An Object-Oriented Approach to 3D Graphics*. The authors presented the software design at IEEE Visualization in 1996. Twenty-five years later, that paper received the IEEE SciVis Test of Time Award. [Original head-scan example](https://gitlab.kitware.com/vtk/vtk/-/blob/v1.1.x/examples/tcl/headBone.tcl) · [IEEE’s award citation and paper](https://ieeevis.org/year/2021/info/awards/test-of-time-awards)

## 1990s · Readers become contributors

GE Medical Systems and other early users contributed code. Lisa Avila and Rick Avila brought volume rendering to later editions of the book, showing how to draw a scan by assigning color and opacity throughout its volume. Charles Law helped develop the imaging pipeline. Language wrappers let people write a short Tcl, Python, or Java program that called the same compiled C++ algorithms. Ken Martin began the wrapping work, and David Gobbi was among the developers who extended it. [The developers’ account of VTK’s architecture](https://aosabook.org/en/v1/vtk.html) · [The VTK textbook](/docs/textbook)

As users began building applications around VTK, they needed people who could maintain the toolkit, add algorithms, and help integrate them. In 1998, Will Schroeder, Ken Martin, Lisa Avila, Charles Law, and Bill Hoffman left GE to found Kitware. The company took on support and development work, and researchers and developers outside Kitware continued to contribute to the same public codebase. [Kitware’s founding](https://www.kitware.com/about/)

The book also found its way into classrooms. At the University of Maryland, Baltimore County, Penny Rheingans and David Ebert assigned the second edition in their 1999 visualization course. Their syllabus pointed students to the Tcl examples they could run themselves. [The original course syllabus](https://userpages.cs.umbc.edu/rheingan/691V/aug99/index.html)

## 1999–2002 · From the operating room to the supercomputer

At MIT and the Surgical Planning Laboratory at Brigham and Women’s Hospital, researchers were working out how to see anatomy during an image-guided procedure. David Gering presented an early 3D Slicer prototype in his 1999 master’s thesis. Slicer brought image slices and three-dimensional models into a common coordinate system, using VTK for graphics and visualization. A surgeon could relate a structure on an individual slice to its position in the patient’s anatomy. [The Slicer team’s history of the platform](https://pmc.ncbi.nlm.nih.gov/articles/PMC3466397/)

At Los Alamos National Laboratory, Jim Ahrens and colleagues faced a different problem. Simulation data could exceed the memory of a single workstation. In 2000, Los Alamos and Kitware began the ParaView project with support from the U.S. Department of Energy. VTK supplied its processing and rendering engine. Distributing a dataset across processes let each one work on a piece while the scientist explored the combined result. ParaView 0.6, the first public release, appeared in October 2002. [ParaView’s first release announcement](https://www.kitware.com/kitware-announced-paraview-0-6/)

## 2000s · Tables, graphs, and linked views

A simulation mesh already has coordinates. A table of relationships might have only names and links. Through the Titan Informatics Toolkit, Sandia National Laboratories and its collaborators extended VTK’s pipeline to handle this second kind of data. A developer could turn rows from a database into vertices and edges, run a graph algorithm, then compute a layout so the result could be drawn. [Sandia’s Titan project report](https://www.osti.gov/servlets/purl/1001014)

VTK 5.2 shipped the Infovis and Views kits in 2008. Views brought filters, rendering, interaction, and selection together. Applications could show the same records in a table and a graph and carry a user’s selection from one to the other. Sandia also helped develop VTK’s 2D charts, giving plots a place alongside images and meshes. [VTK 5.2 release announcement](https://www.kitware.com/vtk-5-2-released/) · [Information visualization in the User’s Guide](/guide/info-vis)

## 2010s · Modular libraries and parallel hardware

By 2013, a developer who needed a file reader or a handful of filters had to navigate a large set of library dependencies. VTK 6 reorganized the code into smaller modules with explicit dependencies, so applications could build and link the parts they used. The reorganization also let different rendering implementations sit behind the same interfaces. In 2016, VTK 7 made its shader-based OpenGL renderer the default. Applications still built scenes with actors, lights, and cameras while the code drawing those scenes changed underneath. [VTK 6 modularization](https://www.kitware.com/whats-new-in-vtk-6/) · [VTK 7 release announcement](https://www.kitware.com/vtk-7-0-0/)

Hardware also changed how researchers wrote filters. In 2016, the VTK-m team described how an algorithm such as contouring could divide work among many CPU cores or GPU threads. Developers could express an operation on a mesh cell and let the library schedule it across the dataset. That work continues in the project now called Viskores. [The VTK-m team’s paper](https://www.kennethmoreland.com/documents/VTKmCGA2016.pdf) · [Viskores project history](https://github.com/Kitware/VTK-m)

## 2020s · Python pipelines and browser rendering

VTK 9.4, released in 2024, let Python users set properties in a constructor and connect algorithms with the `>>` operator. The steps in the early head-scan example still apply. Today’s first-pipeline lesson reads a knee scan, extracts an isosurface, and displays the resulting mesh. [VTK 9.4 release announcement](https://www.kitware.com/vtk-v9-4-0/)

![An ivory surface extracted from the knee scan, inside a blue outline marking the extent of the image.](/learn/figures/knee-isosurface.webp)

*The modern Python lesson uses a resampled Visible Woman knee scan. Changing the contour value lets readers explore which structures appear, just as they could in the early Tcl example.* [Write your first pipeline](/learn/first-pipeline)

VTK X builds on that work. Its array classes no longer subclass NumPy’s array. They implement NumPy’s protocols instead, so arrays split by component, computed on the fly or spread across blocks work with NumPy too, and datasets behave like Python objects with named fields. Its scientific views return to the idea behind the 2008 Views kit, a view that brings rendering, color and selection together, this time for 3D scientific scenes. [Pythonic VTK](/whats-new/#pythonic-vtk) · [Views and representations](/whats-new/#views-and-representations)

The vtk.js project brought VTK’s data model and rendering classes to JavaScript. With WebAssembly, developers can also compile VTK’s C++ filters and rendering code for the browser itself. WebGPU rendering is a focus of development for VTK X. Its handling of translucent surfaces lets a reader rotate a model of an engine casting and see the passages inside it. [vtk.js](/ecosystem/vtk-js) · [Explore WebGPU transparency](/gallery/webgpu#deep-framebuffer) · [Try VTK in WebAssembly](/whats-new/#webassembly)
