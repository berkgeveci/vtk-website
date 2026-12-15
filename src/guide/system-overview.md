---
pageClass: book-chapter
outline: [2, 4]
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Chapter 3: System Overview

[Download chapter examples (ZIP)](/guide/examples/chapter-03.zip) · [Print edition, p. 19](/guide/VTKUsersGuide.pdf#page=33)

The purpose of this chapter is to provide you with an overview of the Visualization Toolkit system, and to show you the basic information you'll need to create applications in C++, Java, and Python. We begin by introducing basic system concepts and object model abstractions. We close the chapter by demonstrating these concepts and describing what you’ll need to know to build applications.

## 3.1 System Architecture

The Visualization Toolkit consists of two basic subsystems: a compiled C++ class library and an "interpreted" wrapper layer that lets you manipulate the compiled classes using the languages Java and Python. See Figure 3–1 below:

<div align="center">
<img src="./figures/Figure_3-1.png" alt="Figure 3-1 The Visualization Toolkit architecture" width="400" height="357" loading="lazy" decoding="async">

*Figure 3–1 The Visualization Toolkit consists of a compiled (C++) core with language bindings for Python, Java, .NET, and JavaScript.*
</div>

The advantage of this architecture is that you can build efficient (in both CPU and memory usage) algorithms in the compiled C++ language, and retain the rapid code development features of interpreted languages (avoidance of compile/link cycle, simple but powerful tools, and access to GUI tools). Of course, for those proficient in C++ and who have the tools to do so, applications can be built entirely in C++.

The Visualization Toolkit is an object-oriented system. The key to using VTK effectively is to develop a good understanding of the underlying object models. Doing so will remove much of the mystery surrounding the use of the hundreds of objects in the system. With this understanding in place it’s much easier to combine objects to build applications. You’ll also need to know something about the capabilities of the many objects in the system; this only comes with reviewing code examples and online documentation. In this User’s Guide, we’ve tried to provide you with useful combinations of VTK objects that you can adapt to your own applications.

In the remainder of this section, we will introduce two major components of the Visualization Toolkit: the visualization pipeline and the rendering engine. The visualization pipeline is used to acquire or create data, process that data, and either write the results to a file or pass the results to the rendering engine for display. The rendering engine is responsible for creating a visual representation of the data. Note that these are not truly rigid architectural components of VTK but are instead conceptual components. The discussion in this chapter will be fairly high-level, but when you combine that with the specific examples in both this chapter and the next, as well as the hundreds of available examples in the VTK source distribution you will gain a good understanding of these components.

### Low-Level Object Model

The VTK object model can be thought of as being rooted in the superclass vtkObject. Nearly all VTK classes are derived from this class, or in some special cases from its superclass vtkObjectBase. All VTK objects must be created using the object's `New()` method, and must be destroyed using the object's `Delete()` method. VTK objects cannot be allocated on the stack because the constructor is a protected method. Using a common superclass and a unified method of creating and destroying object, VTK is able to provide several basic object-oriented operations.

**Reference Counting**. Objects explicitly store a count of the number of pointers referencing them.

When an object is created through the static `New()` method of a class its initial reference count is 1 because a raw pointer must be used to refer to the new object:

```cpp
vtkObjectBase* obj = vtkExampleClass::New();
```

When other references to the object are created or destroyed the reference count is incremented and decremented using the Register() and UnRegister() methods. Usually this is handled automatically by the various “set” methods provided in the object’s API:

```cpp
otherObject->SetExample(obj);
```

The reference count is now 2 because both the original pointer and a pointer stored inside the other object both refer to it. When the raw pointer originally storing the object is no longer needed the reference is removed using the Delete() method:

```cpp
obj->Delete();
```

From this point forward it is no longer safe to use the original pointer to access the object because the pointer does not own a reference to it. In order to ensure proper management of object references every call to `New()` must be paired with a later call to `Delete()` to be sure no references are leaked.

The preferred modern approach is to use `vtkNew<>`, which automatically manages object lifetime. When a `vtkNew` variable goes out-of-scope, it automatically decrements the reference count. No call to `Delete()` is needed:

```cpp
vtkNew<vtkExampleClass> obj;
otherObject->SetExample(obj);
```

For cases requiring shared ownership, `vtkSmartPointer<>` can be used instead:

```cpp
vtkSmartPointer<vtkExampleClass> obj =
    vtkSmartPointer<vtkExampleClass>::New();
otherObject->SetExample(obj);
```

In both cases the smart pointer automatically manages the reference it owns. When the variable goes out-of-scope, it automatically informs the object by decrementing the reference count.

**Run-Time Type Information.** In C++ the real type of an object may be different from the type of pointer used to reference it. All classes in the public interface of VTK have simple identifiers for class names (no templates), so a string is sufficient to identify them. The type of a VTK object may be obtained at run-time with the `GetClassName()` method:

```cpp
const char* type = obj->GetClassName();
```

An object may be tested for whether it is an instance of a particular class or one of its subclasses using the IsA() method:

```cpp
if(obj->IsA("vtkExampleClass")) { ... }
```

A pointer of a superclass type may be safely converted to a more derived type using the static SafeDownCast() method provided by the class of the derived type:

```cpp
vtkExampleClass* example = vtkExampleClass::SafeDownCast(obj);
```

This will succeed at run-time only if the object is truly an instance of the more-derived type and otherwise will return a null pointer.

**Object State Display.** When debugging it is often useful to display a human-readable description of the current state of an object. This can be obtained for VTK objects using the `Print()` method:

```cpp
obj->Print(cout);
```

### The Rendering Engine

The rendering engine turns a dataset into an image. For a polygonal surface, a mapper takes the input geometry and an actor places it in the scene. The renderer draws the scene from the camera’s point of view.

**vtkProp**. Visible depictions of data that exist in the scene are represented by a subclass of vtkProp.

The most commonly used subclasses of vtkProp for displaying objects in 3D are vtkActor (used to represent geometric data in the scene) and vtkVolume (used to represent volumetric data in the scene).

There are also props that represent data in 2D such as vtkActor2D. The vtkProp subclass is generally responsible for knowing its position, size, and orientation in the scene. The parameters used to control the placement of the prop generally depend on whether the prop is for example a 3D object in the scene, or a 2D annotation.

For 3D props such as vtkActor and vtkVolume (both subclasses of vtkProp3D which is itself a subclass of vtkProp), you can either directly control parameters such as the object's 3D position, orientation and scale, or you can use a 4x4 transformation matrix. For 2D props that provide annotation such as the vtkScalarBarActor, the size and position of the annotation can be defined in a variety of ways including specifying a position, width, and height relative to the size of the entire viewport. In addition to providing placement control, props generally have a mapper object that holds the data and knows how to render it, and a property object that controls parameters such as color and opacity.

There are a large number (over 50) of specialized props such as vtkImageSlice (used to display an image) and vtkPieChartActor (used to create a pie chart visual representation of an array of data values). Some of these specialized props directly contain the parameters that control appearance, and directly have a reference to the input data to be rendered, and therefore do not require the use of a property or a mapper. The vtkFollower prop is a specialized subclass of vtkActor that will automatically update its orientation in order to continually face a specified camera. This is useful for displaying billboards or text in the 3D scene and having them remain visible as the user rotates. The vtkLODActor is also a subclass of vtkActor that automatically changes its geometric representation in order to maintain interactive frame rates, and vtkLODProp3D is a subclass of vtkProp3D that selects between a number of different mappers (perhaps even a mixture of volumetric and geometric mappers) in order to provide interactivity. vtkAssembly allows hierarchies of actors, properly managing the transformations when the hierarchy is translated, rotated or scaled.

**vtkAbstractMapper.** Some props such as vtkActor and vtkVolume use a subclass of vtkAbstractMapper to hold a reference to the input data and to provide the actual rendering functionality. The vtkPolyDataMapper is the primary mapper for rendering polygonal geometry. For volumetric objects, the recommended mapper is vtkSmartVolumeMapper, which automatically selects the best available rendering technique at runtime (typically GPU-accelerated ray casting via vtkGPUVolumeRayCastMapper). vtkSmartVolumeMapper can render vtkImageData, while vtkProjectedTetrahedraMapper can be used to render vtkUnstructuredGrid data.

**vtkProperty and vtkVolumeProperty.** Some props use a separate property object to hold the various parameters that control the appearance of the data. This allows you to more easily share appearance settings between different objects in your scene. The vtkActor object uses a vtkProperty to store parameters such as color, opacity, and the ambient, diffuse, and specular coefficient of the material. The vtkVolume object instead uses a vtkVolumeProperty to capture the parameters that are applicable to a volumetric object, such as the transfer functions that map the scalar value to color and opacity. Many mappers also provide functionality to set clipping planes that can be used to reveal interior structure.

**vtkCamera.** The vtkCamera contains the parameters that control how you view the scene. The vtkCamera has a position, a focal point, and a vector defining the direction of "up" in the scene. Other parameters control the specific viewing transformation (parallel or perspective), the scale or view angle of the image, and the near and far clipping planes of the view frustum.

**vtkLight.** When lighting is computed for a scene, one or more vtkLight objects are required. The vtkLight objects store the position and orientation of the light, as well as the color and intensity. Lights also have a type that describes how the light will move with respect to the camera. For example, a Headlight is always located at the camera's position and shines on the camera's focal point, whereas a SceneLight is located at a stationary position in the scene.

**vtkRenderer**. The objects that make up a scene including the props, the camera and the lights are collected together in a vtkRenderer. The vtkRenderer is responsible for managing the rendering process for the scene. Multiple vtkRenderer objects can be used together in a single vtkRenderWindow. These renderers may render into different rectangular regions (known as viewports) of the render window, or may be overlapping.

**vtkRenderWindow**. The vtkRenderWindow provides a connection between the operating system and the VTK rendering engine. Platform specific subclasses of vtkRenderWindow are responsible for opening a window in the native windowing system on your computer and managing the display process. When you develop with VTK, you simply use the platform-independent vtkRenderWindow which is automatically replaced with the correct platform-specific subclass at runtime. The vtkRenderWindow contains a collection of vtkRenderers, and parameters that control rendering features such as stereo, anti-aliasing, motion blur and focal depth.

**vtkRenderWindowInteractor**. The vtkRenderWindowInteractor is responsible for processing mouse, key, and timer events and routing these through VTK's implementation of the command / observer design pattern. A vtkInteractorStyle listens for these events and processes them in order to provide motion controls such as rotating, panning and zooming. The vtkRenderWindowInteractor automatically creates a default interactor style that works well for 3D scenes, but you can instead select one for 2D image viewing for example, or create your own custom interactor style.

**vtkTransform**. Many of the objects in the scene that require placement such as props, lights, and cameras have a vtkTransform parameter that can be used to easily manipulate the position and orientation of the object. The vtkTransform can be used to describe the full range of linear (also known as affine) coordinate transformation in three dimensions, which are internally represented as a 4x4 homogeneous transformation matrix. The vtkTransform object will start with a default identity matrix or you can chain transformation together in a pipeline fashion to create complex behavior. The pipeline mechanism assures that if you modify any transform in the pipeline, all subsequent transforms are updated accordingly.

**vtkLookupTable, vtkColorTransferFunction, and vtkPiecewiseFunction.** Visualizing scalar data often involves defining a mapping from a scalar value to a color and opacity. This is true both in geometric surface rendering where the opacity will define the translucency of the surface, and in volume rendering where the opacity will represent the opacity accumulated along some length of ray passing through the volume. For geometric rendering, this mapping is typically created using a vtkLookupTable, and in volume rendering both the vtkColorTransferFunction and the vtkPiecewiseFunction will be utilized.

**A minimal example.** The following example shows how some of these objects can be used to specify and render a scene.

```cpp
vtkNew<vtkCylinderSource> cylinder;

vtkNew<vtkPolyDataMapper> cylinderMapper;
cylinderMapper->SetInputConnection(cylinder->GetOutputPort());

vtkNew<vtkActor> cylinderActor;
cylinderActor->SetMapper(cylinderMapper);

vtkNew<vtkRenderer> renderer;
renderer->AddActor(cylinderActor);

vtkNew<vtkRenderWindow> renderWindow;
renderWindow->AddRenderer(renderer);

vtkNew<vtkRenderWindowInteractor> interactor;
interactor->SetRenderWindow(renderWindow);

renderWindow->Render();
interactor->Start();
```

The cylinder supplies polygonal data to the mapper. The actor uses the mapper to draw the cylinder and its property to set the material. The renderer supplies the camera and a light, the window displays the scene, and the interactor handles input.

#### Views and representations

In the cylinder example, the mapper, actor and property work together to draw one object. A **surface representation** combines those three and connects them to the input geometry. A **view** brings together the renderer, camera, lights, render window and interactor. Adding the representation to the view puts its actor in the renderer. Each additional representation can have its own color and opacity while sharing the same camera and lighting.

Here is the cylinder again. The source still produces the same geometry. The representation and the view now handle the connections you made by hand above.

::: code-group

```cpp [C++]
vtkNew<vtkCylinderSource> cylinder;

vtkNew<vtkSurfaceRepresentation> surface;
surface->SetInputConnection(cylinder->GetOutputPort());

vtkNew<vtkScivisView> view;
view->AddRepresentation(surface);
view->Start();
```

```python [Python]
from vtkmodules.vtkFiltersSources import vtkCylinderSource
from vtkmodules.vtkViewsScivis import vtkScivisView

cylinder = vtkCylinderSource()
view = vtkScivisView()
surface = view.show(cylinder)
view.Start()
```

:::

In Python, `show()` creates the representation, connects it and adds it to the view. Keep the returned object to change how the cylinder looks, for example with `surface.opacity = 0.5`. To change the projection for the whole scene, set `view.camera.parallel_projection = True`. In C++, both classes are in the `ViewsScivis` module. You can also access the view’s renderer and render window when embedding it in an application. [Embed a VTK view in a window](./windowing)

##### Put two representations in one view

To locate an isosurface within the image it came from, display the contour and the image bounds together. Giving each its own representation lets you rotate them together or hide either one.

![Two renderings of the same field from the same camera. On the left a solid isosurface sits inside the image bounds. On the right the outline frames a translucent volume.](./figures/wavelet-surface-volume.webp)

The surface on the left answers “Where does the field equal 200?” The volume on the right shows how values are distributed throughout the image. The box marks the same spatial extent in both.

Run this Python example with `vtkScivisView` available. The source generates a 41 × 41 × 41 image with a point array named `RTData`. Drag to rotate the scene. <a :href="withBase('/guide/examples/chapter-03/examples/wavelet_view.py')" download>Download wavelet_view.py</a>

<<< @/public/guide/examples/chapter-03/examples/wavelet_view.py{python}

`view.show(isosurface)` connects the contour pipeline to a `vtkSurfaceRepresentation`, adds it to the view and returns it. The second `show()` takes the original image and draws its bounds. Each call creates a separate representation. `ResetCamera()` frames the visible objects and `Start()` opens the interactive scene.

Pass the pipeline itself when you want a display to follow changes upstream. If you already have a dataset, you can pass it directly. For example, `mesh = isosurface()` produces a mesh that you can inspect, save or pass to `view.show(mesh)`. A representation of that mesh has no connection back to the contour filter.

##### Change the data, its appearance or the camera

Try these edits before `view.Start()`. Each changes a different part of the scene.

| What you want to change | Where the setting belongs | Try it |
| --- | --- | --- |
| Which field value defines the isosurface | The contour filter | `contour.contour_values = [225]` |
| How opaque the shell looks | The shell representation | `shell.opacity = 0.4` |
| Whether the image bounds appear | The outline representation | `outline.visibility = False` |
| How both objects project onto the screen | The view’s camera | `view.camera.parallel_projection = True` |

The next render requests the geometry for the new contour value. Changing opacity uses the existing geometry. To draw a frame from a script, call `view.Render()`. To save it, use `view.exporter.SaveScreenshot("wavelet.png")`.

##### Show the field as a volume

To reproduce the right-hand image, start with the original script and insert these lines just before `view.Start()`. The camera and outline are already in place.

```python
shell.visibility = False
volume = view.show(field, "volume", scalar_opacity_unit_distance=1.5)
```

The second argument, `"volume"`, selects a `vtkVolumeRepresentation`. It brings together a volume mapper, a `vtkVolume` prop and a `vtkVolumeProperty`. The mapper samples the image along each viewing ray. The property’s color and opacity transfer functions determine what each value contributes. `scalar_opacity_unit_distance` sets the distance over which the configured opacity applies. At a fixed transfer function, increasing that distance makes the material more transparent. [Set transfer functions for a scan](./volume-rendering)

In the original script, `representation="outline"` selects a **drawing mode** on a surface representation. The same kind of representation can also draw points, wireframe or filled faces. You can switch a surface to wireframe with `shell.representation = "wireframe"`. To remove a representation from the scene, use `view -= shell`. Setting its visibility lets you show it again with its settings intact.

##### Color a slice by a point array

The contour surface has the same scalar value everywhere. To examine how `RTData` varies, cut through the original image. Insert this block before `view.Start()` in the original script.

```python
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter

plane = vtkPlane(origin=(0, 0, 0), normal=(0, 0, 1))
section = field >> vtkCutter(cut_function=plane)
shell.visibility = False
slice_rep = view.show(section, color_array_name="RTData", color_array_association="points")
```

![A colored plane crossing the image bounds at z = 0, with a scalar bar for the RTData point array.](./figures/wavelet-colored-slice.webp)

The cutter determines where the slice lies. The representation selects the point array to color it, and the view supplies the scalar bar. Read `section().point_data["RTData"].range` to check the values behind the colors. They span about 75.73 to 286.34 on this plane. Move it with `plane.origin = (0, 0, 5)` and render again to see a different cross-section.

For graphs and trees, VTK supplies specialized views with layout and selection support. Chapter 8 shows how a graph view and a table view can share a selection through an annotation link. [Information visualization views](./info-vis#_8-3-views-and-representations) · [Map C++ rendering calls to Python](./pythonic-vtk#translate-a-rendering-example)

### The Visualization Pipeline

The visualization pipeline in VTK can be used to read or create data, analyze and create derivative version of this data, and write the data to disk or pass it along to the rendering engine for display. For example, you may read a 3D volume of data from disk, process it to create a set of triangles representing an isovalued surface through the volume, then write this geometric object back out to disk. Or, you may create a set of spheres and cylinders to represent atoms and bonds, then pass these off to the rendering engine for display.

The Visualization Toolkit uses a data flow approach to transform information into graphical data. There are two basic types of objects involved in this approach.
* vtkDataObject
* vtkAlgorithm

Data objects represent data of various types. The class vtkDataObject can be viewed as a generic "blob" of data. Data that has a formal structure is referred to as a dataset (class vtkDataSet). Figure 3–2 shows the dataset objects supported in VTK.

<img src="./figures/Figure_3-2.png" alt="Figure 3-2 Dataset types found in VTK" width="500" height="807" loading="lazy" decoding="async">

*Figure 3–2 Dataset types found in VTK. Note that unstructured points can be represented by either polygonal data or unstructured grids.*

Datasets consist of a geometric and topological structure (points and cells) as illustrated by the figure; they also have associated attribute data such as scalars or vectors. The attribute data can be associated with the points or cells of the dataset. Cells are topological organizations of points; cells form the atoms of the dataset and are used to interpolate information between points. VTK supports over twenty cell types including vertices, lines, triangles, quadrilaterals, tetrahedra, hexahedra, and higher-order variants. Figure 3–3 shows the attribute data supported by VTK.

<img src="./figures/Figure_3-3.png" alt="Figure 3-3 Data attributes" width="550" height="513" loading="lazy" decoding="async">

*Figure 3–3 Data attributes associated with the points and cells of a dataset.*

Algorithms, also referred to generally as filters, operate on data objects to produce new data objects. Algorithms and data objects are connected together to form visualization pipelines (i.e., dataflow networks). Figure 3–4 is a depiction of a visualization pipeline.

<img src="./figures/Figure_3-4.png" alt="Figure 3-4 Visualization pipeline" width="1704" height="679" loading="lazy" decoding="async">

*Figure 3–4 Data objects are connected with algorithms (filters) to create the visualization pipeline.*

<img src="./figures/Figure_3-5.png" alt="Figure 3-5 Algorithm types" width="650" height="450" loading="lazy" decoding="async">

*Figure 3–5 Different types of algorithms. Filters ingest one or more inputs and produce one or more outputs.*

This figure together with Figure 3–5 illustrate some important visualization concepts. Source algorithms produce data by reading (reader objects) or constructing one or more data objects (procedural source objects). Filters ingest one or more data objects and generate one or more data objects on output. Mappers (or in some cases, specialized actors) take the data and convert it into a visual representation that is displayed by the rendering engine. A writer can be thought of as a type of mapper that writes data to a file or stream.

There are several important issues regarding the construction of the visualization pipeline that we will briefly introduce here. First, pipeline topology is constructed using variations of the methods

```cpp
aFilter->SetInputConnection( anotherFilter->GetOutputPort() );
```

which sets the input to the filter aFilter to the output of the filter anotherFilter. (Filters with multiple inputs and outputs have similar methods.) Second, we must have a mechanism for controlling the execution of the pipeline. We only want to execute those portions of the pipeline necessary to bring the output up to date. The Visualization Toolkit uses a lazy evaluation scheme (executes only the data is requested) based on an internal modification time of each object. Third, the assembly of the pipeline requires that only those objects compatible with one another can fit together with the `SetInputConnection()` and `GetOutputPort()` methods. VTK produces errors at run-time if the data object types are incompatible. Finally, we must decide whether to cache, or retain, the data objects once the pipeline has executed. Since visualization datasets are typically quite large, this is important to the successful application of visualization tools. VTK offers methods to turn data caching on and off, use of reference counting to avoid copying data, and methods to stream data in pieces if an entire dataset cannot be held in memory. (We recommend that you review the chapter on the Visualization Pipeline in *The Visualization Toolkit An Object-Oriented Approach to 3D Graphics* text for more information.) Please note that there are many varieties of both algorithm and data objects. Figure 3–2 shows the most common data object types supported by VTK. Algorithm objects vary in their type(s) of input data and output data and of course in the particular algorithm implemented.

**Pipeline Execution.** In the previous section we discussed the need to control the execution of the visualization pipeline. In this section we will expand our understanding of some key concepts regarding pipeline execution.

As indicated in the previous section, the VTK visualization pipeline only executes when data is required for computation (lazy evaluation). Consider this example where we create a sphere source and ask for the number of points in its output:

```python
from vtkmodules.vtkFiltersSources import vtkSphereSource

sphere = vtkSphereSource()
sphere.output.number_of_points  # returns 0
```

The point count is zero because the source has yet to execute. Call the source to generate its geometry and read the count from the returned mesh.

```python
sphere().number_of_points  # returns 50
```

The default sphere has 50 points. Subsequent reads of `sphere.output` see the generated geometry.

When a scene renders, the actor’s mapper requests data from its input. That request travels upstream and runs the algorithms needed to draw the current geometry (Figure 3–6).

<img src="./figures/Figure_3-6.png" alt="Figure 3-6 Pipeline execution" width="1735" height="367" loading="lazy" decoding="async">

*Figure 3–6 Conceptual overview of pipeline execution.*

As this figure illustrates, the `Render()` method often initiates the request for data; this request is then passed up through the pipeline. Depending on which portions of the pipeline are out-of-date, the filters in the pipeline may reexecute, thereby bringing the data at the end of the pipeline up-to-date; the up-to-date data is then rendered by the actor.

**Image Processing.** VTK supports an extensive set of image processing and volume rendering functionality. In VTK, both 2D (image) and 3D (volume) data are referred to as vtkImageData. An image dataset stores samples on a regular grid. Its direction matrix can orient the grid in physical space. Images, pixmaps, and bitmaps are examples of 2D image datasets; volumes (a stack of 2D images) are 3D image datasets.

Algorithms in the imaging pipeline always input and output image data objects. Because of the regular and simple nature of the data, the imaging pipeline has other important features. Volume rendering is used to visualize 3D vtkImageData (see [Chapter 7](./volume-rendering) "Volume Rendering"), and special image viewers are used to view 2D vtkImageData. Almost all algorithms in the imaging pipeline are multithreaded and are capable of streaming data in pieces to satisfy a user-specified memory limit. Filters automatically sense the number of cores and processors available on the system and create that number of threads during execution as well as automatically separating data into pieces that are streamed through the pipeline.

This concludes our brief overview of the Visualization Toolkit system architecture. We recommend *The Visualization Toolkit An Object-Oriented Approach to 3D Graphics* text for more details on many of the algorithms found in VTK. Learning by example is another helpful approach. Chapters 4 through 13 contain many annotated examples demonstrating various capabilities of VTK. Also, since source code is available, you may wish to study the examples found in the VTK/Examples directory of the VTK source tree.

With this abbreviated introduction behind us, let's look at ways to create applications in C++, Java, and Python.

## 3.2 Create An Application

This section covers the basic information you need to develop VTK applications in C++, Java, and Python. After reading this introduction, you should jump to the subsection(s) that discuss the language(s) you are interested in using. In addition to providing you with instructions on how to create and run a simple application, each section will show you how to take advantage of callbacks in that language.

### User Methods, Observers, and Commands

Callbacks (or user methods) are implemented in VTK using the Subject/Observer and Command design pattern. This means that nearly every class in VTK (every subclass of vtkObject) has an AddObserver() method that can be used to setup callbacks from VTK. The observer looks at every event invoked on an object, and if it matches one of the events that the observer is watching for, then an associated command is invoked (i.e., the callback). For example, all VTK filters invoke a StartEvent right before they start to execute. If you add an observer that watches for a StartEvent then it will get called every time that filter starts to execute. Consider the following Python script that creates an instance of vtkElevationFilter, and adds an observer for the StartEvent to call the function `print_status`.

```python
from vtkmodules.vtkFiltersCore import vtkElevationFilter

def print_status(obj, event):
    print("Starting to execute the elevation filter")

foo = vtkElevationFilter()
foo.AddObserver("StartEvent", print_status)
```

This type of functionality (i.e., callback) is available in all the languages VTK supports. Each section that follows will show a brief example of how to use it. To create your own application, we suggest starting with one of the examples that come with VTK or the many examples available at https://examples.vtk.org.

### C++

Using C++ as your development language will typically result in smaller, faster, and more easily deployed applications than most any other language. C++ development also has the advantage that you do not need to compile any additional support for Java or Python.

The first step in building your C++ program is to use CMake to generate a makefile or project file, depending on your compiler. A typical CMakeLists.txt for a VTK C++ application uses `find_package` to locate VTK and specify the required components:

```cmake
cmake_minimum_required(VERSION 3.12...3.28)
project(MyConeExample)

find_package(VTK
  COMPONENTS
    CommonCore
    FiltersSources
    InteractionStyle
    RenderingCore
    RenderingOpenGL2)

if (NOT VTK_FOUND)
  message(FATAL_ERROR "MyConeExample: Unable to find the VTK build folder.")
endif()

add_executable(Cone Cone.cxx)
target_link_libraries(Cone PRIVATE ${VTK_LIBRARIES})

vtk_module_autoinit(
  TARGETS Cone
  MODULES ${VTK_LIBRARIES})
```

**Building.** Once you have run CMake, build the application using your platform's build tool. On UNIX, run `make` (or `ninja` if using the Ninja generator). CMake creates a makefile that specifies the include paths, link lines, and dependencies. If the application does not compile, check the build errors and make sure the VTK_DIR CMake variable points to a valid VTK build or install directory.

**User Methods in C++.** VTK provides several ways to set up callbacks using the observer/command design pattern.

**Using vtkCallbackCommand.** The simplest approach for standalone callbacks is to use `vtkCallbackCommand` with a free function:

```cpp
void PrintCameraPosition(
  vtkObject* caller, unsigned long, void*, void*)
{
  vtkRenderer* renderer = static_cast<vtkRenderer*>(caller);
  double* pos = renderer->GetActiveCamera()->GetPosition();
  std::cout << pos[0] << " " << pos[1] << " " << pos[2] << "\n";
}

vtkNew<vtkCallbackCommand> callback;
callback->SetCallback(PrintCameraPosition);
renderer->AddObserver(vtkCommand::StartEvent, callback);
```

**Using member function callbacks.** If you are working within a class, you can pass a member function pointer directly to `AddObserver()` without creating a separate command object:

```cpp
renderer->AddObserver(
  vtkCommand::StartEvent, this, &MyClass::OnStartRender);
```

**Using a vtkCommand subclass.** For more complex callbacks that need to carry state, you can create a subclass of vtkCommand that overrides the `Execute()` method:

```cpp
class vtkMyCallback : public vtkCommand
{
public:
  static vtkMyCallback* New() { return new vtkMyCallback; }
  vtkTypeMacro(vtkMyCallback, vtkCommand);

  void Execute(vtkObject* caller, unsigned long, void*) override
  {
    vtkRenderer* renderer = vtkRenderer::SafeDownCast(caller);
    if (renderer)
    {
      double* pos = renderer->GetActiveCamera()->GetPosition();
      std::cout << pos[0] << " " << pos[1] << " " << pos[2] << "\n";
    }
  }
};

vtkNew<vtkMyCallback> callback;
renderer->AddObserver(vtkCommand::StartEvent, callback);
```

Note that `SafeDownCast()` is the preferred way to convert the caller to the expected type, as it returns a null pointer if the cast is not valid.

### Java

To create Java applications you must first have a working Java development environment. Once your JDK has been installed and you have built VTK with Java wrapping enabled, you need to set your CLASSPATH environment variable to include the path to your vtk.jar file and the current directory.

**User Methods in Java.** You set up a callback by passing three arguments. The first is the name of the event you are interested in, the second is an instance of a class, the third is the name of the method you want to invoke. In this example we set up the StartEvent to invoke the myCallback method on me (which is an instance of Cone2). The myCallback method must of course be a valid method of Cone2 to avoid an error.

```java
public void myCallback() {
    System.out.println("Starting a render");
}
```

```java
Cone2 me = new Cone2();
ren1.AddObserver("StartEvent",me,"myCallback");
```

### Python

For a side-by-side translation of a complete C++ pipeline, see the [Pythonic VTK migration guide](./pythonic-vtk).

VTK classes accept keyword arguments for their properties. Supply the settings you know at construction, then use attribute assignment when a setting changes. The grouping in this example follows the scene itself. The view owns the camera, and the representation owns the surface appearance.

```python
from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkViewsScivis import vtkScivisView

cone = vtkConeSource(resolution=36)
view = vtkScivisView(window_title="Cone")
view.show(cone, color="tomato", opacity=0.7, representation="surfacewithedges")
view.Start()
```

**Inspect a property.** Use `describe()` to discover the choices and default for a setting. To inspect only the values changed on an instance, use `state(obj, changed_only=True)`. Here the cone’s resolution is the only change.

```python
from vtkmodules.util.properties import describe, state
from vtkmodules.vtkFiltersSources import vtkConeSource

cone = vtkConeSource(resolution=36)
print(describe(vtkConeSource)["resolution"]["default"])
print(state(cone, changed_only=True))
```

A setting can itself be a VTK object. For example, save a cutter configuration as a nested dictionary and restore it with `apply()`. When the cutter already uses a plane, the update preserves that plane so references held by a widget or another filter still point to it.

```python
from vtkmodules.util.properties import apply
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter

plane = vtkPlane()
cutter = vtkCutter(cut_function=plane)
apply(cutter, {"cut_function": {"type": "vtkPlane", "normal": [0, 1, 0]}})
assert cutter.cut_function is plane
```

**Observe an event.** A callback receives the object that emitted the event and the event name. Attach it before requesting the update.

```python
def report_execution(obj, event):
    print("Generating", obj.class_name)

cone.AddObserver("StartEvent", report_execution)
mesh = cone()
```

The call `cone()` executes the source and returns a shallow copy of its output. To revisit a calculation, keep the connected pipeline, change a parameter and call `pipeline()` again. [Follow an update through a pipeline](./pipeline-execution)

## 3.3 Building Desktop Applications with Qt

Qt is the standard toolkit for building polished desktop VTK applications with menus, toolbars, dockable panels, and multiple views. VTK provides dedicated Qt widgets that embed a VTK render window inside any Qt layout. Both C++ and Python (via PySide6) workflows are supported.

### C++ Qt + VTK

#### CMake Configuration

A Qt+VTK application requires the `GUISupportQt` VTK component and Qt's `Core` and `Widgets` modules. The `CMAKE_AUTOMOC` flag tells CMake to run Qt's meta-object compiler automatically, and `vtk_module_autoinit` ensures the correct VTK rendering backend is loaded:

```cmake
cmake_minimum_required(VERSION 3.12)
project(MyQtVTKApp)

find_package(VTK COMPONENTS CommonCore GUISupportQt)
find_package("Qt${VTK_QT_VERSION}" COMPONENTS Core Widgets)

set(CMAKE_AUTOMOC ON)

add_executable(MyQtVTKApp MyQtVTKApp.cxx)
target_link_libraries(MyQtVTKApp
  PRIVATE
    ${VTK_LIBRARIES}
    "Qt${VTK_QT_VERSION}::Core"
    "Qt${VTK_QT_VERSION}::Widgets")
vtk_module_autoinit(
  TARGETS MyQtVTKApp
  MODULES ${VTK_LIBRARIES})
```

The variable `VTK_QT_VERSION` is set by VTK's CMake configuration to match the Qt major version (5 or 6) that VTK was built against, so the same CMakeLists.txt works with either Qt version.

#### Minimal C++ Example

The following example creates a Qt main window with a VTK render widget as its central widget and renders a cone (see `examples/QtConeCxx/`):

```cpp
#include <QApplication>
#include <QMainWindow>
#include <QSurfaceFormat>
#include <QVTKOpenGLNativeWidget.h>
#include <vtkActor.h>
#include <vtkConeSource.h>
#include <vtkGenericOpenGLRenderWindow.h>
#include <vtkNew.h>
#include <vtkPolyDataMapper.h>
#include <vtkRenderer.h>

int main(int argc, char* argv[])
{
  // Set the default surface format BEFORE constructing QApplication.
  QSurfaceFormat::setDefaultFormat(QVTKOpenGLNativeWidget::defaultFormat());
  QApplication app(argc, argv);

  // Create a QMainWindow with a VTK render widget.
  QMainWindow window;
  window.resize(800, 600);

  QVTKOpenGLNativeWidget* vtkWidget = new QVTKOpenGLNativeWidget();
  window.setCentralWidget(vtkWidget);

  // Prevent the macOS trackpad from generating spurious button-press
  // events via touch input.  Normal mouse/trackpad clicks still work.
  vtkWidget->setAttribute(Qt::WA_AcceptTouchEvents, false);

  // Create a vtkGenericOpenGLRenderWindow and assign it to the widget.
  vtkNew<vtkGenericOpenGLRenderWindow> renderWindow;
  vtkWidget->setRenderWindow(renderWindow);

  // Build a VTK pipeline.
  vtkNew<vtkConeSource> cone;
  cone->SetHeight(3.0);
  cone->SetRadius(1.0);
  cone->SetResolution(30);

  vtkNew<vtkPolyDataMapper> mapper;
  mapper->SetInputConnection(cone->GetOutputPort());
  vtkNew<vtkActor> actor;
  actor->SetMapper(mapper);

  vtkNew<vtkRenderer> renderer;
  renderer->AddActor(actor);
  renderer->SetBackground(0.1, 0.2, 0.4);
  renderWindow->AddRenderer(renderer);

  window.show();

  // Qt's event loop replaces vtkRenderWindowInteractor::Start().
  return app.exec();
}
```

> **Important:** The call to `QSurfaceFormat::setDefaultFormat()` must come *before* the `QApplication` constructor. Setting it later can cause OpenGL context creation failures.
>
> **macOS note:** On macOS, the trackpad can generate spurious button-press events through touch input. Call `setAttribute(Qt::WA_AcceptTouchEvents, false)` on the VTK widget to prevent this.

#### Key Classes

- **`QVTKOpenGLNativeWidget`** -- A `QOpenGLWidget` subclass that hosts a VTK render window inside any Qt layout. This is the primary widget for embedding VTK views in Qt applications.
- **`vtkGenericOpenGLRenderWindow`** -- A render window designed to work with an externally managed OpenGL context. Qt creates and owns the OpenGL context, and this class lets VTK render into it. Must be used with `QVTKOpenGLNativeWidget`.
- **`vtkEventQtSlotConnect`** -- Bridges VTK's observer/command event system to Qt's signal/slot mechanism. Allows a Qt slot to be called in response to any VTK event (e.g., `ProgressEvent`, `PickEvent`).

### Python (PySide6) + VTK

VTK's Python package includes a Qt widget module that works with PySide6 out of the box -- no source build required.

#### Installation

```bash
pip install vtk PySide6
```

VTK detects PySide6 automatically at runtime.

#### Minimal Python Example

The following example embeds a VTK cone in a Qt window (see <a :href="withBase('/guide/examples/chapter-03/examples/QtCone.py')" download><code>examples/QtCone.py</code></a>):

<<< @/public/guide/examples/chapter-03/examples/QtCone.py{python}

The Qt widget supplies the render window and interactor. Passing its window to `vtkScivisView` puts the cone in the widget. Qt runs the event loop and forwards input to VTK.

## 3.4 Web Applications with Trame

Trame is a Python web framework developed by Kitware that lets you build interactive VTK visualization applications served in the browser. The entire application is written in Python — no JavaScript is required. Trame supports both local rendering (client-side via vtk.js, where geometry is serialized and sent to the browser) and remote rendering (server-side, where VTK renders on the server and streams images to the client).

### Installation

Trame is distributed as a set of PyPI packages. The core packages needed for VTK applications are:

```bash
pip install trame trame-vtk trame-vuetify
```

- **trame** — The core framework that manages the server, application state, and UI layout.
- **trame-vtk** — Provides VTK rendering widgets (`VtkLocalView`, `VtkRemoteView`) for embedding VTK scenes in the browser.
- **trame-vuetify** — Provides Vuetify 3 UI components (toolbars, buttons, sliders, etc.) for building the application interface.

### A Minimal Trame Application

The following example creates a trame application that displays an interactive VTK cone in the browser. The complete source is in <a :href="withBase('/guide/examples/chapter-03/examples/TrameCone.py')" download><code>examples/TrameCone.py</code></a>.

<<< @/public/guide/examples/chapter-03/examples/TrameCone.py{python}

Run the script with:

```bash
python TrameCone.py
```

Open the local URL printed by trame. Drag to rotate the cone. The browser sends interaction events to the server, where VTK renders the surface representation and sends the next image back.

### Key Concepts

**`get_server(client_type="vue3")`** creates the trame server that manages shared state between the Python backend and the browser frontend. The `client_type="vue3"` argument selects Vue 3 as the frontend framework.

**`SinglePageLayout`** provides an application shell with a toolbar, an optional navigation drawer, and a content area. It is a convenience wrapper — you can also build fully custom layouts.

**`VtkLocalView`** performs client-side rendering via vtk.js. The VTK scene graph is serialized and sent to the browser, which renders it using WebGL. No GPU is required on the server. This mode provides the best interactivity for small to medium datasets because all rendering happens locally in the browser.

**`VtkRemoteView`** accepts the scientific view’s render window. The server draws the scene with the VTK rendering backend and streams images to the browser. The geometry stays on the server, which is useful for large datasets and rendering features implemented there.

### Choosing a Rendering Mode

| | VtkLocalView | VtkRemoteView |
|---|---|---|
| **Rendering location** | Browser (WebGL) | Server (OpenGL) |
| **Network traffic** | Geometry (once) | Images (every frame) |
| **Best for** | Small/medium datasets | Large datasets |
| **Interactivity** | Immediate (no round-trip) | Depends on network latency |
| **Server GPU required** | No | Yes |

For many applications, `VtkLocalView` is the right default. Switch to `VtkRemoteView` when the dataset is too large for the browser or when you need rendering features only available in server-side VTK.

## 3.5 JavaScript and WebAssembly

VTK.wasm runs compiled VTK algorithms in the browser. This example connects a cone source to a WebGPU mapper and actor, draws the result on an HTML canvas, and attaches a trackball interactor. Drag to rotate the cone. <a :href="withBase('/guide/examples/chapter-03/examples/cone.html')" target="_blank" rel="noopener">Open the WebGPU cone</a> · [More interactive WebGPU scenes](/gallery/webgpu#interactive-scenes)

### Run the example locally

Unpack the [Chapter 3 examples](/guide/examples/chapter-03.zip). From the directory that contains `examples/`, run `python -m http.server 8000`. Open `http://localhost:8000/examples/cone.html` in a browser with WebGPU and JavaScript Promise Integration (JSPI). The first load downloads the pinned VTK.wasm runtime.

The page supplies a canvas. The JavaScript loads a WebGPU runtime, creates a standalone session and registers that canvas with the session. The constructor arguments connect the VTK hardware window, render window and renderer to the browser surface.

<<< ../public/guide/examples/chapter-03/examples/cone.js

`loadAsync()` loads the runtime. The session creates the VTK objects and owns their state. In WebGPU mode the example awaits rendering and other asynchronous method calls. WebGL sessions can use synchronous execution. A client that removes a scene while its page remains open should release the session resources when it removes the canvas. [VTK.wasm loading guide](https://kitware.github.io/vtk-wasm/guide/js/loading.html)

### Comparison with Trame

The vtk-wasm approach and trame serve different deployment models:

| | vtk-wasm (Section 3.5) | Trame (Section 3.4) |
|---|---|---|
| **Runs where** | Entirely in the browser | Python server + browser client |
| **VTK implementation** | VTK modules compiled into the Wasm bundle | Native C++ VTK on the server |
| **Server required** | No (static file hosting only) | Yes (Python process) |
| **Language** | JavaScript / HTML | Python |
| **Best for** | Standalone demos, static sites, offline apps | Multi-user apps, large data, server-side processing |

vtk-wasm is ideal when you want to ship a self-contained visualization with no backend infrastructure. Trame is the better choice when you need a Python backend for data processing, shared state management, or server-side rendering of large datasets.

## 3.6 Lightweight Desktop GUIs with Dear ImGui

[Dear ImGui](https://github.com/ocornut/imgui) is a lightweight immediate-mode GUI library popular in game engines, tools, and scientific applications. It is well suited for building VTK visualization tools that need simple controls (sliders, buttons, checkboxes) without the weight of a full widget toolkit like Qt. The Python package `imgui_bundle` provides Dear ImGui bindings along with a ready-made application runner.

The integration strategy is similar to Qt's: VTK renders offscreen into a framebuffer object (FBO), and the resulting OpenGL texture is handed directly to ImGui for display. Because both VTK and ImGui share the same OpenGL context, no pixel readback or format conversion is needed — the texture handle is passed directly to `imgui.image()`.

### Installation

Install the `imgui_bundle` package alongside VTK:

```bash
pip install imgui-bundle vtk
```

### Example: VTK Cone with ImGui Controls

The following example creates a fullscreen ImGui application with a VTK viewport and a slider that controls the cone resolution (see <a :href="withBase('/guide/examples/chapter-03/examples/ImGuiCone.py')" download><code>examples/ImGuiCone.py</code></a>):

<<< @/public/guide/examples/chapter-03/examples/ImGuiCone.py{python}

### How It Works

**Shared OpenGL context.** The key to this integration is `SetOwnContext(False)` on the `vtkGenericOpenGLRenderWindow`. This tells VTK not to create its own OpenGL context but to use the one already active — which is the context ImGui's backend created. Both libraries then share the same GPU state.

**Texture passing instead of pixel readback.** Unlike approaches that copy pixels from VTK into a CPU-side image (as required by Swing or Tkinter), this integration passes the GPU texture handle directly. After VTK renders, `GetRenderFramebuffer()` retrieves the FBO, and `GetColorAttachmentAsTextureObject(0)` returns the color texture. Its OpenGL handle is passed to `imgui.image()`, which draws it as a textured quad. This zero-copy approach is efficient even at high resolutions.

**DPI-aware coordinate handling.** On high-DPI displays (e.g., Retina), ImGui reports logical coordinates while VTK and OpenGL work in physical pixels. The `display_framebuffer_scale` factor converts between the two. The VTK render window is sized in physical pixels, while mouse coordinates are translated from ImGui's logical space.

**Event forwarding.** Mouse events are captured from ImGui's input state and forwarded to `vtkGenericRenderWindowInteractor`. The `is_interacting` flag ensures that a drag operation that starts inside the VTK viewport continues to track the mouse even if the cursor moves outside the viewport — this prevents the camera from jumping when the user drags near the edge.

**Context initialization timing.** The `init_vtk_context` callback is registered as a `post_init` callback on the ImGui runner. This ensures VTK initializes its OpenGL state only after ImGui's OpenGL context is fully created and current. Calling `OpenGLInitContext()` earlier would fail because there would be no valid context to initialize against.

## 3.7 A Tour of VTK Language Bindings

VTK's core is written in C++ and shipped with official wrappings for Java and Python. But because those wrappings exist, any language that can call into Java or Python can also use VTK. This section demonstrates the same example — creating a cone, mapping it, rendering it, and starting an interactive window — in six different languages. Comparing the examples side by side shows how uniform VTK's API is across language boundaries: the pipeline structure is always the same, and only the syntax varies.

The languages fall into three groups:

- **JVM languages** (Java, Groovy) use VTK's native Java wrappings directly.
- **.NET languages** (C#, F#) use ActiViz, a commercial .NET binding for VTK published as the `Kitware.VTK` NuGet package.
- **Python compatible languages** (Julia, Ruby) call VTK through Python interop libraries (`PyCall` for Julia, `pycall` for Ruby), using VTK's Python wrappings under the hood.

### Java

VTK's Java wrappings are generated automatically from the C++ headers. Each VTK class becomes a Java class in the `vtk` package. Objects are created with `new` and methods are called with the same names as in C++. The `vtkNativeLibrary.LoadAllNativeLibraries()` call loads all VTK shared libraries into the JVM.

```java
import vtk.vtkConeSource;
import vtk.vtkPolyDataMapper;
import vtk.vtkActor;
import vtk.vtkRenderer;
import vtk.vtkRenderWindow;
import vtk.vtkRenderWindowInteractor;
import vtk.vtkNativeLibrary;

public class cone {
    static {
        vtkNativeLibrary.LoadAllNativeLibraries();
    }

    public static void main(String[] args) {
        vtkConeSource cone = new vtkConeSource();
        cone.SetResolution(8);

        vtkPolyDataMapper mapper = new vtkPolyDataMapper();
        mapper.SetInputConnection(cone.GetOutputPort());

        vtkActor actor = new vtkActor();
        actor.SetMapper(mapper);

        vtkRenderer renderer = new vtkRenderer();
        renderer.AddActor(actor);
        renderer.SetBackground(0.2, 0.3, 0.4);

        vtkRenderWindow window = new vtkRenderWindow();
        window.AddRenderer(renderer);
        window.SetSize(640, 480);

        vtkRenderWindowInteractor interactor = new vtkRenderWindowInteractor();
        interactor.SetRenderWindow(window);

        window.Render();
        interactor.Start();
    }
}
```

Building and running requires the VTK JAR on the classpath and the native libraries on the library path. On macOS, the `-XstartOnFirstThread` flag is required because macOS requires all OpenGL operations to occur on the main thread:

```bash
javac -cp "$VTK_DIR/vtk.jar" cone.java
java -XstartOnFirstThread \
     -cp ".:$VTK_DIR/vtk.jar" \
     -Djava.library.path="$VTK_DIR/lib/java/vtk-Darwin-arm64" \
     cone
```

### Groovy

Groovy runs on the JVM and uses VTK's Java wrappings directly. The syntax is more concise — `def` replaces explicit types, and semicolons are optional — but the VTK method calls are identical to Java.

```groovy
import vtk.vtkNativeLibrary
import vtk.vtkConeSource
import vtk.vtkPolyDataMapper
import vtk.vtkActor
import vtk.vtkRenderer
import vtk.vtkRenderWindow
import vtk.vtkRenderWindowInteractor

vtkNativeLibrary.LoadAllNativeLibraries()

def cone = new vtkConeSource()
cone.SetResolution(8)

def mapper = new vtkPolyDataMapper()
mapper.SetInputConnection(cone.GetOutputPort())

def actor = new vtkActor()
actor.SetMapper(mapper)

def renderer = new vtkRenderer()
renderer.AddActor(actor)
renderer.SetBackground(0.2, 0.3, 0.4)

def window = new vtkRenderWindow()
window.AddRenderer(renderer)
window.SetSize(640, 480)

def interactor = new vtkRenderWindowInteractor()
interactor.SetRenderWindow(window)

window.Render()
interactor.Start()
```

Groovy scripts require the VTK JAR on the classpath. On macOS, JVM flags must be passed through the `JAVA_OPTS` environment variable:

```bash
JAVA_OPTS="-XstartOnFirstThread -Djava.library.path=$VTK_DIR/lib/java/vtk-Darwin-arm64" \
  groovy --classpath "$VTK_DIR/vtk.jar" cone.groovy
```

### C\#

C# accesses VTK through [ActiViz](https://www.kitware.eu/activiz/), a .NET binding distributed as the `Kitware.VTK` NuGet package. The API follows .NET conventions: objects are created with static `New()` methods, and the namespace is `Kitware.VTK`.

```csharp
using Kitware.VTK;

class Cone
{
    static void Main()
    {
        var cone = vtkConeSource.New();
        cone.SetResolution(8);

        var mapper = vtkPolyDataMapper.New();
        mapper.SetInputConnection(cone.GetOutputPort());

        var actor = vtkActor.New();
        actor.SetMapper(mapper);

        var renderer = vtkRenderer.New();
        renderer.AddActor(actor);
        renderer.SetBackground(0.2, 0.3, 0.4);

        var window = vtkRenderWindow.New();
        window.AddRenderer(renderer);
        window.SetSize(640, 480);

        var interactor = vtkRenderWindowInteractor.New();
        interactor.SetRenderWindow(window);

        window.Render();
        interactor.Start();
    }
}
```

The project file references the NuGet package:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Kitware.VTK" Version="9.5.2025.1212" />
  </ItemGroup>
</Project>
```

Build and run with the .NET CLI:

```bash
dotnet run
```

### F\#

F# uses the same ActiViz NuGet package as C#. The functional syntax is more concise — no class boilerplate, just a sequence of `let` bindings:

```fsharp
open Kitware.VTK

let cone = vtkConeSource.New()
cone.SetResolution(8)

let mapper = vtkPolyDataMapper.New()
mapper.SetInputConnection(cone.GetOutputPort())

let actor = vtkActor.New()
actor.SetMapper(mapper)

let renderer = vtkRenderer.New()
renderer.AddActor(actor)
renderer.SetBackground(0.2, 0.3, 0.4)

let window = vtkRenderWindow.New()
window.AddRenderer(renderer)
window.SetSize(640, 480)

let interactor = vtkRenderWindowInteractor.New()
interactor.SetRenderWindow(window)

window.Render()
interactor.Start()
```

The project file is similar to C# but uses an `.fsproj` file and must explicitly list the source file:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="cone.fsx" />
  </ItemGroup>
  <ItemGroup>
    <PackageReference Include="Kitware.VTK" Version="9.5.2025.1212" />
  </ItemGroup>
</Project>
```

### Julia

Julia accesses VTK through the `PyCall` package, which embeds a Python interpreter and calls VTK's Python wrappings. The VTK method names and pipeline structure are identical to Python:

```julia
using PyCall

vtk = pyimport("vtkmodules.vtkFiltersSources")
vtkRendering = pyimport("vtkmodules.vtkRenderingCore")
pyimport("vtkmodules.vtkRenderingOpenGL2")
pyimport("vtkmodules.vtkInteractionStyle")

cone = vtk.vtkConeSource()
cone.SetResolution(8)

mapper = vtkRendering.vtkPolyDataMapper()
mapper.SetInputConnection(cone.GetOutputPort())

actor = vtkRendering.vtkActor()
actor.SetMapper(mapper)

renderer = vtkRendering.vtkRenderer()
renderer.AddActor(actor)
renderer.SetBackground(0.2, 0.3, 0.4)

window = vtkRendering.vtkRenderWindow()
window.AddRenderer(renderer)
window.SetSize(640, 480)

interactor = vtkRendering.vtkRenderWindowInteractor()
interactor.SetRenderWindow(window)

window.Render()
interactor.Start()
```

`PyCall` must be configured to use a Python environment that has VTK installed. Set the `PYTHONPATH` to include VTK's Python packages:

```bash
PYTHONPATH=/path/to/vtk/python/site-packages julia cone.jl
```

### Ruby

Ruby accesses VTK through the `pycall` gem, which bridges Ruby to Python. The `pyfrom` and `pyimport` methods load VTK's Python modules, and VTK objects are created with Ruby's `new` syntax:

```ruby
require 'pycall/import'
include PyCall::Import

pyfrom 'vtkmodules.vtkFiltersSources', import: :vtkConeSource
pyfrom 'vtkmodules.vtkRenderingCore', import: %i[
  vtkPolyDataMapper vtkActor vtkRenderer
  vtkRenderWindow vtkRenderWindowInteractor
]
pyimport 'vtkmodules.vtkRenderingOpenGL2', as: :vtkRenderingOpenGL2
pyimport 'vtkmodules.vtkInteractionStyle', as: :vtkInteractionStyle

cone = vtkConeSource.new
cone.SetResolution(8)

mapper = vtkPolyDataMapper.new
mapper.SetInputConnection(cone.GetOutputPort())

actor = vtkActor.new
actor.SetMapper(mapper)

renderer = vtkRenderer.new
renderer.AddActor(actor)
renderer.SetBackground(0.2, 0.3, 0.4)

window = vtkRenderWindow.new
window.AddRenderer(renderer)
window.SetSize(640, 480)

interactor = vtkRenderWindowInteractor.new
interactor.SetRenderWindow(window)

window.Render
interactor.Start
```

The `pycall` gem needs to know which Python interpreter to use:

```bash
gem install pycall
PYTHON=/path/to/python \
  PYTHONPATH=/path/to/vtk/python/site-packages \
  ruby cone.rb
```

### Summary

Every example above creates the same visualization pipeline: a cone source connected to a mapper, attached to an actor, added to a renderer, displayed in a window with an interactor. The table below summarizes how each language accesses VTK:

| Language | Binding mechanism | Object creation | Package/dependency |
|---|---|---|---|
| Java | Native JNI wrapping | `new vtkConeSource()` | `vtk.jar` + native libs |
| Groovy | VTK Java wrappings (JVM) | `new vtkConeSource()` | `vtk.jar` + native libs |
| C# | ActiViz (.NET binding) | `vtkConeSource.New()` | `Kitware.VTK` NuGet |
| F# | ActiViz (.NET binding) | `vtkConeSource.New()` | `Kitware.VTK` NuGet |
| Julia | PyCall → VTK Python | `vtk.vtkConeSource()` | `PyCall` + VTK Python |
| Ruby | pycall → VTK Python | `vtkConeSource.new` | `pycall` gem + VTK Python |

### Converting Between Languages

The language bindings share the VTK classes. Each binding exposes its own syntax for setting an actor’s color.

**C++** uses `->` for pointer access:
```cpp
anActor->GetProperty()->SetColor(red, green, blue);
```

**Python** exposes the actor’s property and its RGB color as attributes.
```python
actor.property.color = (red, green, blue)
```

**Java**, **C#**, and **F#** call the accessor methods using dot syntax.
```csharp
anActor.GetProperty().SetColor(red, green, blue);
```

**JavaScript (WebAssembly)** is the exception. The bindings use camelCase method names. In an asynchronous session, await the calls that return promises, as in this WebGPU example:
```javascript
await (await anActor.getProperty()).setColor(red, green, blue);
```

The table below summarizes the naming conventions:

| Language | Method style | Example |
|---|---|---|
| C++ | PascalCase, `->` | `actor->SetMapper(mapper)` |
| Python | snake_case properties | `actor.mapper = mapper` |
| Java / Groovy | PascalCase, `.` | `actor.SetMapper(mapper)` |
| C# / F# | PascalCase, `.` | `actor.SetMapper(mapper)` |
| JavaScript (Wasm) | camelCase, `await` in async mode | `await actor.setMapper(mapper)` |

One limitation to keep in mind: some C++ operations cannot be directly expressed in the wrapped languages because they involve raw pointer manipulation. While it is always possible to get and set individual values through the bindings, it is not always possible to obtain a raw pointer to efficiently traverse and modify a large data structure. If your application requires this level of data access, you can either develop directly in C++ or extend VTK at the C++ level with custom high-performance classes, then use those classes from your preferred language.
